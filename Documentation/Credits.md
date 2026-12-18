# 资料、依赖与权利说明

## 研究资料

项目保留 [13 项网页来源](../Research/Sources/sources.csv)、[33 项逐图登记](../Research/Sources/images.csv)以及[来源说明](../Research/Sources/README.md)。重要实拍来源包括中国空军网、中国军网、中国海军网、央视新闻及央视网有关图集。影像的原始发布方、作者、题注范围、网页和图片地址分别登记。

原工作目录的 References 保存研究用副本，包括有水印的公开发布版本。Frame_Notes 含从已登记的三个动图解码所得的整帧静止图，用于准确定位对照画面和避免自动播放。静止帧不单独计为新来源。图册中的参考文件未烘焙进 PBR、未用作布景、未嵌入 Blender 或交换文件。

**未取得第三方照片、动图或示意图的商用、修改或对外分发许可。** 便携 ZIP 移除全部此类媒体，只保留文字登记、指向原网站的链接和自制模型画面。索引记录的本地路径与 SHA-256 对应原研究库。访问外部网站时受其可用性、当地法律和网站条款约束。涂装涉及的图案或标志可能有独立使用限制，使用者需按发布场景核实。

## 自制资产

网格由本项目的参数化脚本建立。材质使用程序纹理、矢量图形和自身几何烘焙。展示图由 Blender Cycles 渲染。未提取《战争雷霆》或其他游戏的模型、贴图、图标或界面。游戏名称只作为委托所述的视觉品质参照，项目与其发行方没有关联。

## 随附的软件组件

| 文件 | 来源及用途 | 许可 |
|---|---|---|
| [Viewer/three.js](../Viewer/three.js) | [Three.js r180](https://github.com/mrdoob/three.js/tree/r180)，本地合并核心及 OrbitControls、GLTFLoader、RoomEnvironment、BufferGeometryUtils，供离线查看器使用 | [MIT 原文](../Viewer/Three_LICENSE.txt) |
| [meshopt_simplifier.mjs](../Modeling/Scripts/vendor/meshopt_simplifier.mjs) | [meshoptimizer](https://github.com/zeux/meshoptimizer) 的 JavaScript 简化模块，npm 版本 1.3.0，生成轻量网格 | [MIT 原文](../Modeling/Scripts/vendor/meshoptimizer_LICENSE.md) |

不随包分发 Blender、外部 Python、Node.js、Khronos glTF Validator 或安装器。软件许可适用于各自组件，不替代图片或标志的权利核实。

