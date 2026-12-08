# MIRTA · Seafloor ridge axes of the Parece Vela Basin

[Download the complete dataset and code (v1.0)](MIRTA-PVB-v1.0.zip) · [Download final ridge axes](pvb_axes_final.gpkg) · [SHA-256 checksums](SHA256SUMS.txt)

**帕里西维拉海盆区域山脊线图，作者修编定稿。** 研究区约为 136–141°E、13–17°N。作者以约 100 m 原生水深网格为底图，修编 MIRTA 自动追踪的海底脊顶线。最终图层含 **7,947 条线**，局部投影平面累计长度 **38,366.1 km**。该图层表示海底地形脊顶；活动扩张中心等构造解释还需其他地质或地球物理资料。

[下载最终矢量（GeoPackage）](pvb_axes_final.gpkg) · [查看区域图（PDF）](pvb_ridge_axes_final.pdf) · [逐轴变更表（CSV）](axis_changes.csv) · [下载源码压缩包](mirta-algorithm.zip)

## 数据版本与字段

| 产品 | 内容与用途 |
| --- | --- |
| [人工修编版](pvb_axes_final.gpkg) | 论文结论中的区域成果图。7,947 条二维 LineString，保留作者保存的有效几何。 |
| [自动提取版](pvb_axes_auto.gpkg) | 8,123 条轴线，投影累计长 38,535.4 km。论文实验使用各自原始的自动输出。 |
| [变更记录](axis_changes.csv) | 350 行，分列原轴号、最终轴号、工作图层行号和前后线长。基于已保存几何重建。 |
| [产品核查](product_summary.json) · [最终图层的水深筛查](quality_final.json) | 数量、长度、几何检查与输入校验和。自动图层筛查见 [完整项目包内的quality_summary.json](MIRTA-PVB-v1.0.zip)。 |
| [五窗前后对照](window_counts.csv) | 只计在窗内有正长度线段的轴，每条轴在同一窗内计一次。列内另给出裁窗后的投影线长。 |

两份 GeoPackage 的图层名均为 `axes`，采用 WGS 84 局部等距方位投影，中央经线约 138.515803°E、中心纬线约 15.000138°N，坐标单位米。软件应直接读取文件内置的 CRS。最终版的 `axis` 为唯一要素标识，编号不连续；`auto_axis` 对应自动版原编号，`edit_type` 区分几何沿用、改线和新增分段。`group_id`、`parent`、`source_n`、`part` 为原算法属性。`fid` 仅为文件内部行号。

7,774 条原轴的节点坐标及顺序沿用，172 条改变线位或端部，177 条原轴在工作层中已无几何。原轴 206 拆分后的两段分别使用 206 和新编号 8123，均可回溯到原轴 206。工作图层里另有 4 条新增空记录。导出保留已保存的线位，不自动重画、吸附或平滑。最终版 7,947 条几何均有效，互不完全重复。其中 1944 和 2050 为非简单线，使用它们构建拓扑网络时应另查局部自交或折返。变更表按几何差异生成；工作层未填写逐条判读理由，几何沿用数不等于人工逐条核验数。

## 制图和复算

下载并解压 [完整项目包](MIRTA-PVB-v1.0.zip)，从解压后的根目录运行。已用的 Python 环境版本见 [requirements.txt](requirements.txt)。

```sh
python tools/map_final.py data/pvb_axes_final.gpkg maps/pvb_ridge_axes_final.pdf
python tools/quality_audit.py data/pvb_axes_final.gpkg path/to/bathymetry.tif check/screen_final.gpkg
```

第一条命令使用公开矢量即可成图。论文的带水深版本可为该命令添加 `--bathymetry path/to/bathymetry.tif --chinese`。地形筛查需要同版原生水深栅格（海底高程以米计，向上为正）。沿轴以不超过 100 m 的站距取样，在法向两侧 500、750、1000 m 对应距离检查是否同时达到 10 m 落差。数据缺失长度另计。所得比例衡量同源水深对线位的地形支撑。

[完整项目包内的追踪内核](MIRTA-PVB-v1.0.zip) 中的 `candidates.py` 和 `joint_tracker.py` 处理候选脊点及沿脊接续。`多尺度复核与补线` 目录下的 `global_field.py`、`project.py` 生成粗尺度走向候选，`inputs.py` 汇集两路输入，`corridors.py`、`compress.py`、`reweight.py` 完成分组、压缩和重新加权。`finish.py` 提供逐段查重函数。持有完整研究复算输入的用户可按所附 `replay.py` 回放。研究用原生测深栅格及历次中间站位未纳入本公开包。作者的交互修编步骤以已保存几何和变更记录传递；持有工作图层快照的用户可用 [完整项目包内的finalize_axes.py](MIRTA-PVB-v1.0.zip) 重建最终导出。

**English.** The final author-edited map contains 7,947 seafloor ridge-axis polylines traced from bathymetry in the Parece Vela Basin. It accompanies the original 8,123-feature automatic layer, a feature-level change ledger, algorithm source, and plotting code. Algorithm performance in the manuscript was evaluated before the cartographic edits. Both GIS layers retain their original local metric coordinate system; use the stable `axis` fields to compare versions.

