import pymupdf as fitz, json, re, sys
d=fitz.open(sys.argv[1])
p=d[19]
out=[]
for t in p.find_tables().tables:
    rows=t.extract()[1:]
    cur=[None]*9
    for r in rows:
        r=list(r)
        if r[0] is not None: cur=[None]*9
        if r[5] is not None and r[6] is None: r[6]=''
        for i,v in enumerate(r):
            if v is not None: cur[i]=v
        c=[(x or '').replace('\n','').strip() for x in cur]
        if not c[7]: continue
        out.append(dict(group=c[0],size=c[1],grit=c[2],shank=c[3],qty=c[4],shape=c[5],sub=c[6] if c[6]!='-' else '',code=c[7],price=int(re.sub(r'\D','',c[8])) if re.sub(r'\D','',c[8]) else None))
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
print(len(out))
for o in out[::8]: print(o)
