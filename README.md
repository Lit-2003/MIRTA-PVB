# MIRTA · Seafloor ridge axes of the Parece Vela Basin

本项目公开海底脊线多尺度追踪算法（MIRTA）的源代码和人工修编的帕里西维拉海盆山脊线矢量图。用于算法检验和脊线修编的研究区实测水深数据及其约 100 m 格距的水深网格不便公开，未随成果发布。

- [算法源代码（ZIP）](mirta-algorithm.zip)
- [山脊线矢量图层（GeoPackage）](pvb_axes_final.gpkg)
- [山脊线图（PDF）](pvb_ridge_axes_final.pdf)

最终图层 `axes` 含 7,947 条二维山脊轴线，在研究区局部等距方位投影下累计长 38,366.1 km。坐标单位为米，可在 GIS 中读取文件内置的坐标参考系。`axis` 是每条线的唯一编号。论文的追踪准确性、稳定性和消融实验均采用人工修编前的自动提取结果。

This repository provides the MIRTA source code and the author-edited seafloor ridge-axis map of the Parece Vela Basin. The survey bathymetry and the approximately 100 m grid used for evaluation and map editing are not publicly distributed. The GeoPackage contains 7,947 two-dimensional ridge axes and includes the projected coordinate reference system.
