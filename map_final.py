"""Draw the final regional ridge map with an optional geographic elevation raster."""
import argparse
from pathlib import Path
import geopandas as gp
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt, colors, ticker
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
import numpy as np
import rasterio
from rasterio.enums import Resampling


def draw(axes_file, output, bathymetry=None, chinese=False):
    frame = gp.read_file(axes_file, layer="axes").to_crs(4326)
    if chinese:
        plt.rcParams["font.sans-serif"] = ["Microsoft YaHei","SimHei","Noto Sans CJK SC","DejaVu Sans"]
    plt.rcParams["pdf.fonttype"] = 42
    fig = plt.figure(figsize=(6.65,5.35))
    ax = fig.add_axes([0.09,0.14,0.88,0.84])
    if bathymetry:
        with rasterio.open(bathymetry) as src:
            if src.crs != rasterio.crs.CRS.from_epsg(4326):
                raise ValueError("Supply the original WGS 84 geographic elevation grid.")
            scale = min(1, 1250/src.width)
            depth = -src.read(1,masked=True,out_shape=(round(src.height*scale),round(src.width*scale)),
                              resampling=Resampling.average)
            extent=[src.bounds.left,src.bounds.right,src.bounds.bottom,src.bounds.top]
        cmap=colors.LinearSegmentedColormap.from_list("depth",["#fbfaf6","#e8e8e2","#d1d1cb","#aaaead","#727a7b"])
        im=ax.imshow(depth,extent=extent,origin="upper",cmap=cmap,vmin=3000,vmax=7000,interpolation="bilinear")
        cb=fig.colorbar(im,cax=fig.add_axes([0.55,0.064,0.37,0.016]),orientation="horizontal",
                        ticks=[3000,4000,5000,6000,7000])
        cb.ax.tick_params(labelsize=7,length=2,pad=1)
        cb.set_label("水深（m）" if chinese else "Water depth (m)",fontsize=8,labelpad=2)
    lines = LineCollection([np.asarray(line.coords)[:,:2] for line in frame.geometry],
                           colors="#12636b",linewidths=0.20,capstyle="round",joinstyle="round",zorder=3)
    ax.add_collection(lines)
    ax.set(xlim=(136,141),ylim=(13,17),aspect=1/np.cos(np.radians(15)))
    for coord,suffix in [(ax.xaxis,"E"),(ax.yaxis,"N")]:
        coord.set_major_locator(ticker.MultipleLocator(1))
        coord.set_major_formatter(ticker.FuncFormatter(lambda v,i,s=suffix:f"{v:.0f}°{s}"))
    ax.tick_params(labelsize=8,pad=2,length=3)
    ax.grid(color="#6a777a",alpha=.32,linewidth=.35,linestyle=":",zorder=2)
    label="人工修编山脊轴线" if chinese else "Author-edited ridge axes"
    fig.legend(handles=[Line2D([],[],color="#12636b",lw=1.2,label=label)],
               loc="center",bbox_to_anchor=(0.29,0.066),fontsize=8,frameon=False)
    output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output,dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("axes",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--bathymetry",type=Path)
    parser.add_argument("--chinese",action="store_true")
    args=parser.parse_args()
    draw(args.axes,args.output,args.bathymetry,args.chinese)

