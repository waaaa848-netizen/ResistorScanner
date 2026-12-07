import base64,numpy as np,sys,json
from PIL import Image
from playwright.sync_api import sync_playwright
FS=['07a687aa','c937820a','469ba6ce','1a7c7df9','e58d98eb','8229f1c8']
TRUTH=[1000,1e6,2000,1000,1000,1000]
PAGE=sys.argv[1] if len(sys.argv)>1 else '/home/claude/v2/index.html'
DBG=len(sys.argv)>2
J1="""(b)=>{const raw=atob(b),n=raw.length/3,px=new Uint8ClampedArray(n*4);for(let i=0;i<n;i++){px[i*4]=raw.charCodeAt(i*3);px[i*4+1]=raw.charCodeAt(i*3+1);px[i*4+2]=raw.charCodeAt(i*3+2);px[i*4+3]=255}return px}"""
JS="""(fr)=>{const out=[];let errs={};for(const b of fr){const raw=atob(b),n=raw.length/3,px=new Uint8ClampedArray(n*4);for(let i=0;i<n;i++){px[i*4]=raw.charCodeAt(i*3);px[i*4+1]=raw.charCodeAt(i*3+1);px[i*4+2]=raw.charCodeAt(i*3+2);px[i*4+3]=255}
 const r=__rs.processFrame(px,320,128);if(r.err){errs[r.err]=(errs[r.err]||0)+1}else out.push(r)}
 const f0=out[0];const dbg=f0?{body:f0.body.map(v=>+v.toFixed(0)),bands:f0.bands.map(b=>({l:b.l.map(v=>+v.toFixed(0)),pos:+b.pos.toFixed(2),top:b.cost.map((c,i)=>[c,i]).sort((a,b)=>a[0]-b[0]).slice(0,3).map(x=>x[1]+':'+x[0].toFixed(1))}))}:errs;
 if(out.length<7)return{fail:'frames',errs,dbg};const L=__rs.fuseTest(out);if(!L)return{fail:'nolock',dbg};return{bands:L.res.best.bands,val:L.res.best.val,sure:L.sure,alts:L.res.alts.map(a=>a.val),dbg}}"""
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.goto('file://'+PAGE)
    ok=0
    for f,t in zip(FS,TRUTH):
        im=Image.open(f'/mnt/user-data/uploads/{f}-image.jpg').convert('RGB').crop((75,292,1005,640)).resize((320,128),Image.LANCZOS)
        a=np.asarray(im).astype(np.float32);fr=[np.clip(a+np.random.default_rng(i).normal(0,2,a.shape),0,255).astype(np.uint8) for i in range(9)]
        r=pg.evaluate(JS,[base64.b64encode(x.tobytes()).decode() for x in fr]);good=r.get('val')==t;ok+=good
        print(f, 'TRUE',t,'OK' if good else 'XX', {k:v for k,v in r.items() if k!='dbg'})
        if DBG: print('   ',json.dumps(r['dbg']))
    print('real',ok,'/6')
    b.close()
