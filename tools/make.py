#!/usr/bin/env python3
"""Render one carousel: posts/<id>.json -> ig/<id>_<n>.jpg (1080x1350).
JSON: {"slides":[[kind,a,b,c],...], "caption":"..."}  kinds: cover|q|vs|cta
Usage: python3 tools/make.py <id>   (needs node + playwright via iqora/tests/lib_pw.js)"""
import json,html,sys,os,subprocess,pathlib
R=pathlib.Path(__file__).resolve().parent.parent; T=R/'tools'
pid=sys.argv[1]; d=json.load(open(R/'posts'/f'{pid}.json'))
css=(T/'style.css').read_text(); e=html.escape; n=len(d['slides']); out=[]
for i,(k,a,b,c) in enumerate(d['slides'],1):
    if k=="cover": body=f'<div class="kick">{e(a)}</div><h1>{e(b)}</h1><div class="sub">{e(c)}</div>'
    elif k=="q": body=f'<div class="num">{e(a)}</div><h2>{e(b)}</h2><p>{e(c)}</p>'
    elif k=="vs": body=f'<div class="kick">{e(a)}</div><div class="vs"><div class="old"><span>قبل</span>{e(b)}</div><div class="new"><span>با iQkara</span>{e(c)}</div></div>'
    else: body=f'<img class="biglogo" src="logo.png"><h2>{e(b)}</h2><p class="url">{e(c)}</p>'
    f=T/f'_{pid}_{i}.html'
    f.write_text(f'<!doctype html><html dir="rtl"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="card {k}">{body}<div class="foot"><img src="logo.png"><span>iqkara.ir</span><span class="pg">{i}/{n}</span></div></div></body></html>')
    out.append(str(f))
lib=os.environ.get('PW_LIB','/home/claude/iqora/tests/lib_pw.js')
js=f"""const {{chromium}}=require({json.dumps(lib)});(async()=>{{const b=await chromium.launch({{args:['--no-sandbox']}});const p=await b.newPage({{viewport:{{width:1080,height:1350}}}});
for(const f of {json.dumps(out)}){{await p.goto('file://'+f);await p.waitForTimeout(200);await p.screenshot({{path:f.replace('.html','.png')}});}}await b.close();}})();"""
subprocess.run(['node','-e',js],check=True)
from PIL import Image
(R/'ig').mkdir(exist_ok=True)
for i,f in enumerate(out,1):
    Image.open(f.replace('.html','.png')).convert('RGB').save(R/'ig'/f'{pid}_{i}.jpg',quality=90)
    os.remove(f); os.remove(f.replace('.html','.png'))
print('ok',n)
