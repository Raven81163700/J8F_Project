# UV 底稿与分区表

主工程的 UV 层名为 UVMap。九种材质各使用一张独立的 0–1 图集。不同材质可以占用相同的归一化坐标，检查重叠时以单个材质为单位。

透明 PNG 为黑线，适合叠在浅色底稿上。SVG 归并分区内部的重复边，坐标以左上角为原点，与图像对齐。每个分区有一个 chart_数字 分组及对象名称。编辑 SVG 本身不会改动模型，实际 UV 坐标保存在 Blender 网格和交换文件内。

| 图集 | 边长 | 分区 | 原多边形 | 内边距 | 矩形填充 | 面积覆盖 | 文件 |
|---|---:|---:|---:|---:|---:|---:|---|
| Body | 4096 | 14 | 19,406 | 9 px | 83.11% | 80.47% | [PNG](J8F_Body_UV.png) · [SVG](Vectors/J8F_Body_UV.svg) |
| Flight | 4096 | 154 | 9,572 | 9 px | 68.50% | 30.66% | [PNG](J8F_Flight_UV.png) · [SVG](Vectors/J8F_Flight_UV.svg) |
| Fairing | 4096 | 89 | 8,864 | 9 px | 80.08% | 71.02% | [PNG](J8F_Fairing_UV.png) · [SVG](Vectors/J8F_Fairing_UV.svg) |
| Tail | 4096 | 39 | 7,457 | 9 px | 74.82% | 38.82% | [PNG](J8F_Tail_UV.png) · [SVG](Vectors/J8F_Tail_UV.svg) |
| Hotmetal | 2048 | 419 | 14,660 | 6 px | 75.33% | 66.78% | [PNG](J8F_Hotmetal_UV.png) · [SVG](Vectors/J8F_Hotmetal_UV.svg) |
| Gear | 2048 | 1,297 | 38,188 | 6 px | 61.69% | 50.32% | [PNG](J8F_Gear_UV.png) · [SVG](Vectors/J8F_Gear_UV.svg) |
| Cabin | 2048 | 691 | 12,320 | 6 px | 58.09% | 51.88% | [PNG](J8F_Cabin_UV.png) · [SVG](Vectors/J8F_Cabin_UV.svg) |
| Trim | 2048 | 356 | 17,665 | 6 px | 69.84% | 65.93% | [PNG](J8F_Trim_UV.png) · [SVG](Vectors/J8F_Trim_UV.svg) |
| Glass | 512 | 12 | 4,640 | 4 px | 53.09% | 52.00% | [PNG](J8F_Glass_UV.png) · [SVG](Vectors/J8F_Glass_UV.svg) |

## 读数方法

- 3,071 是程序打包的分区数。一个分区可能包含开口或多个不连通部分，不应将该数直接当成 UV 岛数。
- 表中原多边形总数 132,772。完整版 GLB 按 279,308 个三角面逐一核对。PNG 和 SVG 保留原始多边形边线，避免把导出时的额外对角线画进涂装。
- 矩形填充按分区打包矩形计，面积覆盖按实际三角面在 UV 中的面积求和。主翼和尾面有较大的斜边和留空，两种统计差别较大。内边距按每侧像素计，轻量版缩图后有效边距会减小。
- [charts.json](charts.json) 中的 id 可定位 SVG 分组。rect 是左下角横坐标、纵坐标、宽、高及旋转标志。uvbox 为考虑半像素后的归一化矩形。旋转分区先将局部坐标变换到 (v, 1−u) 再映射进矩形。
- [statistics.json](statistics.json) 中的 density 为图集打包时的基础比例，各个分区还会乘以自己的权重。reversed_patches_faces 按局部绕序计数。镜像部件可以反向展开，绕序本身不说明面积重叠。

## 验收与修改

零面积、坐标越界和多边形相交属于不同检查。两份 GLB 都已按材质检查跨对象三角面。同材质内未发现超过设定阈值的面积重叠。拉伸较强的区域主要位于鼻端、薄片、收尖过渡与机腹。请先看[八方向诊断](../Documentation/UV_Review.html)，再决定是否调整局部涂装。

[原始多边形检查](../Documentation/Checks/scan.json) · [完整版检查](../Documentation/Checks/full_geometry.json) · [轻量版检查](../Documentation/Checks/lod1_geometry.json) · [SVG 统计](../Documentation/Checks/vectors.json) · [材质通道](../Materials/README.md)
