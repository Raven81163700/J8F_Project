// Opaque orthographic Z-buffer diagnostic for an unanimated project GLB.
// Requires Node 22.15 or newer for zlib.crc32. No WebGL context needed.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {deflateSync,crc32} from 'node:zlib';
import assert from 'node:assert/strict';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const out=process.env.J8_WORK||path.join(root,'Modeling','BuildCache');
fs.mkdirSync(out,{recursive:true});
function png(w,h,pixels){
 const head=Buffer.alloc(13);head.writeUInt32BE(w);head.writeUInt32BE(h,4);head[8]=8;head[9]=2;
 function chunk(name,data){
  const buf=Buffer.alloc(12+data.length);
  buf.writeUInt32BE(data.length);buf.write(name,4);data.copy(buf,8);
  buf.writeUInt32BE(crc32(buf.subarray(4,-4)),buf.length-4);return buf;
 }
 return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',head),chunk('IDAT',deflateSync(pixels)),chunk('IEND',Buffer.alloc(0))]);
}
function parts(file){
 const stream=fs.readFileSync(path.join(root,'Exports',file));
 const len=stream.readUInt32LE(12),doc=JSON.parse(stream.subarray(20,20+len)),bin=stream.subarray(len+28);
 const get=id=>{
  const a=doc.accessors[id],view=doc.bufferViews[a.bufferView];
  assert(!view.byteStride && !a.sparse);
  const Arr={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];
  return new Arr(bin.buffer,bin.byteOffset+(view.byteOffset||0)+(a.byteOffset||0),a.count*({VEC2:2,VEC3:3,SCALAR:1})[a.type]);
 };
 const data=[];
 for(const o of doc.nodes){
  if(o.mesh==null)continue;
  assert(!o.rotation&&!o.matrix&&!o.scale);
  const tr=o.translation||[0,0,0];
  for(const p of doc.meshes[o.mesh].primitives){
   const v=Float64Array.from(get(p.attributes.POSITION)),uv=get(p.attributes.TEXCOORD_0),ids=get(p.indices);
   for(let i=0;i<v.length;i+=3){
    const z=v[i+1]+tr[1];v[i]+=tr[0];v[i+1]=-v[i+2]-tr[2];v[i+2]=z;
   }
   const ratio=new Float32Array(ids.length/3);
   for(let j=0;j<ids.length;j+=3){
    const a=ids[j],b=ids[j+1],c=ids[j+2];
    const du=uv[b*2]-uv[a*2],dv=uv[b*2+1]-uv[a*2+1],su=uv[c*2]-uv[a*2],sv=uv[c*2+1]-uv[a*2+1];
    let uu=0,uvd=0,vv=0;
    for(let k=0;k<3;k++){
     const u=v[b*3+k]-v[a*3+k],s=v[c*3+k]-v[a*3+k];
     const x=u*sv-s*dv,y=s*du-u*su;
     uu+=x*x;vv+=y*y;uvd+=x*y;
    }
    // Closed form singular value ratio. Common determinant cancels.
    const max=(uu+vv+Math.hypot(uu-vv,2*uvd))/2;
    ratio[j/3]=max/Math.sqrt(Math.max(1e-60,uu*vv-uvd*uvd));
   }
   data.push({v,ids,ratio,name:o.name,mat:doc.materials[p.material].name.slice(4)});
  }
 }
 return data;
}
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const unit=v=>v.map(k=>k/Math.hypot(...v));
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x];
function project(data,dir,tag){
 const back=unit(dir),right=Math.abs(back[2])>.99?[1,0,0]:unit(cross([0,0,1],back)),down=cross(right,back);
 let xmin=1e6,xmax=-1e6,ymin=1e6,ymax=-1e6;
 for(const o of data){
  const q=o.pp=new Float64Array(o.v.length);
  for(let i=0;i<q.length;i+=3){
   const a=o.v.subarray(i,i+3);
   const x=q[i]=dot(a,right),y=q[i+1]=dot(a,down);q[i+2]=dot(a,back);
   xmin=Math.min(x,xmin);xmax=Math.max(x,xmax);ymin=Math.min(y,ymin);ymax=Math.max(y,ymax);
  }
 }
 const w=2400,k=(w-120)/(xmax-xmin),h=Math.ceil((ymax-ymin)*k)+120;
 const count=w*h,depth=new Float64Array(count).fill(-1e8),s=new Float32Array(count),shade=new Uint8Array(count),part=new Int16Array(count);
 let index=-1;
 for(const {pp:q,ratio,ids} of data){
  index++;
  for(let i=0;i<q.length;i+=3){q[i]=(q[i]-xmin)*k+60;q[i+1]=(q[i+1]-ymin)*k+60;q[i+2]*=k;}
  for(let i=0;i<ids.length;i+=3){
   const a=3*ids[i],b=3*ids[i+1],c=3*ids[i+2];
   const x0=q[a],y0=q[a+1],z0=q[a+2],x1=q[b],y1=q[b+1],z1=q[b+2],x2=q[c],y2=q[c+1],z2=q[c+2];
   const L=Math.ceil(Math.min(x0,x1,x2)),R=Math.floor(Math.max(x0,x1,x2));
   const top=Math.ceil(Math.min(y0,y1,y2)),bottom=Math.floor(Math.max(y0,y1,y2));
   const ax=x1-x0,ay=y1-y0,az=z1-z0,bx=x2-x0,by=y2-y0,bz=z2-z0,area=ax*by-ay*bx;
   if(L>R||top>bottom||Math.abs(area)<1e-10)continue;
   const nx=ay*bz-az*by,ny=az*bx-ax*bz;
   const intensity=Math.round(84+97*Math.max(0,(area*.75-.3*nx-.58*ny)*Math.sign(area)/Math.hypot(nx,ny,area)));
   for(let y=top;y<=bottom;y++){
    const dy=y-y0;
    for(let x=L;x<=R;x++){
     const dx=x-x0,u=(dx*by-dy*bx)/area;
     if(u<0||u>1)continue;
     const v=(dy*ax-dx*ay)/area;
     if(v<0||v+u>1)continue;
     const z=z0+az*u+bz*v,j=y*w+x;
     if(z<=depth[j])continue;
     s[j]=ratio[i/3];depth[j]=z;shade[j]=intensity;part[j]=index;
    }
   }
  }
 }
 let coverage=0,moderate=0,high=0;const freq=new Uint32Array(data.length);
 const pix=Buffer.alloc((3*w+1)*h);
 for(let i=0,j=1;i<count;i++){
  const t=shade[i];
  if(!t){pix[j]=19;pix[j+1]=30;pix[j+2]=40;}
  else{
   coverage++;
   if(s[i]>2){
    moderate++;freq[part[i]]++;
    if(s[i]>4){high++;pix[j]=252;pix[j+1]=72;pix[j+2]=68;}
    else{pix[j]=255;pix[j+1]=183;pix[j+2]=58;}
   }else{pix[j]=t-14;pix[j+1]=t+8;pix[j+2]=t+22;}
  }
  j+=3+(i%w===w-1?1:0);
 }
 fs.writeFileSync(path.join(out,tag+'.png'),png(w,h,pix));
 const pc=n=>Number((n*100/coverage).toFixed(4));
 const top=Array.from(freq,(count,i)=>[data[i].name,count]).filter(x=>x[1]>0).sort((a,b)=>b[1]-a[1]).slice(0,5);
 console.log(tag,coverage,pc(moderate),pc(high),top[0]);
 return {width:w,height:h,covered:coverage,pixelsAbove2:moderate,pixelsAbove4:high,percentAbove2:pc(moderate),percentAbove4:pc(high),top};
}
const views={Front:[-1,0,0],Rear:[1,0,0],Left:[0,-1,0],Right:[0,1,0],Top:[0,0,1],Bottom:[0,0,-1],Port45:[-1,-1,.496],Aft45:[1,1,.515]};
const result={test:'Orthographic single-sample opaque first surface, including glass. Black-blue background. Gold for >2 through 4, red for >4. Ratio of Jacobian singular values.'};
for(const [tag,file] of [['full','J8F.glb'],['lod1','J8F_LOD1.glb']]){
 const data=parts(file);result[tag]={};
 for(const [key,d] of Object.entries(views))result[tag][key]=project(data,d,'UV_'+tag+'_'+key);
}
fs.writeFileSync(path.join(out,'uv_visibility.json'),JSON.stringify(result,null,2));

