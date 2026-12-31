#!/usr/bin/env python3
"""Reel cover 1080x1920 (text kept inside the 1080x1440 grid crop).
Usage: cover.py <bg.jpg> <out.jpg> "<tag>" "<title with *highlight*>" "<sub>" """
import sys,html,re,os,json,subprocess,pathlib
D=pathlib.Path(__file__).resolve().parent; bg,out,tag,title,sub=sys.argv[1:6]
e=lambda s:re.sub(r'\*(.+?)\*',r'<em>\1</em>',html.escape(s))
h=D/'_c.html'
h.write_text(f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:V;src:url(vazirmatn.woff2)}}*{{margin:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:V;color:#fff;position:relative;contain:paint}}
.bg{{position:absolute;inset:0;background:url("{os.path.abspath(bg)}") center/cover;filter:saturate(1.1) contrast(1.05)}}
.sh{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(1,9,7,.92) 0%,rgba(1,9,7,.88) 38%,rgba(1,9,7,.35) 62%,rgba(1,9,7,.15) 75%,rgba(1,9,7,.85) 100%)}}
.glow{{position:absolute;width:900px;height:900px;border-radius:50%;left:-200px;top:180px;background:radial-gradient(rgba(24,240,168,.22),transparent 65%)}}
.box{{position:absolute;left:84px;right:84px;top:330px;direction:rtl;text-align:right}}
.tag{{display:inline-flex;align-items:center;gap:14px;font-size:36px;font-weight:800;color:#02100B;background:linear-gradient(270deg,#18F0A8,#1ED6E6);padding:12px 34px;border-radius:99px}}
.tag b{{width:0;height:0;border-left:16px solid #02100B;border-top:11px solid transparent;border-bottom:11px solid transparent;transform:scaleX(-1)}}
h1{{font-size:118px;line-height:1.25;font-weight:900;margin-top:40px;text-shadow:0 6px 40px rgba(0,0,0,.6)}}
em{{font-style:normal;color:#02100B;background:linear-gradient(270deg,#18F0A8,#1ED6E6);padding:0 22px;border-radius:22px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
p{{font-size:46px;line-height:1.6;color:#CFE5DC;font-weight:600;margin-top:34px}}
.ft{{position:absolute;left:84px;right:84px;bottom:290px;display:flex;align-items:center;justify-content:space-between;direction:ltr}}
.br{{display:flex;align-items:center;gap:18px;font-size:44px;font-weight:900}}.br img{{width:84px;height:84px;border-radius:22px;box-shadow:0 0 40px rgba(24,240,168,.5)}}
.url{{font-size:38px;font-weight:800;color:#18F0A8}}
</style></head><body><div class="bg"></div><div class="sh"></div><div class="glow"></div>
<div class="box"><span class="tag"><b></b>{html.escape(tag)}</span><h1>{e(title)}</h1><p>{e(sub)}</p></div>
<div class="ft"><span class="br"><img src="logo.png">iQkara</span><span class="url">iqkara.ir</span></div></body></html>''')
lib=os.environ.get('PW_LIB','/home/claude/iqora/tests/lib_pw.js')
js=f"""const {{chromium}}=require({json.dumps(lib)});(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
await p.goto('file://{h}');await p.waitForTimeout(400);await p.screenshot({{path:{json.dumps(os.path.abspath(out))},type:'jpeg',quality:92}});await b.close();}})();"""
subprocess.run(['node','-e',js],check=True); os.remove(h); print('cover ok',out)
