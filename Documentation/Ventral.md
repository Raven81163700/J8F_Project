# 歼-8F 高清版机腹补件

在 Blender 4.5 打开 J8F_HD.blend，选择 01 / J-8F · HD 场景。在大纲中搜索 Ventral cannon 可找到第 16 组。选中 Muzzle sleeve.L 后按小键盘句点聚焦，转到前下方查看。第 1 帧收轮，第 160 帧放轮。

本次在 Fuselage 下添加了独立外观组件，包含双管槽口、前框、两侧压筋、检修盖板及贴合机腹的边条。28 个网格可独立编辑。维持原有 37 张打包图像与动作，未改原静态工程、Flight V6 兼容场景或导出文件。原高清版可从本仓库 93c1043 的 Modeling/J8F_HD.blend 恢复。

## 照片依据

- 本项目 References/Bottom/R28_S13_underside.png 用于对照机腹整体轮廓。
- [歼-8II ACT 近照](https://github.com/Raven81163700/AeroStores/blob/main/Research/Gun/photos/J8II_ACT_gun_closeup.jpg) 用于观察双管、镂空与前框。
- [歼-8II ACT 侧照](https://github.com/Raven81163700/AeroStores/blob/main/Research/Gun/photos/J8II_ACT_gun_wide.jpg) 用于观察侧面压筋和后段过渡。

歼-8F 照片不能确认精确偏移、后罩接缝与紧固件分布。此版按机腹中心线布置，局部参考同系列验证机作美术复原，仅有外观。

## 检查

逐帧检查原动画第 1 至 336 帧，前起落架和舱门与补件的纵向范围不重叠。重新打开保存的文件，原 348 个网格的顶点、拓扑、材质指派与父级核对一致。新增网格均有 UV，应用修改器后的检查未发现非流形边。
