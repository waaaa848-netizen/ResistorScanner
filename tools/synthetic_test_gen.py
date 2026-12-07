import random, math, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
TRUE={0:(30,30,30),1:(110,60,35),2:(195,35,30),3:(235,110,25),4:(235,205,40),5:(40,140,70),6:(40,80,185),7:(125,60,155),8:(130,130,130),9:(240,240,240),10:(190,150,70),11:(185,185,190)}
E24=[10,11,12,13,15,16,18,20,22,24,27,30,33,36,39,43,47,51,56,62,68,75,82,91]
E96=[round(10**(i/96)*100) for i in range(96)]
def make(seed,cond):
    R=random.Random(seed)
    if cond.get('five'):
        m=R.choice(E96); digs=[int(c) for c in str(m)]; mult=R.randint(0,3); tol=R.choice([1,1,2])
        bands=digs+[mult,tol]; body=(70,130,200) if R.random()<.6 else (215,190,140)
        val=m*10**mult
    else:
        m=R.choice(E24); digs=[int(c) for c in str(m)]; e=R.randint(-1,5); mult=10 if e==-1 else e; tol=R.choice([10,10,10,11])
        bands=digs+[mult,tol]; body=(215,190,140); val=m*(10**e)
    S=4; W,H=320*S,134*S
    tint=cond.get('tint',(1,1,1)); expo=cond.get('expo',1.0)
    paper=(242,242,238)
    img=Image.new('RGB',(W,H),paper); d=ImageDraw.Draw(img)
    if cond.get('clutter'):
        d.rectangle([0,int(H*.85),W,H],fill=(120,90,60))
    L=R.uniform(.62,.8)*W; cx=W/2+R.uniform(-.04,.04)*W; cy=H/2+R.uniform(-.06,.06)*H; ang=math.radians(R.uniform(-6,6)) if cond.get('tilt',True) else 0
    th=R.uniform(.34,.46)*H
    # draw in local coordinates on a separate layer then rotate
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay)
    dl.line([(0,H/2),(W,H/2)],fill=(165,168,172,255),width=int(th*.12))
    x0=W/2-L/2; x1=W/2+L/2
    bc=tuple(int(c+R.uniform(-8,8)) for c in body)
    dl.rounded_rectangle([x0+L*.06,H/2-th*.40,x1-L*.06,H/2+th*.40],radius=int(th*.3),fill=bc)
    dl.ellipse([x0,H/2-th/2,x0+L*.2,H/2+th/2],fill=bc); dl.ellipse([x1-L*.2,H/2-th/2,x1,H/2+th/2],fill=bc)
    k=len(bands); flip=R.random()<.5
    # positions: digits/mult evenly from 22% , tolerance at 80%
    pos=[.2+i*.11 for i in range(k-1)]+[.80]
    if k==5: pos=[.18+i*.1 for i in range(4)]+[.80]
    bw=L*.06
    mask=Image.new('L',(W,H),0); dm=ImageDraw.Draw(mask)
    dm.rounded_rectangle([x0+L*.06,H/2-th*.40,x1-L*.06,H/2+th*.40],radius=int(th*.3),fill=255); dm.ellipse([x0,H/2-th/2,x0+L*.2,H/2+th/2],fill=255); dm.ellipse([x1-L*.2,H/2-th/2,x1,H/2+th/2],fill=255)
    bl=Image.new('RGBA',(W,H),(0,0,0,0)); db=ImageDraw.Draw(bl)
    for b,p in zip(bands,pos):
        p=1-p if flip else p
        col=tuple(max(0,min(255,int(c+R.uniform(-14,14)))) for c in TRUE[b])+(255,)
        xc=x0+p*L; db.rectangle([xc-bw/2,0,xc+bw/2,H],fill=col)
    lay.paste(bl,(0,0),Image.composite(bl.split()[3],Image.new('L',(W,H),0),mask))
    # shading
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
    for y in range(int(H/2-th/2),int(H/2+th/2)):
        t=(y-(H/2-th/2))/th
        a=int(90*max(0,t-.45)/.55)
        ds.line([(0,y),(W,y)],fill=(0,0,0,a))
        if .18<t<.27 and cond.get('glare',True): ds.line([(0,y),(W,y)],fill=(255,255,255,110))
    lay.paste(sh,(0,0),Image.composite(sh.split()[3],Image.new('L',(W,H),0),mask))
    lay=lay.rotate(math.degrees(ang),center=(W/2,H/2),resample=Image.BICUBIC)
    # shadow
    shd=Image.new('L',(W,H),0); ImageDraw.Draw(shd).ellipse([x0,H/2,x1,H/2+th*.7],fill=70); shd=shd.filter(ImageFilter.GaussianBlur(20)).rotate(math.degrees(ang),center=(W/2,H/2))
    img.paste((0,0,0),(int(cx-W/2),int(cy-H/2)),shd)
    img.paste(lay,(int(cx-W/2),int(cy-H/2)),lay)
    img=img.resize((320,134),Image.LANCZOS)
    if cond.get('blur'): img=img.filter(ImageFilter.GaussianBlur(cond['blur']))
    a=np.asarray(img).astype(np.float32)
    a=a*np.array(tint)*expo
    frames=[]
    for f in range(9):
        n=a+np.random.default_rng(seed*31+f).normal(0,cond.get('noise',4),a.shape)
        frames.append(np.clip(n,0,255).astype(np.uint8))
    return bands,flip,val,frames
