import pymupdf as fitz, json, re
d=fitz.open('ssw/src.pdf'); m=json.load(open('work/data.json'))
def spec(code,page):
    pg=d[page-1]; ws=pg.get_text('words')
    cands=(code,code.replace('-5',''),code[2:] if code.startswith('FG') else code)
    cw=next((w for w in ws if w[4].replace('★','') in cands),None)
    if not cw: return {}
    cx=(cw[0]+cw[2])/2; cy=cw[1]
    def val(y):
        c=[w for w in ws if abs(w[1]-y)<3 and abs((w[0]+w[2])/2-cx)<26]
        return c[0][4] if c else ''
    def lab(t): return [w for w in ws if w[4]==t and w[2]<cw[0]+2]
    r={}
    for k,t in (('hd','ヘッド径（mm）'),('wl','作業部長（mm）')):
        L=[w for w in lab(t) if w[1]<cy and cy-w[1]<300]
        if L: r[k]=val(max(w[1] for w in L))
    L=[w for w in lab('全') if w[1]>cy and w[1]-cy<35]
    if L: r['tl']=val(min(w[1] for w in L))
    if code in ('18160','52003'): r={}
    return {k:v for k,v in r.items() if v and v not in ('ー','－','-')}
for o in m: o['spec']=spec(o['code'],o['page'])
json.dump(m,open('work/data.json','w'),ensure_ascii=False)
from collections import Counter
print(Counter(tuple(sorted(o['spec'])) for o in m))
for o in m[::20]: print(o['code'],o['size'],o['spec'])
print([ (o['code'],o['size'],o['spec']) for o in m if len(o['spec'])<3])
