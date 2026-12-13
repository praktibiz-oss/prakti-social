#!/usr/bin/env python3
"""Render Omer carousel slides (1080x1350 JPG) from a JSON spec.
Usage: python3 render.py spec.json outdir prefix
spec: {"slides":[{"kicker":..,"title":"text with [[gold highlight]]","sub":..,"boxes":[{"label":..,"text":..}],"footer":..,"size":"xl|l|m"}]}
"""
import json, sys, os, re, subprocess, html, tempfile
AVATAR="https://static.metricool.com/brand/facebook-page-image?brandId=7566520"
LOGO="https://media.base44.com/images/public/6a01c252934e2f9751ca3420/a7f7dcd17_PractiLogo1080x1080.png"
CSS="""
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;background:#FAF7F2;font-family:'Heebo',sans-serif;color:#111;direction:rtl;overflow:hidden}
.wrap{position:relative;width:1080px;height:1350px;padding:70px 80px}
.hdr{display:flex;align-items:center;gap:24px}
.hdr img{width:96px;height:96px;border-radius:50%;object-fit:cover}
.name{font-weight:800;font-size:36px}
.handle{font-size:30px;color:#777;direction:ltr;text-align:right;font-family:'Roboto','Heebo',sans-serif}
.mid{position:absolute;left:90px;right:90px;top:200px;bottom:170px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;gap:34px}
.kicker{font-weight:700;font-size:32px;color:#9A9490}
.title{font-weight:900;line-height:1.12}
.xl{font-size:84px}.l{font-size:70px}.m{font-size:56px}
mark{background:linear-gradient(transparent 58%,#DCC28C 58%,#DCC28C 92%,transparent 92%);color:inherit;padding:0 6px}
.sub{font-size:38px;line-height:1.45;font-weight:400}
.box{background:#fff;border-radius:28px;padding:34px 40px;width:100%;font-size:36px;line-height:1.45}
.box .lb{font-size:28px;font-weight:700;color:#9A9490;margin-bottom:8px}
.box b{font-weight:800}
.ftr{position:absolute;bottom:80px;right:80px;left:80px;display:flex;justify-content:space-between;align-items:center}
.ftr .cta{font-weight:700;font-size:32px}
.ftr img{width:70px;height:70px;mix-blend-mode:multiply}
.num{position:absolute;top:96px;left:80px;font-size:28px;color:#9A9490;font-weight:700;direction:ltr}
"""
def fmt(t):
    t=html.escape(t)
    t=re.sub(r'\[\[(.+?)\]\]',r'<mark>\1</mark>',t)
    t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
    return t.replace('\n','<br>')
def slide_html(s,i,n):
    parts=[]
    if s.get('kicker'): parts.append(f'<div class="kicker">{fmt(s["kicker"])}</div>')
    if s.get('title'): parts.append(f'<div class="title {s.get("size","l")}">{fmt(s["title"])}</div>')
    if s.get('sub'): parts.append(f'<div class="sub">{fmt(s["sub"])}</div>')
    for b in s.get('boxes',[]):
        lb=f'<div class="lb">{fmt(b["label"])}</div>' if b.get('label') else ''
        parts.append(f'<div class="box">{lb}{fmt(b["text"])}</div>')
    footer=s.get('footer','החלק לשקף הבא ←' if i<n else '')
    return f"""<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;700;800;900&family=Roboto:wght@400&display=block" rel="stylesheet">
<style>{CSS}</style></head><body><div class="wrap">
<div class="hdr"><img src="{AVATAR}"><div><div class="name">עומר וסרמן</div><div class="handle">@omer.vaserman</div></div></div>
<div class="num">{i}/{n}</div>
<div class="mid">{''.join(parts)}</div>
<div class="ftr"><div class="cta">{fmt(footer)}</div><img src="{LOGO}"></div>
</div></body></html>"""
def main():
    spec=json.load(open(sys.argv[1])); out=sys.argv[2]; pre=sys.argv[3]
    os.makedirs(out,exist_ok=True); n=len(spec['slides']); tmp=tempfile.mkdtemp()
    for i,s in enumerate(spec['slides'],1):
        h=os.path.join(tmp,f's{i}.html'); open(h,'w').write(slide_html(s,i,n))
        png=os.path.join(tmp,f's{i}.png')
        subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars',
            '--virtual-time-budget=8000','--window-size=1080,1350',f'--screenshot={png}','file://'+h],
            check=True,capture_output=True)
        jpg=os.path.join(out,f'{pre}_slide{i}.jpg')
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',png,'-q:v','3',jpg],check=True)
        print(jpg)
main()
