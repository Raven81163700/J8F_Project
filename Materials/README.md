# PBR 材质与贴图

[主工程](../Modeling/J8F.blend) · [可追加的材质库](J8F_Materials.blend) · [UV 索引](../UV/README.md) · [通道检查](../Documentation/Checks/materials.json)

## 在 Blender 中使用

主工程已经打包 27 张图片。可用 Z 菜单进入材质预览，或按 F12 渲染默认全机斜视。九套材质以 `J8F_` 开头，名称与贴图子目录相对应。工作室地台是附加材质，不计入九套。

单独的 **J8F_Materials.blend** 是使用相对路径的素材库。在 Blender 中用“文件 › 追加 › J8F_Materials.blend › Material”选择所需材质，或者把 Materials 目录加入本地资产库。保留相邻的 Textures 目录。材质需要与对应 UV 配套，切线法线节点使用 `UVMap`。材质缩略图展示底色布局。

## 通道与颜色空间

命名规则为 `Textures/图集名/J8F_图集名_通道.png`。所有通道均为 8 位无损 PNG。分离通道和 ORM 存在重复数据，便于导入不同软件。

| 后缀 | 颜色空间 | 含义与连接 |
|---|---|---|
| BaseColor | sRGB | RGB 底色。含细部色差与少量缝隙沉积，无影棚灯光或照片 |
| Metallic | 非颜色 | 灰度，白为金属，黑为非金属 |
| Roughness | 非颜色 | 灰度，白为粗糙，黑为光滑。目标软件使用光泽度时需反相 |
| Normal | 非颜色 | 切线空间 RGB，OpenGL 正 Y。通过法线贴图节点接入。目标引擎采用 DirectX 法线约定时仅翻转绿色通道 |
| AO | 非颜色 | 灰度环境遮蔽，白为不遮蔽。不要当成灰色底色直接显示 |
| ORM | 非颜色 | R 为 AO，G 为粗糙度，B 为金属度。与三张灰度分图逐像素一致 |

Blender 主材质让 ORM 的 G、B 接入 Principled BSDF，让 R 接至 glTF Material Output 的 Occlusion。Cycles 自行计算场景遮蔽，未在主节点里把整张 AO 再乘一遍底色。GLB 使用标准金属度和粗糙度材质，AO 强度 0.83。玻璃透明度在材质参数中。Blender 使用 Alpha 0.125、IOR 1.46，GLB 使用 BLEND 和 Alpha 0.16，MTL 的 d 为 0.21。显示差异会随光照、色调映射、透明排序和渲染器而变化。

## 图集

| 名称 | 原图边长 | 轻量 GLB 边长 | 主要内容 |
|---|---:|---:|---|
| [Body](../Textures/Body/J8F_Body_BaseColor.png) | 4096 | 2048 | 前中后机身与深色罩面 |
| [Flight](../Textures/Flight/J8F_Flight_BaseColor.png) | 4096 | 2048 | 左右翼面、后缘与标志 |
| [Fairing](../Textures/Fairing/J8F_Fairing_BaseColor.png) | 4096 | 2048 | 机背、侧面外罩及过渡 |
| [Tail](../Textures/Tail/J8F_Tail_BaseColor.png) | 4096 | 2048 | 垂尾、平尾与色带 |
| [Hotmetal](../Textures/Hotmetal/J8F_Hotmetal_BaseColor.png) | 2048 | 1024 | 尾部金属和深色内衬 |
| [Gear](../Textures/Gear/J8F_Gear_BaseColor.png) | 2048 | 1024 | 橡胶、轮毂、支柱与舱门 |
| [Cabin](../Textures/Cabin/J8F_Cabin_BaseColor.png) | 2048 | 512 | 座椅、内衬、织带及面板 |
| [Trim](../Textures/Trim/J8F_Trim_BaseColor.png) | 2048 | 512 | 框、密封边、小型表面几何 |
| [Glass](../Textures/Glass/J8F_Glass_BaseColor.png) | 512 | 512 | 风挡与舱盖透明层 |

## 交换格式的差异

- 完整 GLB 的 BaseColor、ORM 和 Normal 与 Textures 中原图字节一致。轻量版按尺寸缩小并重新归一化法线。两个 GLB 都可以单独使用。
- FBX 直接内嵌 BaseColor、Normal、Roughness 和 Metallic，每套四张。AO 使用单独文件。不同软件可能需要重设玻璃透明度。
- OBJ 配套的 [MTL](../Exports/OBJ/J8F.mtl) 包含 45 个相对路径。Blender 4.5 的默认 OBJ 导入自动读入底色、金属度和粗糙度，忽略 norm 和 map_Ka。若需要在 Blender 中对照完整材质，可使用下方脚本。

在项目根目录按需运行。Blender 在当前命令行可用时可直接复制命令，否则将 blender 改为本机可执行文件路径。脚本在独立后台进程中新建场景，追加九套材质，打包 27 张贴图并重新打开检查。结果写入 Modeling/BuildCache，不会覆盖已有工程。

```powershell
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python .\Modeling\Scripts\import_pbr.py -- obj
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python .\Modeling\Scripts\import_pbr.py -- fbx
```

两条命令均已实测，结果见 [OBJ](../Documentation/Checks/reconnected_obj.json) 和 [FBX](../Documentation/Checks/reconnected_fbx.json)。它们只重新连接材质，原始场景摄影机和灯光仍由主工程保存。

## 编辑与重建

Bake 目录的八张 PNG 是非玻璃表面的原始环境遮蔽烘焙输入。最终交付的 AO 还合入缝隙、点纹与明暗下限，不能把 Bake 的文件直接替代最终图。改动几何或 UV 后应重新烘焙。底色、纹理、图形的参数入口见[重建说明](../Documentation/Rebuild.md)。

