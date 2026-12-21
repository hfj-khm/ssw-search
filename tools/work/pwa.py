# Builds an installable, offline-capable web app (PWA) from site/ into an output folder.
# Usage: python3 -I pwa.py <site_dir> <out_dir>
import sys, os, shutil, hashlib, json
from PIL import Image, ImageDraw, ImageFont

site, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
for sub in ('img', 'cat'):
    if os.path.isdir(os.path.join(out, sub)):
        shutil.rmtree(os.path.join(out, sub))
    shutil.copytree(os.path.join(site, sub), os.path.join(out, sub))

s = open(os.path.join(site, 'ssw-search.html'), encoding='utf-8').read()
s = s.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
head = '''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0b6fb0">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="SSW検索">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="icon" href="icon-192.png">
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}img{max-width:100%}[hidden]{display:none!important}</style>
'''
reg = '''<script>
if("serviceWorker" in navigator){
  const hadCtl=!!navigator.serviceWorker.controller;
  try{if(sessionStorage.getItem("ssw-upd")){sessionStorage.removeItem("ssw-upd");setTimeout(()=>typeof toast==="function"&&toast("最新のデータに更新しました"),300);}}catch(_){}
  navigator.serviceWorker.register("sw.js",{updateViaCache:"none"}).then(r=>{
    const chk=()=>{try{r.update();}catch(_){}};
    document.addEventListener("visibilitychange",()=>{if(document.visibilityState==="visible")chk();});
    addEventListener("pageshow",chk);
    navigator.serviceWorker.addEventListener("message",e=>{
      if(e.data!=="ready")return;
      if(hadCtl){try{sessionStorage.setItem("ssw-upd","1");}catch(_){}location.reload();}
      else if(typeof toast==="function")toast("圏外でも使えるようになりました");
    });
  }).catch(()=>{});
}
</script>
'''
s = head + s.replace('<div class="wrap">', '</head><body>\n<div class="wrap">', 1) + '\n' + reg + '</body></html>\n'
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(s)

# icons
def icon(size, path):
    im = Image.new('RGB', (size, size), '#0b6fb0')
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(size * 0.30))
    t = 'SSW'
    w = d.textlength(t, font=f)
    d.text(((size - w) / 2, size * 0.24), t, font=f, fill='white')
    # simple bur: shank + tapered head
    y = size * 0.70; h = size * 0.055
    d.rounded_rectangle([size * 0.46, y - h / 2, size * 0.84, y + h / 2], radius=h / 2, fill='#cfe3f2')
    d.polygon([(size * 0.16, y - h * 0.25), (size * 0.47, y - h * 1.6), (size * 0.47, y + h * 1.6), (size * 0.16, y + h * 0.25)], fill='white')
    im.save(os.path.join(out, path))
for n in (180, 192, 512):
    icon(n, f'icon-{n}.png')

manifest = {
    "name": "SSホワイト 製品検索", "short_name": "SSW検索", "lang": "ja",
    "start_url": "./", "scope": "./", "display": "standalone",
    "background_color": "#f2f5f8", "theme_color": "#0b6fb0",
    "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
              {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
open(os.path.join(out, 'manifest.webmanifest'), 'w', encoding='utf-8').write(json.dumps(manifest, ensure_ascii=False, indent=1))

files = ['./', 'index.html', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png']
files += ['img/' + f for f in sorted(os.listdir(os.path.join(out, 'img')))]
files += ['cat/' + f for f in sorted(os.listdir(os.path.join(out, 'cat')))]
hsh = hashlib.sha1()
for f in files[1:]:
    hsh.update(open(os.path.join(out, f), 'rb').read())
ver = hsh.hexdigest()[:10]
sw = '''// Offline cache for the SSW search app. The version changes whenever any file changes.
const CACHE="ssw-%s";
const FILES=%s;
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()));});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith("ssw-")&&k!==CACHE).map(k=>caches.delete(k))))
  .then(()=>self.clients.claim()).then(()=>self.clients.matchAll()).then(cs=>cs.forEach(c=>c.postMessage("ready"))));});
self.addEventListener("fetch",e=>{
  const r=e.request;if(r.method!=="GET")return;
  const u=new URL(r.url);
  if(u.origin!==location.origin)return; // fonts etc.: network only, the page falls back to system fonts offline
  if(u.pathname.includes("/hf/"))return; // the HF search app in hf/ has its own service worker
  if(r.mode==="navigate"){e.respondWith(caches.match("index.html").then(m=>m||fetch(r)));return;}
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(m=>m||fetch(r)));
});
''' % (ver, json.dumps(files))
open(os.path.join(out, 'sw.js'), 'w', encoding='utf-8').write(sw)
print('version', ver, 'files', len(files))
