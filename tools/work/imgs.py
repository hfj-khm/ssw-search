import pymupdf as fitz, json, sys, hashlib
d=fitz.open(sys.argv[1]); m=json.load(open(sys.argv[2]))
words={}
for i in range(3,19):
    for w in d[i].get_text('words'):
        words.setdefault(w[4].replace('★',''),[]).append((i,w))
infos={i:d[i].get_image_info(xrefs=True) for i in range(3,19)}
cache={}
from PIL import Image
import io
def compose(d,i,sel,r,path):
    S=5.0
    canvas=Image.new('RGB',(int(r.width*S),int(r.height*S)),'white')
    for t in infos[i]:
        b=fitz.Rect(t['bbox'])
        if not any(abs(b.x0-x.x0)<.01 and abs(b.y0-x.y0)<.01 for x in sel): continue
        pm=fitz.Pixmap(d,t['xref'])
        if pm.alpha: pm=fitz.Pixmap(pm,0)
        if pm.colorspace is None or pm.colorspace.name not in ('DeviceRGB','DeviceGray'): pm=fitz.Pixmap(fitz.csRGB,pm)
        sm=d.xref_get_key(t['xref'],'SMask')
        im=Image.open(io.BytesIO(pm.tobytes('png'))).convert('RGBA')
        if sm[0]=='xref':
            mx=int(sm[1].split()[0]); mp=fitz.Pixmap(d,mx)
            mk=Image.open(io.BytesIO(mp.tobytes('png'))).convert('L').resize(im.size)
            im.putalpha(mk)
        im=im.resize((max(1,int(b.width*S)),max(1,int(b.height*S))),Image.LANCZOS)
        canvas.paste(im,(int((b.x0-r.x0)*S),int((b.y0-r.y0)*S)),im)
    canvas.save(path,quality=82)
for o in m:
    c=o['code']; cands=[c,c.replace('-5',''),c[2:] if c.startswith('FG') else c]
    o['page']=None; o['img']=None
    for x in cands:
        for i,w in words.get(x,[]):
            cx=(w[0]+w[2])/2
            ims=[b for b in (fitz.Rect(t['bbox']) for t in infos[i]) if abs((b.x0+b.x1)/2-cx)<27 and b.y1<w[1] and b.width<60 and b.height>30]
            if not ims: continue
            mb=max(b.y1 for b in ims)
            sel=[b for b in ims if b.y1>mb-15]
            r=fitz.Rect(sel[0])
            for b in sel[1:]: r|=b
            r=fitz.Rect(r.x0-2,r.y0-2,r.x1+2,r.y1+2)
            key=(i,tuple(round(v) for v in r))
            if key not in cache:
                name=f"p{i+1}_{len(cache):03d}.jpg"
                compose(d,i,sel,r,'work/img/'+name)
                cache[key]=name
            stars=[x for x in d[i].get_text('words') if '★' in x[4] and abs((x[0]+x[2])/2-cx)<30 and mb-6<x[1]<w[1]]
            o['rec']=bool(stars)
            o['page']=i+1; o['img']=cache[key]
            break
        if o['img']: break
json.dump(m,open(sys.argv[3],'w'),ensure_ascii=False)
print(len(cache),'images;',sum(1 for o in m if not o['img']),'missing')
print([ (o['code'],o['page']) for o in m if not o['img']])
