# GitHub 仓库说明

本仓库是 J8F_Project 的私有 GitHub 镜像。

## 大文件（Git LFS）

以下三维资产通过 Git LFS 管理，克隆前请先安装并启用 Git LFS：

```powershell
git lfs install
git clone https://github.com/Raven81163700/J8F_Project.git
```

- [Modeling/J8F_HD.blend](Modeling/J8F_HD.blend)（高清可动版，贴图已内嵌，含 Flight V6 兼容场景）
- `Modeling/J8F.blend`（原静态版）
- `Flight/J8F_Flight_V6.blend`（固定飞行构型）
- `Materials/J8F_Materials.blend`
- `Exports/*.glb`
- `Exports/*.fbx`

相应的 `.blend`、`.glb`、`.fbx` 由 `.gitattributes` 交给 Git LFS 处理。

## 未纳入 Git 的渲染产物

为控制仓库体积，`Renders` 下多数逐镜头成图和环绕视频未提交，仅保留：

- `Renders/13_Quarter.png`（README 主图）
- `Renders/Transparent/J8F_Quarter_RGBA.png`（透明底排版图）
- `Renders/index.csv`（镜头清单）

这些渲染图可在本地打开 `Modeling/J8F.blend` 后按 `Documentation/Rebuild.md` 重新生成。
原始完整渲染目录仍保存在项目本地工作目录，不在本仓库中。
因此运行 `Documentation/verify_checksums.py` 时，未提交的渲染文件会显示为缺失，这是预期结果。
