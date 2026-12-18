# 歼-8F 静态三维模型

**交付版 1.0　｜　Blender 4.5 LTS　｜　米制　｜　闭舱、三轮接地、无外挂**

[离线浏览](index.html) · [360° 环绕视频](Renders/J8F_Turntable.mp4) · [PDF 作品集](Documentation/J8F_Portfolio.pdf) · [21 幅高清图与验收记录](Documentation/Review.html) · [实拍对照](References/Compare.html)

需要排版合成时可直接取用 [4200 × 2184 透明背景 PNG](Renders/Transparent/J8F_Quarter_RGBA.png)，全机轮廓之外保留透明通道。它是第 13 个镜头的额外版本。

![左前上方全机视图](Renders/13_Quarter.png)

## 如何打开

| 目的 | 文件 | 使用说明 |
|---|---|---|
| 查看、修改分件或重新布光 | [J8F.blend](Modeling/J8F.blend) | 194 个模型网格、15 个部件集合和 21 台相机。贴图已打包，可单独打开。用材质预览或渲染模式看 PBR，F12 渲染默认全机镜头 |
| 跨软件完整浏览 | [J8F.glb](Exports/J8F.glb) | 279,308 个三角面，保留分件与层级。27 张内嵌贴图 |
| 快速浏览与远景 | [J8F_LOD1.glb](Exports/J8F_LOD1.glb) | 98,973 个三角面，按九种材质合并。缩小贴图，简化少量小件 |
| 导入其他美术工具 | [J8F.fbx](Exports/J8F.fbx) | 36 张内嵌图像。不同导入器处理金属度、粗糙度和透明的方式可能不同 |
| 通用网格交换 | [J8F.obj](Exports/OBJ/J8F.obj) · [J8F.mtl](Exports/OBJ/J8F.mtl) | 保留 Exports/OBJ 下的两份文件以及项目中的 Textures。可按[材质说明](Materials/README.md)手动接图 |
| 单独使用材质 | [J8F_Materials.blend](Materials/J8F_Materials.blend) | 通过 Blender 的“追加”选择 Material 下的材质，或把 Materials 目录设为资产库。此文件引用相邻的 Textures 目录 |
| 绘制或修改涂层 | [UV 索引](UV/README.md) · [PBR 通道表](Materials/README.md) | 九套透明 PNG、分组 SVG 与对应贴图。底色为 sRGB，数据图按线性值读取 |

### 在浏览器中预览

先解压整个便携包，再用本机浏览器打开根目录的 **index.html**。画廊用左右键切换，滚轮缩放，拖动平移，双击放大或复位。按 F 可切换全屏。

进入“三维查看”加载内置轻量版。左键旋转，右键平移，双击表面改变旋转中心，滚轮缩放，R 恢复全机视角。“打开本地 GLB”可以切换到完整版。正面、俯视等实时预设使用透视相机。精确正投影请打开渲染图 01 至 06。

本地预览依赖 JavaScript、WebGL 2 和设备可用显存。若浏览器限制本地脚本，直接使用 [静态图册](Documentation/Review.html)、PDF 或 Blender 即可。查看器通过离线解码、资源一致性与相机取景测试，尚未完成真实浏览器中的交互与显卡兼容性验收。

## 工程组织

Blender 默认以 1 单位表示 1 米，机头朝 −X，左侧为 −Y，上方为 +Z，原点在全长中点下方地面。场景中的 Airframe 包含主体及分件，Cockpit 从属于 Canopy。STUDIO 和 CAMERAS 独立于资产网格，未导出到交换文件。主工程只含停放姿态，未绑定动画或可操作系统。

- [项目阶段记录](Documentation/Progress.md)和[重建步骤](Documentation/Rebuild.md)说明制作过程、可修改参数及独立重建方式。
- [研究报告](Research/Research_Report.md)、[来源评级](Research/Sources/README.md)、[资料适用范围](Research/Variant_Comparison/Scope.md)、[沿革](Research/Historical_Data/Timeline.md)与[图库索引](References/index.html)说明资料取舍。
- [结构分析](Research/Structure_Analysis.md)与[尺度表](Research/Dimensions/Scale.md)区分公开总尺寸、照片比例估计和模型读数。
- [还原边界](Documentation/Limitations.md)、[质量检查](Documentation/Quality_Report.md)和[UV 诊断](Documentation/UV_Review.html)记录已核对的项目及未解决的局限。
- [镜头清单](Renders/index.csv)、[文件清单](Documentation/Inventory.csv)与 [SHA-256](Documentation/Checksums.sha256)可用于管理和核对交付文件。

## 资料与使用范围

这是基于公开影像的静态美术复原。三项全机尺度采用 [央视新闻 2025 年专题](https://military.cctv.com/2025/07/05/ARTI4RPUa123dzDdlKwy81HY250705.shtml)的标注。局部曲面、内部布置、接缝与涂层存在估算。未加入缺少证据的机号、部队归属及可读维护文字。模型无法替代工程测绘，也不具备判定单机或批次的效力。

本地研究目录另存有 33 份第三方发布文件。便携包保留出处和对照说明，排除照片、动图、帧图与第三方线图。网站可访问不代表可商用。对外发布时还需独立核实标识、资料和使用场景涉及的权利。Three.js 与 meshoptimizer 的许可见 [第三方说明](Documentation/Credits.md)。


## 检查文件完整性

解压后可从项目根目录运行以下只读命令。只需 Python 3 标准库，无需安装 Blender。程序逐项核对 SHA-256，并列出缺失或已修改的文件。新增的工作文件不会导致误报。文件清单不含清单本身与 SHA-256 文件，校验清单包含文件清单，排除校验清单自身。

```powershell
python .\Documentation\verify_checksums.py
```
