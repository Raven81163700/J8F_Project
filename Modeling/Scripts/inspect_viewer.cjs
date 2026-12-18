// Offline unit checks for GLB decoding and frustum math. No web page, GPU or UI.
const path=require('path'),fs=require('fs'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../..'),V=path.join(root,'Viewer');
const cache=process.env.J8_WORK||path.join(root,'Modeling','BuildCache');
fs.mkdirSync(cache,{recursive:true});
global.window=global;global.self=global;
require(path.join(V,'three.js'));
require(path.join(V,'data.js'));
require(path.join(V,'ground.js'));
require(path.join(V,'airframe.js'));
const T=global.THREE;
assert.equal(T.REVISION,'180');
assert.equal(new Set(J8.views.map(a=>a[0])).size,J8.views.length);
assert.equal(Buffer.compare(j8Model,fs.readFileSync(path.join(root,'Exports/J8F_LOD1.glb'))),0);
assert.equal(Buffer.compare(Buffer.from(j8Ground.split(',')[1],'base64'),fs.readFileSync(path.join(V,'ground.png'))),0);
const sampleRoom=new T.RoomEnvironment();
assert(sampleRoom.children.length);sampleRoom.dispose();
for(const [file] of J8.views){
 assert(fs.existsSync(path.join(root,'Renders',file+'.png')));
 assert(fs.existsSync(path.join(V,'thumbs',file+'.jpg')));
}
const source=fs.readFileSync(path.join(V,'inspect.js'),'utf8');
const definition=source.slice(source.indexOf('const angles='),source.indexOf('let T,renderer'));
const vm=require('node:vm');
const {angles,internal,frameShot}=vm.runInNewContext(definition+'({angles,internal,frameShot})');
const results={version:T.REVISION,views:J8.views.length,orthographic:J8.views.filter(a=>a[2]==='ortho').length,models:[]};
// Node has no graphical canvas. This shim reads only the PNG header to allow
// glTF material/image reference validation. Pixel streams are verified separately in Pillow.
global.createImageBitmap=async blob=>{
 const data=Buffer.from(await blob.arrayBuffer());
 assert.equal(data.subarray(1,4).toString(),'PNG');
 return {width:data.readUInt32BE(16),height:data.readUInt32BE(20),close(){}};
};
async function check(src,key){
 const obj=await new T.GLTFLoader().parseAsync(src,'');
 const nodes=[],mats=new Set();
 let nt=0,verts=0;
 obj.scene.updateMatrixWorld(true);
 obj.scene.traverse(o=>{
  if(!o.isMesh)return;
  let m=o.material;
  assert(m.map&&m.normalMap&&m.aoMap&&m.roughnessMap&&m.metalnessMap);
  assert(m.map.image.width>0);
  assert(m.map.colorSpace==='srgb');
  assert(m.normalMap.colorSpace!==T.SRGBColorSpace);
  if(m.name==='J8F_Glass')assert(m.transparent&&m.opacity<.25);
  o.userData.surface=m.name;
  mats.add(m.name);nodes.push(o);nt+=o.geometry.index.count/3;verts+=o.geometry.attributes.position.count;
 });
 const rec={tag:key,meshes:nodes.length,materials:mats.size,triangles:nt,vertices:verts,frustum:[]};
 console.log(key,rec);assert.equal(mats.size,9);
 assert.equal(nt,key==='full'?279308:98973);
 const v=new T.Vector3();
 for (const ratio of [1.92,1.52,1.1,0.74,2.46,0.4,3.4]){
  let bounds=[];
  for(const s of [...angles.slice(0,7),internal]){
   const [name]=s;
   const cam=new T.PerspectiveCamera(25,ratio,.015,350);
   const {target,dist}=frameShot(T,cam,s,nodes,s===internal);
   const controls=new T.OrbitControls(cam);
   controls.target.copy(target);controls.minDistance=.32;controls.maxDistance=Math.max(128,dist*1.35);controls.update();
   cam.updateMatrixWorld(true);cam.updateProjectionMatrix();
   const projection=new T.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
   const bb=new T.Box3();
   for(const o of nodes){
    if(s===internal&&o.material.name!=='J8F_Cabin')continue;
    const m=new T.Matrix4().multiplyMatrices(projection,o.matrixWorld);
    const attr=o.geometry.attributes.position;
    for(let j=0;j<attr.count;j++){v.fromBufferAttribute(attr,j).applyMatrix4(m);bb.expandByPoint(v)}
   }
   const r=[bb.min.x,bb.min.y,bb.max.x,bb.max.y].map(v=>Number(v.toFixed(4)));
   bounds.push({name,bounds:r});
   assert(r.every(x=>Number.isFinite(x)&&Math.abs(x)<.89),'CLIPPED '+name+' '+ratio+' '+r);
   assert(bb.min.z>-1&&bb.max.z<1);
   assert(Math.max(...r.map(Math.abs))>.875);
  }
  rec.frustum.push({aspect:ratio,projections:bounds});
  if(ratio===1.52)console.log(bounds);
 }
 results.models.push(rec);
}
(async()=>{
 await check(j8Model.buffer,'lod1');
 const b=fs.readFileSync(path.join(root,'Exports/J8F.glb'));
 await check(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),'full');
 results.condition='Non-UI GLTFLoader mesh and texture references. PNG headers only in this check. Clip-space extents of complete exterior and isolated interior meshes.';
 fs.writeFileSync(path.join(cache,'viewer_math.json'),JSON.stringify(results,null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
