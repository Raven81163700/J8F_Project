(function(){
'use strict';
const $=id=>document.getElementById(id),box=$('scene'),status=$('loading');
const angles=[
 ['全机',[-.58,.48,1],[.22,2.34,0]],
 ['正面',[-1,0,0],[0,2.63,0]],
 ['后面',[1,0,0],[0,2.63,0]],
 ['左侧',[0,0,1],[0,2.7,0]],
 ['右侧',[0,0,-1],[0,2.7,0]],
 ['俯视',[0,1,.0001],[0,2.25,0]],
 ['仰视',[0,-1,.0001],[0,2.25,0]],
 ['舱盖',[-.65,.51,1],[-5.32,3.07,0],4.04,2.28],
 ['主轮',[-.92,-.068,.62],[2.719,.992,2.051],4.19,2.58],
 ['进气口',[-1,.169,.64],[-3.095,2.3,.927],3.46,2.19],
 ['尾部',[1,.296,.33],[8.428,2.348,0],4.31,2.68],
 ['翼面',[.232,1,.635],[2.78,2.128,2.743],7.674,4.96]
];
const internal=['内饰 · 美术近似',[.668,1,.61],[-5.28,2.83,0]];
// Exact perspective fit for non-animated display meshes, using the actual
// four sides of the frustum. Closeups intentionally use a local frame.
function frameShot(T,cam,shot,nodes,solo){
 const target=new T.Vector3(...shot[2]),back=new T.Vector3(...shot[1]).normalize();
 const half=Math.tan(cam.fov*Math.PI/360);
 let dist;
 if(shot.length>3||!nodes.length){
  dist=Math.max((shot[3]||24)/cam.aspect,shot[4]||11)/(2*half);
 }else{
  const right=new T.Vector3().crossVectors(cam.up,back).normalize();
  const up=new T.Vector3().crossVectors(back,right);
  const hy=half*.886,hx=hy*cam.aspect;
  let xl=Infinity,xh=-Infinity,yl=Infinity,yh=-Infinity,front=-Infinity;
  const v=new T.Vector3();
  for(const o of nodes){
   if(solo&&o.userData.surface!=='J8F_Cabin')continue;
   const a=o.geometry.attributes.position;
   for(let i=0;i<a.count;i++){
    v.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld).sub(target);
    const x=v.dot(right),y=v.dot(up),z=v.dot(back);
    xl=Math.min(xl,x-hx*z);xh=Math.max(xh,x+hx*z);
    yl=Math.min(yl,y-hy*z);yh=Math.max(yh,y+hy*z);
    front=Math.max(front,z);
   }
  }
  dist=Math.max((xh-xl)/(2*hx),(yh-yl)/(2*hy),front+cam.near+.05);
  target.addScaledVector(right,(xh+xl)/2).addScaledVector(up,(yh+yl)/2);
 }
 cam.position.copy(target).addScaledVector(back,dist);
 cam.far=Math.max(350,dist+60);cam.updateProjectionMatrix();cam.lookAt(target);
 return {target,dist};
}
let T,renderer,scene,camera,orbit,ground,air,library,matte,wire,initialized=false,loading=false;
let idx=0,mode='pbr',objects=[],ticket=0,custom=false,manual=false;
let lastAspect=1;
function notice(t){status.hidden=!t;status.textContent=t;}
function script(src){
 return new Promise((ok,no)=>{
  const s=document.createElement('script');s.onload=ok;s.onerror=()=>no(new Error('无法打开 '+src));s.src=src;document.head.append(s);
 });
}
function init(){
 T=window.THREE;
 const canvas=document.createElement('canvas');
 const gl=canvas.getContext('webgl2',{antialias:true,alpha:true,powerPreference:'default'});
 if(!gl)throw Error('需要支持 WebGL 2 的浏览器，也可打开渲染图或 Blender 工程。');
 scene=new T.Scene();
 renderer=new T.WebGLRenderer({canvas,context:gl,antialias:true,alpha:true});
 renderer.setPixelRatio(Math.min(1.75,window.devicePixelRatio||1));
 renderer.setClearColor(0x000000,0);renderer.outputColorSpace=T.SRGBColorSpace;
 renderer.toneMapping=T.ACESFilmicToneMapping;
 renderer.toneMappingExposure=1.04;
 canvas.setAttribute('aria-label','歼-8F 静态三维模型');
 box.append(canvas);
 canvas.addEventListener('webglcontextlost',()=>notice('图形上下文中断，请关闭其他大型三维页面后重新打开本页。'));
 const room=new T.RoomEnvironment(),env=new T.PMREMGenerator(renderer);
 const envMap=env.fromScene(room,.035);scene.environment=envMap.texture;scene.environmentIntensity=.65;
 room.dispose();env.dispose();
 scene.add(new T.HemisphereLight(0xe2f1ff,0xa8b3b9,1.16));
 function addLight(color,amt,vec){
  const d=new T.DirectionalLight(color,amt);d.position.set(...vec);scene.add(d);
 }
 addLight(0xfff2dc,1.87,[-5,10,4]);addLight(0xd6eaff,1.42,[3,7,-7]);addLight(0xf7e8cb,.71,[9,3,6]);
 const map=new T.TextureLoader().load(window.j8Ground||'Viewer/ground.png',redraw);
 ground=new T.Mesh(new T.PlaneGeometry(28,16),new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,toneMapped:false}));
 ground.rotation.x=-Math.PI/2;ground.position.y=-.003;ground.renderOrder=-2;scene.add(ground);
 camera=new T.PerspectiveCamera(25,1,.015,350);camera.position.set(-10,11,16);
 orbit=new T.OrbitControls(camera,canvas);orbit.target.set(0,2.4,0);
 orbit.minDistance=.32;orbit.maxDistance=128;orbit.enableDamping=false;orbit.zoomToCursor=true;
 orbit.screenSpacePanning=true;orbit.zoomSpeed=1.3;orbit.rotateSpeed=.74;
 orbit.addEventListener('change',redraw);orbit.addEventListener('start',()=>manual=true);
 matte=new T.MeshStandardMaterial({color:0xa6afb5,metalness:.02,roughness:.6,side:T.DoubleSide});
 wire=new T.MeshBasicMaterial({color:0xbcdcef,wireframe:true,side:T.DoubleSide,toneMapped:false});
 canvas.addEventListener('dblclick',e=>{
  if(!air)return;
  const r=canvas.getBoundingClientRect();
  const xy=new T.Vector2(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height);
  const ray=new T.Raycaster();ray.setFromCamera(xy,camera);
  const hit=ray.intersectObjects(objects.filter(v=>v.visible),false)[0];
  if(hit){
   const center=hit.point.clone();const diff=camera.position.clone().sub(orbit.target);
   camera.position.copy(center).add(diff.multiplyScalar(.63));orbit.target.copy(center);manual=true;orbit.update();redraw();
  }
 });
 initialized=true;
 new ResizeObserver(resize).observe(box);resize();
}
function render(){
 ticket=0;
 if(!initialized||$('model').hidden||box.clientWidth===0)return;
 ground.visible=!!air&&!$('isolate').checked&&camera.position.y>.06&&mode!=='wire';
 renderer.render(scene,camera);
}
function redraw(){if(!ticket)ticket=requestAnimationFrame(render)}
function resize(){
 if(!initialized||!box.clientWidth||!box.clientHeight)return;
 const ratio=box.clientWidth/box.clientHeight;camera.aspect=ratio;camera.updateProjectionMatrix();
 renderer.setSize(box.clientWidth,box.clientHeight,false);
 if(!manual&&Math.abs(ratio-lastAspect)>.001)setView(idx,false);
 lastAspect=ratio;redraw();
}
function setView(n,goExterior=true){
 idx=n;if(goExterior)$('isolate').checked=false;
 const solo=$('isolate').checked,shot=solo?internal:angles[idx];
 [...$('presets').children].forEach((el,i)=>{el.classList.toggle('on',!solo&&n===i);el.setAttribute('aria-pressed',String(!solo&&n===i))});
 $('modelName').textContent=shot[0];
 if(!initialized)return;
 manual=false;
 for(const obj of objects)obj.visible=!solo||obj.userData.surface==='J8F_Cabin';
 const {target,dist}=frameShot(T,camera,shot,objects,solo);
 orbit.maxDistance=Math.max(128,dist*1.35);
 orbit.target.copy(target);orbit.update();redraw();
}
function setMode(next){
 mode=next;
 [...$('materials').children].forEach(el=>{el.classList.toggle('on',mode===el.dataset.mode);el.setAttribute('aria-pressed',String(mode===el.dataset.mode))});
 for(const o of objects)o.material=mode==='pbr'?o.userData.pbr:mode==='clay'?matte:wire;
 if(wire)wire.color.set($('white').checked?0x213847:0xbcdcef);
 redraw();
}
function unload(){
 if(!air)return;
 scene.remove(air);
 const materials=new Set(),images=new Set();
 for(const o of objects){o.geometry.dispose();materials.add(o.userData.pbr)}
 for(const m of materials){for(const t of Object.values(m))if(t&&t.isTexture)images.add(t);m.dispose()}
 for(const t of images){t.dispose();if(t.image&&t.image.close)t.image.close()}
 air=null;objects=[];
}
async function openModel(data,localName){
 const lead=new DataView(data);
 if(data.byteLength<28||lead.getUint32(0,true)!==0x46546c67||lead.getUint32(4,true)!==2)throw Error('请使用本项目提供的 GLB 2.0 文件。');
 const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(data,20,lead.getUint32(12,true))));
 if((doc.images||[]).some(e=>e.uri)||(doc.buffers||[]).some(e=>e.uri)||!(doc.materials||[]).some(e=>e.name==='J8F_Body'))throw Error('请选择本项目的内嵌贴图 GLB。');
 const loaded=await new T.GLTFLoader().parseAsync(data,'');
 unload();air=loaded.scene;air.updateMatrixWorld(true);
 let count=0;
 air.traverse(o=>{
  if(!o.isMesh)return;
  const mat=o.material;
  o.userData.pbr=mat;o.userData.surface=mat.name;
  if(mat.name==='J8F_Glass'){mat.transparent=true;mat.depthWrite=false;o.renderOrder=3;}
  if(mat.map)mat.map.anisotropy=Math.min(6,renderer.capabilities.getMaxAnisotropy());
  objects.push(o);count+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;
 });
 if(!objects.length)throw Error('没有读到网格。');
 scene.add(air);custom=!!localName;
 $('meshInfo').textContent=(localName||'内置轻量版')+'　·　'+count.toLocaleString('en-US')+' 个三角面，'+objects.length+' 个网格。可从 Exports 选择完整 J8F.glb，仅在本机读取。';
 $('modelKicker').textContent=count>150000?'GLB　 /　FULL':'GLB　 /　LOD 1';
 setMode(mode);setView(0);notice('');redraw();
}
async function launch(file){
 if(loading)return;
 loading=true;
 try{
  if(!window.THREE){notice('正在载入本地三维引擎…');await script('Viewer/three.js')}
  if(!initialized){
   if(!window.j8Ground)await script('Viewer/ground.js');
   init();
  }
  notice('正在读取模型与内嵌贴图…');
  if(file){
   if(file.size>210*1024*1024)throw Error('请选择项目内的完整或轻量 GLB 文件。');
   await openModel(await file.arrayBuffer(),file.name);
  }else{
   if(!window.j8Model)await script('Viewer/airframe.js');
   await openModel(window.j8Model.buffer,'');
  }
 }catch(e){notice(e.message||'无法打开三维模型，可在渲染图中查看。');console.warn(e)}
 finally{loading=false;$('pick').value='';}
}
function magnify(fac){
 if(!orbit)return;
 const diff=camera.position.clone().sub(orbit.target);
 camera.position.copy(orbit.target).add(diff.multiplyScalar(fac));manual=true;orbit.update();redraw();
}
angles.forEach((p,i)=>{const btn=document.createElement('button');btn.textContent=p[0];btn.onclick=()=>setView(i);$('presets').append(btn)});
[...$('materials').children].forEach(b=>b.onclick=()=>setMode(b.dataset.mode));
$('modelPlus').onclick=()=>magnify(.75);$('modelMinus').onclick=()=>magnify(1/.75);
$('resetView').onclick=()=>setView(0);
$('light').oninput=()=>{
 const val=+$('light').value;$('lightNumber').textContent=val.toFixed(2);
 if(renderer)renderer.toneMappingExposure=1.04*val;redraw();
};
$('white').onchange=()=>{box.classList.toggle('pale',$('white').checked);setMode(mode)};
$('isolate').onchange=()=>setView(idx,false);
$('pick').onchange=()=>{if($('pick').files[0])launch($('pick').files[0])};
$('embedded').onclick=()=>{if(!air||custom)launch();else setView(0)};
window.startInspector=()=>{if(!air)launch();else{resize();redraw()}};
})();
