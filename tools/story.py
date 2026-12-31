#!/usr/bin/env python3
"""Story image for a post: posts/<id>.json "story":[title, sub, cta] -> ig/<id>_story.jpg (1080x1920).
The post's cover (ig/<id>_1.jpg) is shown as a tilted card. *word* = highlight.
Usage: python3 tools/story.py <id>"""
import json,html,sys,os,re,subprocess,pathlib,shutil
R=pathlib.Path(__file__).resolve().parent.parent; T=R/'tools'
pid=sys.argv[1]; d=json.load(open(R/'posts'/f'{pid}.json')); t,s,c=d['story']
def e(x): return re.sub(r'\*(.+?)\*',r'<em>\1</em>',html.escape(x))
shutil.copy(R/'ig'/f'{pid}_1.jpg',T/'_cover.jpg')
f=T/f'_{pid}_story.html'
f.write_text(f'''<!doctype html><html dir="rtl"><head><meta charset="utf-8"><style>{(T/'style.css').read_text()} body{{height:1920px}}</style></head><body><div class="st">

<span class="new"><i></i>پست تازه</span><h1>{e(t)}</h1><div class="sub">{e(s)}</div>
<div class="shot"><img src="_cover.jpg"></div>
<div class="go"><b>{e(c)}</b><span>@iq.kara · iqkara.ir</span></div></div></body></html>''')
lib=os.environ.get('PW_LIB','/home/claude/iqora/tests/lib_pw.js')
js=f"""const {{chromium}}=require({json.dumps(lib)});(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
await p.goto('file://{f}');await p.waitForTimeout(300);await p.screenshot({{path:'{T}/_st.png'}});await b.close();}})();"""
subprocess.run(['node','-e',js],check=True)
from PIL import Image
Image.open(T/'_st.png').convert('RGB').save(R/'ig'/f'{pid}_story.jpg',quality=92)
for x in [f,T/'_st.png',T/'_cover.jpg']: os.remove(x)
print('ok story',pid)
