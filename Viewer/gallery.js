(function(){
"use strict";
const $=id=>document.getElementById(id),all=selector=>Array.from(document.querySelectorAll(selector));
const info=window.J8;
let active='gallery',view=0,indices=[],magnify=1,x=0,y=0,drag=null;
const picture=$('picture'),img=$('original');
function pressed(el,on){el.classList.toggle('on',on);el.setAttribute('aria-pressed',String(on));}
function selectPage(id){
 active=id;
 all('#pages button').forEach(el=>pressed(el,el.dataset.tab===id));
 all('.pane').forEach(el=>el.hidden=el.id!==id);
 if(id==='model')window.startInspector();
 window.scrollTo(0,0);
}
all('#pages button').forEach(el=>el.onclick=()=>selectPage(el.dataset.tab));
function limit(v,m){return Math.min(m,Math.max(-m,v));}
function apply(){
 const w=picture.clientWidth,h=picture.clientHeight;
 const ratio=img.naturalWidth/(img.naturalHeight||1)||1;
 x=limit(x,Math.max(0,(Math.min(w,h*ratio)*magnify-w)/2));
 y=limit(y,Math.max(0,(Math.min(h,w/ratio)*magnify-h)/2));
 img.style.transform='translate('+x+'px,'+y+'px) scale('+magnify+')';
 picture.classList.toggle('zoomed',magnify>1);
 $('zoom').textContent=magnify>1?'适配':'放大';
}
function zoom(v,clientX,clientY){
 const r=picture.getBoundingClientRect(),a=clientX==null?0:clientX-r.x-r.width/2,b=clientY==null?0:clientY-r.y-r.height/2;
 const old=magnify;magnify=Math.max(1,Math.min(5,v));
 x=a+(x-a)*magnify/old;y=b+(y-b)*magnify/old;apply();
}
function chosen(i,scroll=false){
 view=i;
 const [file,title,cat,desc]=info.views[i];
 img.alt=title;img.src='Renders/'+file+'.png';
 $('size').textContent='';
 $('title').textContent=title;$('description').textContent=desc;
 $('viewCode').textContent=({ortho:'正投影',studio:'全机',close:'特写'})[cat]+'　 /　'+file.slice(0,2);
 $('openView').href=img.src;
 all('.tile').forEach(el=>pressed(el,+el.dataset.id===i));
 const tile=$('tile'+i);
 if(scroll&&tile&&innerWidth>800){
  const grid=$('grid'),r=tile.getBoundingClientRect(),box=grid.getBoundingClientRect();
  if(r.top<box.top+4)grid.scrollTop+=r.top-box.top-14;
  if(r.bottom>box.bottom-4)grid.scrollTop+=r.bottom-box.bottom+14;
 }
 x=y=0;magnify=1;apply();
}
img.onload=()=>{$('size').textContent=img.naturalWidth+' × '+img.naturalHeight;apply()};
img.onerror=()=>{$('size').textContent='请检查 Renders 目录'};
function filter(cat){
 all('#filter button').forEach(el=>pressed(el,el.dataset.cat===cat));
 const grid=$('grid');grid.replaceChildren();indices=[];
 info.views.forEach(([file,title,kind],i)=>{
  if(cat!=='all'&&kind!==cat)return;
  indices.push(i);
  const btn=document.createElement('button');btn.className='tile';btn.id='tile'+i;btn.dataset.id=i;
  const el=new Image();el.src='Viewer/thumbs/'+file+'.jpg';el.alt='';el.loading='lazy';
  el.onerror=()=>{el.onerror=null;el.src='Renders/'+file+'.png'};
  el.style.backgroundColor=kind==='ortho'?'#526473':'#1b2630';
  const caption=document.createElement('span'),num=document.createElement('b');num.textContent=file.slice(0,2);
  caption.append(num,document.createTextNode(title));btn.append(el,caption);
  btn.onclick=()=>{chosen(i);if(innerWidth<=800)$('photoStage').scrollIntoView({block:'start'})};
  grid.append(btn);
 });
 $('count').textContent=indices.length+' 张';
 grid.scrollTop=0;chosen(indices.includes(view)?view:indices[0]);
}
function step(dir){chosen(indices[(indices.indexOf(view)+dir+indices.length)%indices.length],true)}
all('#filter button').forEach(el=>el.onclick=()=>filter(el.dataset.cat));
$('prevView').onclick=()=>step(-1);$('nextView').onclick=()=>step(1);
$('zoom').onclick=()=>zoom(magnify>1?1:2.3);
picture.ondblclick=e=>zoom(magnify>1?1:2.3,e.clientX,e.clientY);
picture.addEventListener('wheel',e=>{if(e.ctrlKey)return;e.preventDefault();zoom(magnify*Math.exp(-e.deltaY*.0014),e.clientX,e.clientY)},{passive:false});
picture.onpointerdown=e=>{if(e.button!==0)return;drag=[e.clientX,e.clientY,x,y];picture.setPointerCapture(e.pointerId)};
picture.onpointermove=e=>{if(!drag||magnify<=1)return;x=drag[2]+e.clientX-drag[0];y=drag[3]+e.clientY-drag[1];apply()};
picture.onpointerup=e=>{
 if(drag&&magnify===1&&Math.abs(e.clientX-drag[0])>63&&Math.abs(e.clientY-drag[1])<42)step(e.clientX<drag[0]?1:-1);
 drag=null;
};
picture.onpointercancel=()=>drag=null;
new ResizeObserver(apply).observe(picture);
async function fullscreen(){
 const area=active==='model'?$('scene'):$('photoStage');
 try{
  if(document.fullscreenElement)await document.exitFullscreen();
  else if(area.requestFullscreen)await area.requestFullscreen();
  else if(active==='gallery')window.open(img.src,'_blank','noopener');
 }catch{if(active==='gallery')window.open(img.src,'_blank','noopener')}
}
$('fullPhoto').onclick=fullscreen;$('full3D').onclick=fullscreen;
window.addEventListener('keydown',e=>{
 if(e.target.matches('input,textarea')||e.ctrlKey||e.altKey||e.metaKey)return;
 if(active==='gallery'){
  if(e.key==='ArrowRight'||e.key==='ArrowLeft'){step(e.key==='ArrowRight'?1:-1);e.preventDefault()}
  if(e.key==='Escape')zoom(1);
 }
 if(active!=='files'&&e.key.toLowerCase()==='f')fullscreen();
 if(active==='model'&&e.key.toLowerCase()==='r')$('resetView').click();
});
function makeLinks(id,items){
 const container=$(id);
 items.forEach(([href,title,note])=>{
  const a=document.createElement('a');a.href=href;
  a.innerHTML='<span>'+title+'</span><small>'+note+'</small><svg><use href="#out"/></svg>';container.append(a);
 });
}
makeLinks('assets',info.assets);makeLinks('reports',info.reports);
for(const [key,title,size] of info.atlases){
 const article=document.createElement('article');article.className='swatch';
 const tex='Textures/'+key+'/J8F_'+key+'_';
 article.innerHTML='<div class="swatchTop"><h3>'+title+'<small>'+key+'</small></h3><span class="resolution">'+size+'²</span></div>'+
 '<div class="maps"><a href="'+tex+'BaseColor.png" title="原始底色"><img loading="lazy" alt="'+key+' 底色" src="Viewer/swatches/'+key+'.jpg"></a><a href="UV/J8F_'+key+'_UV.png" title="透明线框原图"><img loading="lazy" alt="'+key+' UV" src="Viewer/swatches/'+key+'_uv.png"></a></div>'+
 '<div class="mapLinks">'+[['BaseColor','底色'],['Metallic','金属度'],['Roughness','粗糙度'],['Normal','法线'],['AO','AO'],['ORM','ORM']].map(([s,name])=>'<a href="'+tex+s+'.png">'+name+'</a>').join('')+'<a href="UV/Vectors/J8F_'+key+'_UV.svg">SVG</a></div>';
 $('swatches').append(article);
}
filter('all');
if(location.hash.startsWith('#view-')){
 const i=info.views.findIndex(v=>v[0].startsWith(location.hash.slice(6)+'_'));if(i>=0)chosen(i,true)
}
addEventListener('DOMContentLoaded',()=>{if(['#model','#files'].includes(location.hash))selectPage(location.hash.slice(1))});
})();
