#!/usr/bin/env python3
"""Designed reel cover (no video frame), 1080x1920; all text inside the 1080x1440 grid crop (y 240-1680).
Usage: design.py <out.jpg> "<tag>" "<title with *highlight*>" "<sub>" [scene]
scene: factory | cash | ask (phone mock) | none (no phone; best with a real photo)
[photo]: real photo background 1080x1920 (Pexels etc.; no line-art then). Nima prefers real photos."""
import sys,html,re,os,json,subprocess,pathlib
D=pathlib.Path(__file__).resolve().parent; out,tag,title,sub=sys.argv[1:5]; scene=sys.argv[5] if len(sys.argv)>5 else 'factory'
photo=os.path.abspath(sys.argv[6]) if len(sys.argv)>6 else ''   # real photo background (e.g. Pexels), 1080x1920
e=lambda s:re.sub(r'\*(.+?)\*',r'<em>\1</em>',html.escape(s))
FACTORY='''<svg class="fac" viewBox="0 0 1080 520" fill="none" stroke="url(#lg)" stroke-width="4" stroke-linejoin="round">
<defs><linearGradient id="lg" x1="0" x2="1"><stop offset="0" stop-color="#18F0A8" stop-opacity=".25"/><stop offset=".5" stop-color="#18F0A8"/><stop offset="1" stop-color="#1ED6E6" stop-opacity=".3"/></linearGradient></defs>
<path d="M0 500 H1080"/><path d="M60 500 V300 L200 380 V300 L340 380 V300 L480 380 V500"/>
<path d="M120 300 V120 h46 V300 M250 340 V160 h40 V340"/><path d="M560 500 V260 h220 V500 M600 300 h40 v40 h-40z M680 300 h40 v40 h-40z M600 380 h40 v40 h-40z M680 380 h40 v40 h-40z"/>
<path d="M820 500 V330 L920 270 L1020 330 V500"/><circle cx="920" cy="400" r="46"/><circle cx="920" cy="400" r="16"/>
<path d="M920 340 v-14 M920 474 v-14 M860 400 h-14 M994 400 h-14 M878 358 l-10-10 M972 452 l-10-10 M878 442 l-10 10 M972 348 l-10 10"/>
<g stroke-width="3" opacity=".6"><path d="M143 110 q-30 -40 10 -70 q30 -20 10 -50"/><path d="M270 150 q-26 -36 8 -62 q26 -18 8 -44"/></g></svg>'''
PHONE={'factory':'''<div class="ph"><div class="ph-h"><img src="logo.png">داشبورد مدیر</div>
<div class="kp"><div><s>فروش ماه</s><b>۹۶۰</b></div><div><s>سود</s><b class="g">۱۸۰</b></div></div>
<div class="bars"><i style="height:45%"></i><i style="height:60%"></i><i style="height:38%" class="lo"></i><i style="height:78%"></i><i style="height:88%"></i></div>
<div class="al">⚠️ ۲ سفارش عقب‌افتاده</div><div class="cap">عددها فرضی</div></div>''',
'cash':'''<div class="ph"><div class="ph-h"><img src="logo.png">نقدینگی هفته</div>
<div class="row"><s>این هفته</s><b class="g">مثبت</b></div><div class="row"><s>هفتهٔ بعد</s><b class="r">کسری</b></div><div class="row"><s>دو هفته بعد</s><b class="g">مثبت</b></div>
<div class="al">⚠️ ۴ چک پرداختی هفتهٔ بعد</div><div class="cap">عددها فرضی</div></div>''',
'ask':'''<div class="ph"><div class="ph-h"><img src="logo.png">بپرس</div>
<div class="q">سود این ماه چقدر شد؟</div><div class="a">مثلاً ۱۸۰ میلیون؛ ۱۲٪ بیشتر از ماه قبل.</div><div class="q">کدام مشتری بدحساب شده؟</div><div class="cap">عددها فرضی</div></div>'''}
h=D/'_d.html'
h.write_text(f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:V;src:url(vazirmatn.woff2)}}*{{margin:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:V;color:#fff;position:relative;contain:paint;
background:radial-gradient(1100px 900px at 100% 10%,rgba(24,240,168,.22),transparent 60%),radial-gradient(1000px 900px at 0% 95%,rgba(30,214,230,.16),transparent 60%),linear-gradient(180deg,#03140F,#010806)}}
body:before{{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(24,240,168,.16) 2px,transparent 2px);background-size:48px 48px;-webkit-mask-image:linear-gradient(180deg,#000 0,transparent 70%)}}
.photo{{position:absolute;inset:0;background:url("{photo}") center/cover;filter:saturate(1.05) contrast(1.08)}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(1,9,7,.95) 0%,rgba(1,9,7,.9) 30%,rgba(1,9,7,.45) 50%,rgba(1,9,7,.1) 65%,rgba(1,9,7,.55) 85%,rgba(1,9,7,.95) 100%),radial-gradient(900px 700px at 0% 100%,rgba(24,240,168,.18),transparent 60%)}}
.ring{{position:absolute;border-radius:50%;border:2px solid rgba(24,240,168,.14)}}
.box{{position:absolute;left:84px;right:84px;top:300px;direction:rtl;text-align:right;z-index:2}}
.tag{{display:inline-flex;align-items:center;gap:14px;font-size:34px;font-weight:800;color:#18F0A8;border:2px solid rgba(24,240,168,.5);background:rgba(24,240,168,.08);padding:10px 32px;border-radius:99px}}
.tag i{{width:14px;height:14px;border-radius:50%;background:#18F0A8;box-shadow:0 0 14px #18F0A8}}
h1{{font-size:112px;line-height:1.24;font-weight:900;margin-top:34px;letter-spacing:-1px}}
em{{font-style:normal;color:#02100B;background:linear-gradient(270deg,#18F0A8,#1ED6E6);padding:0 22px;border-radius:22px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
p{{font-size:44px;line-height:1.6;color:#B9D3C9;font-weight:600;margin-top:26px}}
.fac{{position:absolute;left:0;bottom:330px;width:1080px;opacity:.9;filter:drop-shadow(0 0 18px rgba(24,240,168,.35))}}
.ph{{position:absolute;right:100px;top:960px;width:430px;height:610px;border-radius:64px;background:linear-gradient(170deg,#0B1C17,#050F0C);border:10px solid #1C2B27;
box-shadow:0 0 0 2px #2F4440,0 60px 120px rgba(0,0,0,.7),0 0 120px rgba(24,240,168,.25);padding:46px 30px;direction:rtl;transform:rotate(-5deg);z-index:3}}
.ph-h{{display:flex;align-items:center;gap:14px;font-size:30px;font-weight:800;margin-bottom:26px}}.ph-h img{{width:52px;height:52px;border-radius:14px}}
.kp{{display:flex;gap:14px}}.kp div{{flex:1;background:rgba(255,255,255,.06);border-radius:22px;padding:16px 18px}}.kp s{{text-decoration:none;font-size:22px;color:#9DB9AE;display:block}}.kp b{{font-size:44px;font-weight:900}}
.g{{color:#18F0A8}}.r{{color:#FF6B6B}}
.bars{{display:flex;align-items:flex-end;gap:12px;height:140px;margin:20px 0;direction:ltr}}.bars i{{flex:1;border-radius:10px;background:linear-gradient(0deg,rgba(24,240,168,.3),#18F0A8)}}.bars i.lo{{background:linear-gradient(0deg,rgba(255,107,107,.3),#FF6B6B)}}
.row{{display:flex;justify-content:space-between;font-size:30px;font-weight:700;padding:20px 4px;border-bottom:2px solid rgba(255,255,255,.07)}}.row s{{text-decoration:none;color:#9DB9AE}}
.al{{font-size:26px;font-weight:800;color:#FFB547;background:rgba(255,181,71,.12);border:2px solid rgba(255,181,71,.45);border-radius:20px;padding:14px 18px;margin-top:20px}}
.q,.a{{font-size:27px;line-height:1.5;border-radius:24px;padding:16px 20px;margin-bottom:16px;font-weight:700}}.q{{background:#18F0A8;color:#02100B;margin-left:40px}}.a{{background:rgba(255,255,255,.08);margin-right:40px}}
.cap{{position:absolute;bottom:26px;left:0;right:0;text-align:center;font-size:20px;color:#5E7D72}}
.ft{{position:absolute;left:84px;top:1430px;display:flex;flex-direction:column;gap:18px;direction:ltr;z-index:2}}
.br{{display:flex;align-items:center;gap:18px;font-size:46px;font-weight:900}}.br img{{width:88px;height:88px;border-radius:24px;box-shadow:0 0 40px rgba(24,240,168,.5)}}
.url{{font-size:36px;font-weight:800;color:#02100B;background:linear-gradient(270deg,#18F0A8,#1ED6E6);padding:10px 30px;border-radius:99px;align-self:flex-start}}
</style></head><body>
{'<div class="photo"></div><div class="shade"></div>' if photo else ''}<div class="ring" style="width:700px;height:700px;left:-300px;top:-250px"></div><div class="ring" style="width:1000px;height:1000px;left:-450px;top:-400px"></div>
<div class="box"><span class="tag"><i></i>{html.escape(tag)}</span><h1>{e(title)}</h1><p>{e(sub)}</p></div>
{FACTORY if scene=='factory' and not photo else ''}{PHONE.get(scene,'')}
<div class="ft"><span class="br"><img src="logo.png">iQkara</span><span class="url">iqkara.ir</span></div></body></html>''')
lib=os.environ.get('PW_LIB','/home/claude/iqora/tests/lib_pw.js')
js=f"""const {{chromium}}=require({json.dumps(lib)});(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
await p.goto('file://{h}');await p.waitForTimeout(400);await p.screenshot({{path:{json.dumps(os.path.abspath(out))},type:'jpeg',quality:92}});await b.close();}})();"""
subprocess.run(['node','-e',js],check=True); os.remove(h); print('cover ok',out)
