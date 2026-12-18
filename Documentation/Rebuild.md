# 工程复现与修改

[工程总览](../README.md) · [脚本入口](../Modeling/Scripts/rebuild.py) · [质量记录](Quality_Report.md)

## 只查看或重新渲染

可以直接在 Blender 4.5 LTS 打开 [主工程](../Modeling/J8F.blend)。无需网络、外部 Python、Node.js 或原始照片。默认相机是 13_Quarter。光照、地面和相机均保存在工程内。

要复现特定的渲染构图，请从项目根目录运行以下 PowerShell 命令。若软件没有加入 PATH，可将第一行替换为本机 Blender 可执行文件的完整路径。脚本根据相机编号切换分辨率、地台、曝光与内饰可见性，原文件保留。

```powershell
$blender = (Get-Command blender).Source
$env:J8_DEST = Join-Path $PWD 'Modeling\BuildCache\Proofs'
$env:J8_VIEWS = '13,09,12'
$env:J8_SCALE = '0.5'
$env:J8_SAMPLES = '24'
$env:J8_DEVICE = 'CPU'
& $blender --background --factory-startup --disable-autoexec --threads 4 .\Modeling\J8F.blend --python-exit-code 1 --python .\Modeling\Scripts\render.py
```

正式图像使用 Cycles、AgX 和自适应采样。默认上限为正交 56 次，部分透视图 112 次，其余 80 次。完整批次可在上例运行前将 J8_VIEWS、J8_SCALE、J8_SAMPLES 设为 `$null`，保留新的 J8_DEST 目录。使用 J8_RESUME=1 时会跳过同名 PNG，续渲前应检查旧文件是否完整。17 和 21 是隐藏其他组件的内饰示意。原图清单见[镜头表](../Renders/index.csv)。

## 从源脚本重建资产

### 实测环境

- Windows，Blender 4.5.18 LTS。所有导入、保存和导出均由 Blender 自带的 Python 运行。
- 外部 Python 3.10.6，NumPy 2.2.6，OpenCV 5.0.0，Shapely 2.1.2，Pillow 12.3.0。
- Node.js 24.24.0。建议 22.15 或更高版本，供简化和离线 UV 投影检查使用。meshoptimizer 1.3.0 已放入 Scripts/vendor。
- 可选的 Khronos glTF Validator 版本 2.0.0-dev.3.10，仅用于独立格式复核，未捆绑。可在 [Khronos 的开源仓库](https://github.com/KhronosGroup/glTF-Validator) 查阅版本信息。

依赖已具备时无需联网。需要创建独立 Python 环境时，可用以下示例准备当前机器兼容的版本。请在项目根目录运行，输出目录须为新建路径。

```powershell
python -m venv ..\J8F_tools
$python = (Resolve-Path ..\J8F_tools\Scripts\python.exe).Path
& $python -m pip install "numpy>=2,<3" "opencv-python>=4.10" "shapely>=2.1,<3" "pillow>=10"
$blender = (Get-Command blender).Source
$node = (Get-Command node).Source
& $python .\Modeling\Scripts\rebuild.py --dest ..\J8F_Rebuild_01 --blender $blender --node $node --threads 4 --preview
```

使用已有 Python 环境时可从第三行之后开始，并把 `$python` 设为该解释器路径。若系统已安装多个 OpenCV 包，应确保当前解释器只有一套 cv2。脚本使用独立的目标目录，不改写源包。默认重用 [八张原始 AO](../Materials/Bake/Body.png)，重新绘制整套 PBR，生成 Blender、单独材质库、OBJ、FBX、完整与轻量 GLB，运行几何、材质、投影与回读检查。指定 --preview 另存一张 13 号小样。输出的 BuildCache 只作中间与测试数据使用。

| 开关 | 适用情况 |
|---|---|
| `--geometry-only` | 只生成基础数据、UV 线框和分区检查，无需 Blender 和 Node |
| `--bake` | 网格形状、遮挡关系、UV 或位置变化时使用。重新烘焙 AO。仅图集哈希相同不能证明旧烘焙适用 |
| `--device AUTO` | 允许 Blender 按设备情况选用 GPU，默认走 CPU |
| `--threads 4` | 设定 Blender 的线程数。与外部 Python 库线程设置相互独立 |
| `--skip-audits` | 仅用于迭代草稿，省去结构化检查 |
| `--preview` | 附加 28% 分辨率、12 次采样的检查图 |

脚本重建的是模型、图集、交换文件和验证数据。已发布的研究文档、PDF、相机全批次、网站及文件清单单独维护。改变了画面或统计数值时需相应更新。材质库在源项目中带底色缩略图，独立重建目录若无 Viewer/swatches 则省略自定义缩略图，不影响材质节点。

### 代码与数据流

| 入口 | 用途 |
|---|---|
| [settings.py](../Modeling/Scripts/settings.py) | 全局尺度核对、颜色表与图集边长。改全局数字不会自动等比改写全部控制点。仅需改变展示尺寸时，先在 Blender 中整体缩放根对象 |
| [build_geometry.py](../Modeling/Scripts/build_geometry.py) → geom、airframe、surfaces、aft、undercarriage、cabin、trim | 建立静态分件、曲面、局部坐标和面分区，输出 mesh.json.gz |
| [unwrap.py](../Modeling/Scripts/unwrap.py) 与 [uv_vectors.py](../Modeling/Scripts/uv_vectors.py) | 打包分区，保存透明线框、SVG 及统计 |
| [bake.py](../Modeling/Scripts/bake.py) | 用临时合并副本烘焙非玻璃物体的环境遮蔽 |
| [art.py](../Modeling/Scripts/art.py)、[decoration.py](../Modeling/Scripts/decoration.py)、[paint.py](../Modeling/Scripts/paint.py) | 绘制涂色与表面纹理。按图集生成底色、法线、AO、金属度、粗糙度及 ORM |
| [assemble.py](../Modeling/Scripts/assemble.py)、[shaders.py](../Modeling/Scripts/shaders.py)、[studio.py](../Modeling/Scripts/studio.py) | 场景装配、材质节点、灯光与相机 |
| [exports.py](../Modeling/Scripts/exports.py) → [reduce.mjs](../Modeling/Scripts/reduce.mjs) → [pack_glb.py](../Modeling/Scripts/pack_glb.py) | 写入 OBJ 与 FBX，生成原始网格、减面并将各版 PNG 内嵌至 GLB |
| [audit_uv.py](../Modeling/Scripts/audit_uv.py)、[audit_glb.py](../Modeling/Scripts/audit_glb.py)、[audit_materials.py](../Modeling/Scripts/audit_materials.py) | 检查原始多边形、三角网格、通道一致性及拉伸 |
| [verify.py](../Modeling/Scripts/verify.py)、[silhouette.py](../Modeling/Scripts/silhouette.py)、[inspect_uv.mjs](../Modeling/Scripts/inspect_uv.mjs) | Blender 回读、剪影交并比与八方向 UV 可见性 |
| [import_pbr.py](../Modeling/Scripts/import_pbr.py) | 可选。通过材质库重连 OBJ、FBX 的着色节点，另存带贴图副本 |
| [render_cutout.py](../Modeling/Scripts/render_cutout.py) | 加载主工程后在 Blender 后台运行，另渲染 13 号镜头的透明背景版。可使用 J8_DEST 指定输出目录 |
| [turntable.py](../Modeling/Scripts/turntable.py) → [encode_turntable.py](../Modeling/Scripts/encode_turntable.py) | 用 Blender 后台打开主工程运行第一个脚本，输出 720 张环绕画面。再用同一 J8_WORK 目录启动空白后台会话运行第二个脚本，合成为 [24 秒 MP4](../Renders/J8F_Turntable.mp4)。默认 1920 × 1080、30 帧/秒，模型保持静止 |
| [check_exchange_renders.py](../Modeling/Scripts/check_exchange_renders.py) | 加载主工程后在 Blender 后台运行，在相同摄影棚分别输出原始网格与两份回读 GLB 的低采样对比画面 |

**工作原理。** settings.py 由脚本自身的位置确定项目根目录。J8_WORK 仅控制中间目录，输出的 UV、Textures 等仍写回脚本所属的工程。建议在工作副本中运行单步脚本。导出使用 Blender 4.5 的 FBX 模块，内部函数在其他版本可能变化。

### 更新离线预览

在完整工程的工作副本中，将两份新的 GLB 置于 Exports。确认 Viewer 中保留网页、Three.js 及样式。运行下列命令可更新内置轻量版、接触阴影、缩略图和材质示例。若分件或三角面数量有变，请同步更新 Viewer/data.js、index.html 及验证脚本中的基准数字。内置阴影以当前姿态为准。

```powershell
python .\Modeling\Scripts\refresh_preview.py model ground thumbs textures
node .\Modeling\Scripts\inspect_viewer.cjs
```

第二条命令在 Node.js 中读取模型和图像头，检验内置数据、材质引用以及相机投影。它不打开浏览器。查看器不提供服务器，也不上传选中的文件。

## 本次复现结果

在全新目录重用八张 AO 输入，从几何开始执行默认检查和 --preview。54 张贴图、九份 UV 线框、九个 SVG、两份 UV JSON、OBJ、MTL 和轻量 GLB 与发布文件逐字节一致。完整 GLB 的 JSON 相同，二进制段仅一个切线分量相差约 0.0001。Blender 和 FBX 含保存或导出环境信息，字节不完全相同。两版 GLB 的几何统计、五份文件的回读结果一致。见[独立重建记录](Checks/rebuild.json)。

硬件、版本、随机采样、线程与色彩管理均可能引起后续差异。完整复核应同时比较几何、通道、场景与图像，不只比较文件哈希。

