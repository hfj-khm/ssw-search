import pymupdf as fitz, json, re
d=fitz.open('ssw/src.pdf'); m=json.load(open('work/data.json'))
for o in m:
    o.pop('iso',None); o.pop('iso_orig',None)
    pg=d[o['page']-1]; ws=pg.get_text('words'); c=o['code']
    cw=next((w for w in ws if w[4].replace('★','') in (c,c[2:] if c.startswith('FG') else c)),None)
    if not cw: continue
    cx=(cw[0]+cw[2])/2
    lab=[w for w in ws if w[4]=='ISO' and w[2]<cw[0] and 0<w[1]-cw[1]<14]
    if not lab: continue
    y=lab[0][1]
    row=sorted([w for w in ws if abs(w[1]-y)<3 and abs((w[0]+w[2])/2-cx)<40 and w[4]!='ISO'],key=lambda w:w[0])
    # keep words nearest the code column: cluster within 34pt of center
    s=' '.join(w[4] for w in row if abs((w[0]+w[2])/2-cx)<34)
    if re.fullmatch(r'\d{3}( \d{3}){4}',s):
        o['iso_orig']=s
        p=s.split(); 
        if p[1]=='315': p[1]='314'
        o['iso']=' '.join(p)
json.dump(m,open('work/data.json','w'),ensure_ascii=False)
from collections import Counter
print(sum(1 for o in m if 'iso' in o),'with ISO')
print([(o['code'],o['iso_orig']) for o in m if o.get('iso_orig','').split()[1:2]==['315']])
print([ (o['code'],o['iso']) for o in m if 'iso' in o][:6])
print('diamond without iso',[o['code'] for o in m if 'ダイヤ' in o['group'] and 'iso' not in o])
