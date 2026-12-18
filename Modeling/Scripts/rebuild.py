"""Rebuild into a new folder. No web requests or modifications to the released files."""
import argparse, sys, subprocess, shutil, os, hashlib, json
from pathlib import Path

SOURCE=Path(__file__).resolve().parents[2]
def hash_file(path):
    digest=hashlib.sha256()
    with path.open('rb') as f:
        for buf in iter(lambda:f.read(1048576),b''):digest.update(buf)
    return digest.hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dest',required=True,type=Path,help='New build folder outside this project')
    p.add_argument('--blender',default='blender',help='Blender 4.5 executable')
    p.add_argument('--node',default='node',help='Node.js executable, 22.15 or newer for diagnostics')
    p.add_argument('--threads',type=int,default=4)
    p.add_argument('--device',choices=['CPU','AUTO'],default='CPU')
    p.add_argument('--bake',action='store_true',help='Rebake AO. Required after changes to geometry, UVs or object placement')
    p.add_argument('--geometry-only',action='store_true')
    p.add_argument('--skip-audits',action='store_true')
    p.add_argument('--preview',action='store_true',help='Render a small proof of camera 13 at the end')
    cfg=p.parse_args()
    dest=cfg.dest.expanduser().resolve()
    if dest==SOURCE or SOURCE in dest.parents or dest.exists():p.error('Choose a new directory outside the source tree.')
    if not cfg.geometry_only:
        for which in (cfg.blender,cfg.node):
            if not shutil.which(which):p.error('Executable not found: '+which)
    if not 1<=cfg.threads<=256:p.error('Thread count must be between 1 and 256.')
    dest.mkdir(parents=True)
    scripts=dest/'Modeling'/'Scripts'
    shutil.copytree(SOURCE/'Modeling'/'Scripts',scripts,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    cache=dest/'Modeling'/'BuildCache';cache.mkdir()
    for n in ('UV','Materials','Textures','Exports','Renders'):(dest/n).mkdir()
    env={k:v for k,v in os.environ.items() if not k.startswith('J8_')}
    env.update(J8_WORK=str(cache),J8_DEVICE=cfg.device,PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
    master=dest/'Modeling'/'J8F.blend'
    def run(*command,**opts):
        print('>',*[str(x) for x in command],flush=True)
        subprocess.run([str(x) for x in command],env={**env,**opts},check=True)
    def py(name):run(sys.executable,scripts/name)
    def blender(name,read=False,**opts):
        run(cfg.blender,'--background','--factory-startup','--disable-autoexec','--threads',str(cfg.threads),
              *([master] if read else []),'--python-exit-code','1','--python',scripts/name,**opts)
    py('build_geometry.py');py('uv_vectors.py')
    if not cfg.skip_audits:py('audit_uv.py')
    if cfg.geometry_only:return
    if cfg.bake:
        blender('bake.py')
        shutil.copytree(cache/'AO',dest/'Materials'/'Bake')
    else:
        if hash_file(dest/'UV'/'charts.json')!=hash_file(SOURCE/'UV'/'charts.json'):
            raise ValueError('Changed UV chart data. Use --bake to bake this version in a new folder.')
        shutil.copytree(SOURCE/'Materials'/'Bake',cache/'AO')
        shutil.copytree(cache/'AO',dest/'Materials'/'Bake')
    py('paint.py')
    blender('assemble.py',J8_SAVE=str(master))
    blender('material_library.py')
    blender('exports.py',read=True)
    run(cfg.node,scripts/'reduce.mjs')
    py('pack_glb.py')
    if not cfg.skip_audits:
        py('audit_glb.py')
        py('audit_materials.py')
        py('silhouette.py')
        run(cfg.node,scripts/'inspect_uv.mjs')
        blender('verify.py',read=True,J8_CHECK='blend,full,lod1,fbx,obj')
        for tag in ['blend','full','lod1','fbx','obj']:
            res=json.loads((cache/('roundtrip_'+tag+'.json')).read_text('utf8'))
            if any(res[k] for k in ('empty','degenerate','invalid','image_issues')):raise RuntimeError('Round-trip failure: '+tag)
        for tag in ['full','lod1']:
            res=json.loads((cache/(tag+'_geometry.json')).read_text('utf8'))
            if any(res[k] for k in ('degenerate_3d','degenerate_uv','uv_outside','uv_positive_overlaps')):raise RuntimeError('Geometry failure: '+tag)
    if cfg.preview:blender('render.py',read=True,J8_VIEWS='13',J8_SCALE='0.28',J8_SAMPLES='12')
    print('Finished:',dest,flush=True)

if __name__=='__main__':main()

