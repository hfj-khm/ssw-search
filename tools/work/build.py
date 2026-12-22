import json, re, sys, os, shutil
base=sys.argv[1]
m=json.load(open(base+'/work/data.json'))
G={'SSWカーバイドバー':('SSW カーバイドバー','カーバイド'),
 'SSWカーバイドバーサージカル（ レングス ）':('SSW カーバイドバー サージカルレングス','サージカル'),
 'SSWカーバイドバートリミング＆フィニッシング':('SSW カーバイドバー トリミング＆フィニッシング','トリミング＆フィニッシング'),
 'SSW カーバイドバー セーフエンド':('SSW カーバイドバー セーフエンド','セーフエンド'),
 'SSW カーバイドバー フィッシャーオートミー':('SSW カーバイドバー フィッシャーオートミー','フィッシャーオートミー'),
 'SSW カーバイドバーグレートホワイト':('SSW カーバイドバー グレートホワイト','グレートホワイト'),
 'SSW カーバイドバーグレートホワイト ウルトラ':('SSW カーバイドバー グレートホワイト ウルトラ','GWウルトラ'),
 'SSW カーバイドバーエンドセーフエンド':('SSW カーバイドバー エンドセーフエンド','エンドセーフエンド'),
 'SSW スマートバー Ⅱ':('SSW スマートバーⅡ','スマートバーⅡ'),
 'SSW ダイヤモンドバー ジルコニア用GWZ':('SSW ダイヤモンドバー ジルコニア用 GWZ','ジルコニア用GWZ'),
 'SSWダイヤモンドバー':('SSW ダイヤモンドバー','ダイヤモンド')}
EN={'カーバイド':'carbide','ダイヤモンド':'diamond','ラウンド':'round','ペア':'pear','インバーテッドコーン':'inverted cone','フィッシャー':'fissure','テーパー':'taper','ニードル':'needle','フレーム':'flame','エッグ':'egg','フットボール':'football','サージカル':'surgical','セーフエンド':'safe end','クロスカット':'crosscut','シリンダー':'cylinder','バレル':'barrel','アマルガム':'amalgam','グレートホワイト':'great white gw','スマートバー':'smartbur','ジルコニア':'zirconia','トリミング':'trimming finishing','リムーバル':'removal','キュレッタージ':'curettage','ゼックリア':'zekrya','オートミー':'fissurotomy'}
SH={'FG':'フリクショングリップ','FGSS':'フリクショングリップ ショートシャンク','FGSL':'フリクショングリップ サージカルレングス','RA':'コントラアングル','RASL':'コントラアングル サージカルレングス','HP':'ハンドピース'}
import pymupdf as fitz
PDF=fitz.open(base+'/ssw/src.pdf')
def locate(code,page):
    pg=PDF[page-1]; W,H=pg.rect.width,pg.rect.height
    for x in (code,code.replace('-5',''),code[2:] if code.startswith('FG') else code):
        for w in pg.get_text('words'):
            if w[4].replace('★','')==x:
                return [round(w[0]/W-.012,4),round(w[1]/H-.006,4),round(w[2]/W+.012,4),round(w[3]/H+.006,4)]
    return None
out=[]
import openpyxl as _ox
_PL={str(r[1]).strip():r for r in list(_ox.load_workbook(base+'/work/ssw_price.xlsx',data_only=True,read_only=True).worksheets[0].iter_rows(values_only=True))[3:] if r[1] is not None}
_HN={'13B1X10238S00001':'SSW ダイヤモンドバー','13B1X10238S00002':'SSW スマートバー2','13B1X10238S00003':'SSW カーバイドバー'}
for o in m:
    g,cat=G[o['group']]
    shape=re.sub(r'\s+',' ',o['shape']).replace('-','').strip()
    if shape.startswith('テーパー フラットエンド クロスカット'): shape='テーパー フラットエンドクロスカット'
    if shape=='テーパー ラウンドエンド プレイン': shape='テーパー ラウンドエンドプレイン'
    if 'トリミング' in g: shape=shape.replace('トリミング＆フィニッシング','')
    size=o['size'].replace('（','(').replace('）',')')
    qty=o['qty']; img=o['img']; note=''; rec=o.get('rec',False)
    if o['code']=='52003':
        img='p14_combo.jpg'; rec=False; qty='25入'; size='コンボパック'
        note='コンボパック：No.4（52000）×5入、No.6（52001）×10入、No.8（52002）×10入。寸法はNo.4／No.6／No.8の順（52000〜52002の値）。'
        o['spec']={'hd':'1.4 / 1.8 / 2.3','wl':'0.8 / 1.3 / 1.6','tl':'23.5'}
    if o['code']=='18160':
        img='p15_kit.jpg'; rec=False; size=''
        note='379-023F、801-014F、801-018F、856-018F 各1本とバースタンド1個のセット。'
    parts=[g, shape+(' '+o['sub'] if o['sub'] else '')]
    if size: parts.append(('#' if size[0].isdigit() else '')+size)
    if o['grit']: parts.append(o['grit'])
    parts.append(o['shank']+(' '+qty if qty else ''))
    name=' '.join(p for p in parts if p)
    kw=' '.join(v for k,v in EN.items() if k in name)
    U=[]
    if cat=='カーバイド': U=['天然歯切削']
    elif cat=='サージカル': U=['外科（サージカル）']+(['埋伏智歯'] if size=='1703' else [])
    elif cat in ('トリミング＆フィニッシング','セーフエンド'): U=['CR・窩洞の仕上げ']
    elif cat=='フィッシャーオートミー': U=['小窩裂溝','う蝕除去']
    elif cat=='グレートホワイト': U=['メタル除去']+(['修復物除去'] if 'リムーバル' in shape else [])
    elif cat=='GWウルトラ': U=['支台歯形成','修復物除去','メタル除去','マージン調整']
    elif cat=='エンドセーフエンド': U=['エンド（髄腔拡大）']
    elif cat=='スマートバーⅡ': U=['う蝕除去']
    elif cat=='ジルコニア用GWZ': U=['ジルコニア除去','修復物除去']
    elif cat=='ダイヤモンド': U={'コース':['支台歯形成'],'ミディアム':['支台歯形成'],'ファイン':['CR・窩洞の仕上げ']}.get(o['grit'],[])
    kw=kw+' '+' '.join(U)
    if o['code']=='FGCO845KRS018': o['iso']='806 313 544 534 018'
    if o['code']=='FG835014': o['iso']='806 314 108 524 014'
    RPM={'コース':'推奨 140,000rpm／最高 300,000rpm','ミディアム':'推奨 60,000rpm／最高 180,000rpm','ファイン':'推奨 15,000rpm／最高 140,000rpm'}
    rpm=RPM.get(o['grit'],'') if cat=='ダイヤモンド' else ''
    sh=o['shank']
    if cat=='ダイヤモンド': rpm=(rpm+'（添付文書上限 360,000rpm）') if rpm else '最高 360,000rpm（添付文書）'
    elif cat in ('カーバイド','グレートホワイト','フィッシャーオートミー','セーフエンド','トリミング＆フィニッシング','GWウルトラ') and sh=='FG': rpm='最高 360,000rpm（タービン・5倍速HP）'
    elif cat in ('カーバイド','グレートホワイト','フィッシャーオートミー') and sh=='FGSS': rpm='最高 360,000rpm（FGの値を適用）'
    elif sh=='FGSL': rpm='最高 200,000rpm（5倍速HP）'
    elif sh in ('RA','RASL'): rpm='最高 40,000rpm（推定値）'
    elif cat=='ジルコニア用GWZ': rpm='目安 300,000rpm以下（他社届出の添付文書）'
    if cat=='スマートバーⅡ': rpm='最高 5,000rpm（1/10・1/16減速HP）'
    PLN={'18203-5':'SSW カーバイドバー グレートホワイト GWSL2R FG 5入','18205-5':'SSW カーバイドバー グレートホワイト GWSL4R FG 5入','18207-5':'SSW カーバイドバー グレートホワイト GWSL6R FG 5入','18211':'SSW カーバイドバー グレートホワイト GW330S FG 10入','18220-5':'SSW カーバイドバー グレートホワイト GWSL557 FG 5入','18225-5':'SSW カーバイドバー グレートホワイト GWSL1557 FG 5入','15063':'SSW カーバイドバー グレートホワイト GW1S FG 10入','15064':'SSW カーバイドバー グレートホワイト GW2S FG 10入'}
    if o['code'] in PLN: kw=kw+' '+name; name=PLN[o['code']]
    _r=_PL[o['code']]
    det=dict(jan=str(_r[5]),gtin=str(_r[4]),todoke=str(_r[3]),hanbai=_HN.get(str(_r[3]),''))
    gk=''
    if cat in ('カーバイド','グレートホワイト','サージカル'):
        if shape=='ラウンド': gk='round'
        elif shape=='インバーテッドコーン': gk='inv'
        elif shape.startswith('ストレート'): gk='str'
        elif shape.startswith('テーパー'): gk='tap'
        elif shape=='ペア': gk='pear'
    elif cat=='ダイヤモンド':
        gk={'ラウンド':'d_round','インバーテッドコーンロング':'d_inv','ペア':'d_pear','ペアロング':'d_pear','ポインテッドフットボール':'d_foot','バレル':'d_barrel','フラットエンドシリンダー':'d_cyl','フラットエンドテーパー':'d_fet','モディファイドフラットエンドテーパー':'d_kr','ラウンドエンドテーパー':'d_ret','ニードル':'d_needle','フレーム':'d_flame','キュレッタージ':'d_cur'}.get(shape,'')
    elif cat=='トリミング＆フィニッシング':
        if o['sub'] in ('フレーム','ニードル'): gk='flame'
        elif o['sub'] in ('フットボール','エッグ'): gk='egg'
    if not gk:
        if cat=='セーフエンド': gk='safe10' if shape=='10枚刃' else 'safe20'
        elif cat=='グレートホワイト' and shape=='レストレーションリムーバル': gk='grem'
        elif cat=='スマートバーⅡ': gk='smart'
        elif cat=='カーバイド' and shape=='ゼックリア': gk='zek'
        elif cat=='カーバイド' and shape=='アマルガム': gk='amal'
        elif cat=='トリミング＆フィニッシング' and o['sub']=='CFT': gk='cft'
        elif cat=='トリミング＆フィニッシング' and o['sub']=='フラットエンドテーパー': gk='tf_fet'
        elif cat=='フィッシャーオートミー': gk='fiss'
        elif cat=='エンドセーフエンド': gk='endo'
        elif cat=='サージカル' and size=='1703': gk='s1703'
        elif cat=='GWウルトラ': gk='gwu'
        elif cat=='ジルコニア用GWZ': gk={'ラウンド':'gwz_r','エッグ':'gwz_e','コニカル':'gwz_c','キット':'gwz_k'}.get(shape,'')
    SG={'round':'round','d_round':'round','gwz_r':'round','smart':'round','inv':'inv','d_inv':'inv','str':'cyl','d_cyl':'cyl',
        'd_fet':'tapF','d_kr':'tapF','tf_fet':'tapF','d_ret':'tapR','gwu':'tapR','gwz_c':'tapR',
        'pear':'pear','d_pear':'pear','amal':'pear','flame':'flame','d_flame':'flame','d_needle':'flame',
        'egg':'egg','d_foot':'egg','gwz_e':'egg','d_barrel':'barrel'}
    sg=SG.get(gk,'other')
    if gk=='tap': sg='tapR' if 'ラウンドエンド' in shape else 'tapF'
    if gk=='grem': sg='pear' if size.startswith('GW1') else 'cyl'
    su=(cat=='スマートバーⅡ')
    pc={'SSW カーバイドバー':'2ピース構造','SSW ダイヤモンドバー':'1ピース構造'}.get(det.get('hanbai',''),'')
    kw=kw+' 未滅菌'
    if su: kw=kw+' 単回使用 再使用禁止 ディスポ'
    if pc: kw=kw+' '+pc+' '+pc[:4]
    WLFIX={'FG855016':'6.0','FG855S016':'6.0','FG877K012':'6.0','FG877K014':'6.0','18164':'4.2','18162':'1.3','18163':'1.7','18161':'8.0','FG835014':'4.0','FG845010':'4.0','FG845014':'4.0','FG846016':'6.0','FG847018':'8.0','FG848016':'10.0','FG848018':'10.0','FG850012':'10.0','FG850F012':'10.0','FG850014':'10.0','FG850016':'10.0','FG850018':'10.0','FG850F018':'10.0','FG850021':'10.0','FG856018':'8.0','FG856F018':'8.0','FG856021':'8.0','FG858014':'8.0','FG858016':'8.0','FG858F016':'8.0','FG862F012':'8.0','FG862014':'8.0'}
    img={'17707':'p5_023_1156.jpg','17708':'p5_024_1157.jpg','17709':'p5_025_1158.jpg','15020':'p5_026_1556.jpg','15021':'p5_027_1557.jpg','FG830012':'p17_830012.jpg'}.get(o['code'],img)
    if o['code'] in WLFIX: o['spec']=dict(o.get('spec',{}),wl=WLFIX[o['code']])
    out.append(dict(pc=pc,su=su,rpm=rpm,**det,gk=gk,sg=sg,iso=o.get('iso',''),use=U,c=o['code'],n=name,cat=cat,sh=o['shank'],shn=SH.get(o['shank'],''),p=o['price'],pg=o['page']-1,img='img/'+img,r=rec,note=note,kw=kw,sz=size,g=g,shape=(shape+(' '+o['sub'] if o['sub'] else '')).strip(),grit=o['grit'],qty=qty,sp=o.get('spec',{}),box=locate(o['code'],o['page'])))
cats=[]
for x in out:
    if x['cat'] not in cats: cats.append(x['cat'])
tpl=open(base+'/work/page.html').read()
html=tpl.replace('__DATA__',json.dumps(out,ensure_ascii=False,separators=(',',':'))).replace('__CATS__',json.dumps(cats,ensure_ascii=False))
os.makedirs(base+'/site',exist_ok=True); open(base+'/site/ssw-search.html','w').write(html)
print('nobox',[x['c'] for x in out if not x['box']])
os.makedirs(base+'/site/img',exist_ok=True)
for x in set(x['img'] for x in out): shutil.copy(base+'/work/'+x, base+'/site/'+x)
print(len(out), len(set(x['img'] for x in out)), sum(x['r'] for x in out))
for x in out[::15]: print(x['c'],x['n'])
