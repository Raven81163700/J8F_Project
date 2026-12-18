"""Write a transparent, grouped SVG for every UV set from the pre-triangulation charts."""
import gzip, json, html, collections, xml.etree.ElementTree as ET
from settings import ATLAS_SIZE, CACHE, BASE

def run():
    with gzip.open(CACHE/'mesh.json.gz','rt',encoding='utf8') as f:
        db=json.load(f)
    charts=json.loads((BASE/'UV'/'charts.json').read_text(encoding='utf8'))
    assert charts==db['charts']
    edges=collections.defaultdict(set)
    faces=collections.Counter()
    for item in db['parts']:
        for _,xy,index in item['faces']:
            c=charts[index];n=ATLAS_SIZE[c['sheet']]
            x,y,w,h,rot=c['uvbox']
            def point(u,v):
                if rot:u,v=v,1-u
                return round(n*(x+w*u),4),round(n*(1-y-h*v),4)
            points=[point(u,v) for u,v in xy]
            faces[c['sheet']]+=1
            for a,b in zip(points,points[1:]+points[:1]):
                if a!=b:edges[index].add(tuple(sorted((a,b))))
    out=BASE/'UV'/'Vectors';out.mkdir(exist_ok=True)
    def fmt(x):
        return ('%.4f'%x).rstrip('0').rstrip('.')
    stats={}
    for key,N in ATLAS_SIZE.items():
        path=out/f'J8F_{key}_UV.svg'
        total=ng=0
        with path.open('w',encoding='utf8') as outstream:
            outstream.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{N}" height="{N}" viewBox="0 0 {N} {N}" fill="none" stroke="#101722" stroke-width="0.78" stroke-linejoin="round" stroke-linecap="round">\n<title>J-8F / {key} / UVMap</title>\n')
            for c in charts:
                if c['sheet']!=key:continue
                j=c['id']
                assert len(edges[j])>0
                ng+=1
                outstream.write(f'<g id="chart_{j:04d}"><title>{html.escape(c["name"])} | {j}</title>\n')
                lines=[]
                for a,b in sorted(edges[j]):
                    lines.append(f'M{fmt(a[0])} {fmt(a[1])}L{fmt(b[0])} {fmt(b[1])}')
                    total+=1
                    if len(lines)>=500:
                        outstream.write('<path d="' + ''.join(lines)+'"/>\n')
                        lines=[]
                if lines:outstream.write('<path d="' + ''.join(lines)+'"/>\n')
                outstream.write('</g>\n')
            outstream.write('</svg>\n')
        tree=ET.parse(path)
        assert len(tree.getroot().findall('{http://www.w3.org/2000/svg}g'))==ng
        print(key,'groups',ng,'edges',total,'faces',faces[key],flush=True)
        stats[key]=dict(groups=ng,edges=total,faces=faces[key])
    assert sum(x['groups'] for x in stats.values())==len(charts)
    (CACHE/'vectors.json').write_text(json.dumps(stats,indent=2),encoding='utf8')

if __name__=='__main__':run()

