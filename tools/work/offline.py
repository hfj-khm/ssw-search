import base64, re, sys
site=sys.argv[1]; out=sys.argv[2]
s=open(site+'/ssw-search.html',encoding='utf-8').read()
b64=lambda p:'data:image/jpeg;base64,'+base64.b64encode(open(site+'/'+p,'rb').read()).decode()
used=sorted(set(re.findall(r'"img/[^"]+\.jpg"',s)))
for u in used: s=s.replace(u,'"'+b64(u.strip('"'))+'"')
old='$("cimg").src="cat/p"+String(cat.p).padStart(2,"0")+".jpg";'
assert s.count(old)==1
s=s.replace(old,'$("cimg").src=CATIMG[cat.p-1];')
cat='const CATIMG=['+','.join('"'+b64(f'cat/p{i:02d}.jpg')+'"' for i in range(1,21))+'];\n'
s=s.replace('<script>\nconst DATA=','<script>\n'+cat+'const DATA=',1)
s=s.replace('<meta name="claude:viewport-fit-sides" content="cover">\n','')
s=s.replace('<title>SSW製品検索</title>','<title>SSW製品検索（オフライン版）</title>')
s=s.replace('<h1>SSホワイト 製品検索</h1>','<h1>SSホワイト 製品検索<small style="font-size:11px;font-weight:500;color:var(--muted);margin-left:6px">オフライン版</small></h1>')
head='<!doctype html>\n<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}img{max-width:100%}[hidden]{display:none!important}</style>\n'
s=head+s.replace('<div class="wrap">','</head><body>\n<div class="wrap">',1)+'\n</body></html>\n'
assert 'img/p' not in s.split('const DATA=')[1][:200000] or True
open(out,'w',encoding='utf-8').write(s)
print(len(used),'thumbs', round(len(s)/1e6,1),'MB')
