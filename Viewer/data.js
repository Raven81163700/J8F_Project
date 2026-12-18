window.J8={
 views:[
 ["13_Quarter","全机斜视","studio","左前上方观察。浅灰涂装以 R01 为主参照，未添加无法核实的机号。"],
 ["07_Port_45","左前 45°","studio","闭舱停放，机头、翼面与尾翼处于同一画面。"],
 ["08_Aft_45","右后 45°","studio","从后上方查看机背过渡、尾后金属与翼面标志。"],
 ["19_Profile","地面侧影","studio","低机位长焦透视。与 R01 比较时需考虑照片的焦距和拍摄高度。"],
 ["14_Above","右前俯视","studio","从右前上方查看翼面、机背和深色罩面。"],
 ["01_Front","正面","ortho","按机内向前看的方向定义左右。此处从前方观察，机体左侧位于画面右侧。"],
 ["02_Rear","后面","ortho","外层金属与两个暗腔单独建模。尾腹薄片按地面姿态处理。"],
 ["03_Left","左侧","ortho","正交相机从 −Y 朝向机身。以轮胎触地点为高度基准。"],
 ["04_Right","右侧","ortho","正交相机从 +Y 朝向机身。与左侧图采用相同缩放。"],
 ["05_Top","顶部","ortho","机头朝左。检查翼根、前后缘和尾面展开轮廓。"],
 ["06_Bottom","底部","ortho","机头朝左。展示轮舱与机腹，未附加挂载。"],
 ["09_Canopy","风挡与舱盖","close","双层透明壳、独立罩框和密封边。隔着玻璃能看到头枕和织带。"],
 ["10_Gear","主起落架","close","轮胎沟槽、轮毂、支柱及舱门为独立几何。管线走向仅作外观近似。"],
 ["11_Intake","进气口","close","外层口沿与暗色内衬分件，深处按视觉遮蔽处理。"],
 ["12_Exhaust","尾后金属","close","片状金属表面使用色温与粗糙度变化表现热色。深处为封闭暗面。"],
 ["15_Nose_gear","前起落架","close","前轮轮毂、胎面与侧开舱门。连接细节为静态美术表达。"],
 ["16_Fin","垂尾","close","方向舵独立分件。红黄色标志由矢量路径绘制，绿色边带参考 R01。"],
 ["17_Interior","座舱内饰","close","美术近似。为便于检查，暂时隐藏外壳和玻璃，仪表没有真实读数。"],
 ["18_Wing","主翼表面","close","分离的后缘部件、翼面薄片和点列。蒙皮分块缺少原厂测绘依据。"],
 ["20_Nose","右前机身","close","前机身过渡、深色罩面、风挡与前轮。局部刻线为近似表现。"],
 ["21_Seat","座椅与织带","close","美术近似。独立展示座舱组件，织物、壳体和搭扣使用不同的表面材质。"]
 ],
 assets:[
 ["Modeling/J8F.blend","Blender 工程","4.5 LTS · 194 个网格"],
 ["Exports/J8F.glb","GLB 完整版","279,308 个三角面"],
 ["Exports/J8F_LOD1.glb","GLB 轻量版","98,973 个三角面"],
 ["Exports/J8F.fbx","FBX","36 张内嵌图像"],
 ["Exports/OBJ/J8F.obj","OBJ","配合 MTL 和贴图使用"],
 ["Exports/OBJ/J8F.mtl","材质引用表","OBJ · 相对路径"],
 ["Materials/J8F_Materials.blend","Blender 材质库","9 项资产 · 相对路径"],
 ["UV/README.md","UV 文件索引","PNG、SVG 与分区坐标"],
 ["Renders/Transparent/J8F_Quarter_RGBA.png","透明背景全机图","RGBA · 4200 × 2184"],
 ["Renders/J8F_Turntable.mp4","360° 环绕视频","1080p · 30 帧/秒 · 24 秒"]
 ],
 reports:[
 ["Documentation/Review.html","验收图册","对照结果与局限"],
 ["Documentation/J8F_Portfolio.pdf","作品集 PDF","离线阅读与打印"],
 ["Documentation/UV_Review.html","UV 拉伸检查","两版对照 · 8 个方向"],
 ["Documentation/Diagnostics/Exchange.jpg","回读渲染对照","主工程与两份 GLB"],
 ["Documentation/Limitations.md","还原边界","推估与未制作项目"],
 ["References/index.html","研究图册","来源与使用范围"],
 ["Research/Research_Report.md","研究报告","选材与证据分级"],
 ["Research/Sources/images.csv","图片登记表","来源、视角及权利"],
 ["Research/Structure_Analysis.md","结构分析","证据与建模方法"],
 ["Research/Dimensions/Scale.md","比例与坐标","公开数据及估算"],
 ["Documentation/Quality_Report.md","质量检查","几何、材质和回读"],
 ["Documentation/Rebuild.md","重建说明","脚本与环境"]
 ],
 atlases:[
 ["Body","机体",4096],["Flight","主翼",4096],["Fairing","外罩与机背",4096],["Tail","尾翼",4096],
 ["Hotmetal","尾部金属",2048],["Gear","起落架",2048],["Cabin","座舱",2048],["Trim","边框与细节",2048],["Glass","玻璃",512]
 ]};
