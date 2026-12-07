import sys, base64, json, numpy as np
sys.path.insert(0,'/tmp/rt'); from gen import make
from playwright.sync_api import sync_playwright
CONDS={
 'neutral':{},
 'warm light':{'tint':(1.12,1.0,0.72)},
 'cool light':{'tint':(0.9,1.0,1.15)},
 'dim':{'expo':0.6,'noise':6},
 'bright':{'expo':1.15},
 'blur+noise':{'blur':1.2,'noise':7},
 'clutter edge':{'clutter':True},
 '5-band':{'five':True},
 '5-band warm':{'five':True,'tint':(1.1,1,0.78)},
}
SEEDS=int(sys.argv[1]) if len(sys.argv)>1 else 25
OFF=int(sys.argv[3]) if len(sys.argv)>3 else 0
JS="""(fr)=>{const out=[];let errs={};for(const b of fr){const raw=atob(b),n=raw.length/3,px=new Uint8ClampedArray(n*4);for(let i=0;i<n;i++){px[i*4]=raw.charCodeAt(i*3);px[i*4+1]=raw.charCodeAt(i*3+1);px[i*4+2]=raw.charCodeAt(i*3+2);px[i*4+3]=255}
 const r=__rs.processFrame(px,320,134);if(r.err){errs[r.err]=(errs[r.err]||0)+1}else out.push(r)}
 if(out.length<7)return{fail:'frames',errs,ks:out.map(o=>o.k)};const L=__rs.fuseTest(out);if(!L)return{fail:'nolock',ks:out.map(o=>o.k)};return{bands:L.res.best.bands,val:L.res.best.val,sure:L.sure,margin:L.res.margin,alts:L.res.alts.map(a=>a.val)}}"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.goto('file:///home/claude/v2/index.html')
    tot=0;good=0;rows=[]
    for name,c in CONDS.items():
        g=0;sure_wrong=0;fails={}
        for s in range(SEEDS):
            bands,flip,val,frames=make(5000+OFF+s,c)
            r=pg.evaluate(JS,[base64.b64encode(f.tobytes()).decode() for f in frames])
            ok=('val' in r) and abs(r['val']-val)<1e-6*max(1,val)
            g+=ok
            if not ok:
                key=r.get('fail') or ('wrong-sure' if r.get('sure') else 'wrong-unsure')
                fails[key]=fails.get(key,0)+1
                if len(sys.argv)>2: print(name,s,'true',bands,val,'got',r)
        rows.append((name,g,SEEDS,fails));tot+=SEEDS;good+=g
    for r in rows: print(f"{r[0]:14s} {r[1]}/{r[2]}  {r[3]}")
    print('TOTAL',good,'/',tot)
    b.close()
