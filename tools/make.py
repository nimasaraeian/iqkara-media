#!/usr/bin/env python3
"""Render one carousel (design v2): posts/<id>.json -> ig/<id>_<n>.jpg (1080x1350).
JSON: {"tag":"نقدینگی", "slides":[[kind,a,b,c,(ui)],...], "caption":"..."}
kinds: cover(kick,title,sub) | q(num,title,text) | stat(big,title,text) | list(kick,title,"a|b|c")
       | vs(kick,before,after) | cta(kick,title,url)
*word* in a title = highlighted. Optional 5th item ui (a visual card under the text):
  {"type":"rows","title":"..","rows":[["label","value","ok|w|bad"],..]}
  {"type":"bars","title":"..","bars":[[label,height0-100,"lo"?],..]}
  {"type":"alert","icon":"🔔","title":"..","text":".."}
Usage: python3 tools/make.py <id>   (needs node + playwright via iqora/tests/lib_pw.js, env PW_LIB)"""
import json,html,sys,os,re,subprocess,pathlib
R=pathlib.Path(__file__).resolve().parent.parent; T=R/'tools'
pid=sys.argv[1]; d=json.load(open(R/'posts'/f'{pid}.json'))
css=(T/'style.css').read_text(); n=len(d['slides']); out=[]; tag=d.get('tag','دستیار هوشمند مدیر')
def e(s): return re.sub(r'\*(.+?)\*',r'<em>\1</em>',html.escape(s))
def ui(u):
    if not u: return ''
    t=f'<div class="t">{e(u.get("title",""))}</div>' if u.get('title') else ''
    if u['type']=='rows':
        rs=''.join(f'<div class="row"><s>{e(r[0])}</s><span class="{r[2] if len(r)>2 else ""}">{e(r[1])}</span></div>' for r in u['rows'])
        return f'<div class="ui">{t}{rs}</div>'
    if u['type']=='bars':
        bs=''.join(f'<div><i class="{b[2] if len(b)>2 else ""}" style="height:{b[1]}%"></i><span>{e(b[0])}</span></div>' for b in u['bars'])
        return f'<div class="ui">{t}<div class="bars">{bs}</div></div>'
    if u['type']=='alert':
        return f'<div class="ui"><div class="alert"><div class="ai">{u.get("icon","🔔")}</div><div><h4>{e(u["title"])}</h4><div>{e(u["text"])}</div></div></div></div>'
    return ''
for i,s in enumerate(d['slides'],1):
    k,a,b,c=s[:4]; u=ui(s[4] if len(s)>4 else None)
    if k=="cover": body=f'<div class="kick">{e(a)}</div><h1>{e(b)}</h1><div class="sub">{e(c)}</div>{u}'
    elif k=="q": body=f'<div class="qhead"><div class="num">{e(a)}</div></div><h2>{e(b)}</h2><p>{e(c)}</p>{u}'
    elif k=="stat": body=f'<div class="big">{e(a)}</div><h2>{e(b)}</h2><p>{e(c)}</p>{u}'
    elif k=="list": body=f'<div class="kick">{e(a)}</div><h2>{e(b)}</h2><div class="list">'+''.join(f'<div><b>✓</b>{e(x)}</div>' for x in c.split('|'))+f'</div>{u}'
    elif k=="vs": body=f'<div class="kick">{e(a)}</div><div class="vs"><div class="old"><div class="ic">✕</div><div><span>قبل</span>{e(b)}</div></div><div class="new"><div class="ic">✓</div><div><span>با iQkara</span>{e(c)}</div></div></div>{u}'
    else: body=f'<img class="biglogo" src="logo.png"><div class="kick">{e(a)}</div><h2>{e(b)}</h2><div><span class="btn">{html.escape(c)}</span></div><div class="acts"><span>🔖 ذخیره کنید</span><span>↗ بفرستید برای همکار</span></div>'
    left=f'<span class="swipe"><b>←</b>ورق بزنید</span>' if i==1 else f'<span class="pg">{i}/{n}</span>'
    foot=f'<div class="foot"><div class="bar"><i style="width:{i*100/n:.0f}%"></i></div>{left}</div>'
    top=f'<div class="top"><span class="tag">{html.escape(tag)}</span><span class="brand"><img src="logo.png">iQkara</span></div>' if k!='cta' else ''
    f=T/f'_{pid}_{i}.html'
    f.write_text(f'<!doctype html><html dir="rtl"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="card k-{k}">{top}{body}{foot}</div></body></html>')
    out.append(str(f))
lib=os.environ.get('PW_LIB','/home/claude/iqora/tests/lib_pw.js')
js=f"""const {{chromium}}=require({json.dumps(lib)});(async()=>{{const b=await chromium.launch({{args:['--no-sandbox']}});const p=await b.newPage({{viewport:{{width:1080,height:1350}}}});
const bad=[];for(const f of {json.dumps(out)}){{await p.goto('file://'+f);await p.waitForTimeout(250);
const o=await p.evaluate(()=>{{const c=document.querySelector('.card');return c.scrollHeight>c.clientHeight+2||[...document.querySelectorAll('.card *')].some(x=>{{const r=x.getBoundingClientRect();return r.bottom>1350||r.right>1080||r.left<0}})}});
if(o)bad.push(f);await p.screenshot({{path:f.replace('.html','.png')}});}}await b.close();if(bad.length){{console.log('OVERFLOW',bad.join(' '));}}}})();"""
r=subprocess.run(['node','-e',js],check=True,capture_output=True,text=True); print(r.stdout.strip())
from PIL import Image
(R/'ig').mkdir(exist_ok=True)
for i,f in enumerate(out,1):
    Image.open(f.replace('.html','.png')).convert('RGB').save(R/'ig'/f'{pid}_{i}.jpg',quality=92)
    os.remove(f); os.remove(f.replace('.html','.png'))
print('ok',n)
