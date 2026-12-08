"""Screen a MIRTA regional axis layer against the original elevation grid.

Coordinates are transformed from the local metre-based AEQD to the DEM CRS.
Elevations must increase upwards. NoData is excluded, not classified as flat.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import geopandas as gp
import rasterio
import shapely
from pyproj import CRS, Transformer
from scipy.ndimage import map_coordinates

def sha(path):
    with Path(path).open('rb') as fp:
        return hashlib.file_digest(fp, 'sha256').hexdigest()

class Elevations:
    def __init__(self, raster, axes_crs):
        with rasterio.open(raster) as ds:
            self.values = ds.read(1, masked=True).astype('float32').filled(np.nan)
            self.to_grid = Transformer.from_crs(axes_crs, ds.crs, always_xy=True)
            self.inv = ~ds.transform

    def sample(self, x, y):
        lon, lat = self.to_grid.transform(x, y)
        col, row = self.inv * (lon, lat)
        return map_coordinates(self.values, [row-.5, col-.5], order=1, mode='constant',
                               cval=np.nan, prefilter=False)

def screen(axes_file, dem, output):
    if output.exists():
        raise FileExistsError(output)
    axes = gp.read_file(axes_file, layer='axes').sort_values('axis').reset_index(drop=True)
    if not CRS.from_user_input(axes.crs).is_projected or not all(
            a.unit_conversion_factor == 1.0 for a in axes.crs.axis_info[:2]):
        raise ValueError('An axis CRS in metres is required.')
    assert axes.axis.is_unique and axes.geometry.is_valid.all() and not axes.geometry.is_empty.any()
    assert set(axes.geom_type) == {'LineString'}
    z = Elevations(dem, axes.crs)
    geom = axes.geometry.to_numpy()
    length = shapely.length(geom)
    assert (length > 0).all()
    n = np.ceil(length / 100.0).astype(int)
    ix = np.repeat(np.arange(len(n)), n)
    starts = np.r_[0, np.cumsum(n[:-1])]
    step = length[ix] / n[ix]
    along = (np.arange(len(ix)) - starts[ix] + .5) * step
    def xy(dist):
        return shapely.get_coordinates(shapely.line_interpolate_point(geom[ix], dist))
    center = xy(along)
    tangent = xy(along + step / 2) - xy(along - step / 2)
    norm = np.hypot(tangent[:,0], tangent[:,1])
    normal = np.full_like(tangent, np.nan)
    good = norm > 0
    normal[good] = tangent[good][:,::-1] * [-1, 1] / norm[good,None]
    peaks = z.sample(*center.T)
    # A station is testable if both flanks at at least one common offset have data.
    relief = []
    for offset in (500, 750, 1000):
        left = z.sample(*(center+offset*normal).T)
        right = z.sample(*(center-offset*normal).T)
        relief.append(np.minimum(peaks-left, peaks-right))
    valid = np.isfinite(relief).any(axis=0)
    score = np.max(np.where(np.isfinite(relief), relief, -np.inf),axis=0)
    supported = valid & (score >= 10)
    valid_m = np.bincount(ix, weights=step*valid)
    support_m = np.bincount(ix, weights=step*supported)
    pts = []
    for first, count in zip(starts, n):
        ids = np.arange(first, first+count)
        weak = ids[valid[ids] & ~supported[ids]]
        pool = weak if len(weak) else ids[valid[ids]]
        k = pool[len(pool)//2] if len(pool) else ids[len(ids)//2]
        pts.append(center[k])
    frame = gp.GeoDataFrame({'axis':axes.axis, 'length_m':length,
        'stations':n, 'valid_m':valid_m, 'support_m':support_m,
        'unknown_m':length-valid_m, 'valid_pct':100*valid_m/length,
        'support_pct':100*support_m/length,
        'support_valid_pct':np.divide(100*support_m,valid_m,out=np.full_like(valid_m,np.nan),where=valid_m>0),
        'review_state':'pending'}, geometry=shapely.points(np.array(pts)), crs=axes.crs)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_file(output,layer='axis_screen',index=False)
    summary = {'axes':len(axes),'first_axis':int(axes.axis.min()),'last_axis':int(axes.axis.max()),
        'non_simple_count':int((~axes.geometry.is_simple).sum()),
        'distinct_geometry_wkb':int(axes.geometry.to_wkb().nunique()),
        'length_km_projected':float(length.sum()/1000),'sample_count':len(ix),
        'valid_km':float(valid_m.sum()/1000),'supported_km':float(support_m.sum()/1000),
        'nodata_or_undefined_km':float((length.sum()-valid_m.sum())/1000),
        'axes_sha256':sha(axes_file),'dem_sha256':sha(dem)}
    output.with_suffix('.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('axes','dem','output'):
        p.add_argument(arg,type=Path)
    args=p.parse_args()
    print(json.dumps(screen(args.axes,args.dem,args.output),indent=2))

