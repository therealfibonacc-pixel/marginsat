import base64
from playwright.sync_api import sync_playwright
C='#8a1c34';D='#4d0a1b';R='#d9405c';P='#f6d5d8';P2='#eeb3ba';W='#fffafa'
M=f'''<path d="M352 240A262 262 0 0 1 501 477V648H500A148 148 0 0 1 352 500H350V240Z" fill="{P}"/><path d="M648 240A262 262 0 0 0 500 477V648A148 148 0 0 0 648 500H650V240Z" fill="{P2}"/><rect x="230" y="240" width="122" height="520" fill="{R}"/><rect x="648" y="240" width="122" height="520" fill="{W}"/>'''
mark=lambda bg:f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">{f"<rect width=\'1000\' height=\'1000\' fill=\'{bg}\'/>" if bg else ""}<g transform="translate(500 500) scale(1.12) translate(-500 -500)">{M}</g></svg>'
open('margin-pfp.svg','w').write(mark(D))
f=base64.b64encode(open('/home/claude/w/dist/13/assets/fonts/hanken-grotesk-latin-wght-normal.woff2','rb').read()).decode()
ch=lambda l,t,on=0:f'<div class="c{" on" if on else ""}"><i>{l}</i>{t}</div>'
og=f'''<style>@font-face{{font-family:HG;src:url(data:font/woff2;base64,{f});font-weight:100 900}}*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;background:{C};font-family:HG;color:#fff;overflow:hidden;position:relative}}
.l{{position:absolute;left:68px;top:60px;bottom:60px;width:600px;display:flex;flex-direction:column}}.b{{font-weight:850;font-size:50px;letter-spacing:-.045em}}h1{{font-size:82px;line-height:1;letter-spacing:-.045em;font-weight:800;margin-top:auto}}p{{font-size:31px;font-weight:550;color:#f8d9df;margin-top:24px;line-height:1.3}}
.k{{position:absolute;left:722px;top:62px;width:560px;height:640px;background:#fff;color:#1c0a10;border-radius:22px 0 0 0;padding:36px 120px 0 38px;font-size:23px;line-height:1.42;font-weight:500}}.n{{display:inline-block;background:#1c0a10;color:#fff;font-weight:750;padding:4px 13px;margin-bottom:16px}}.c{{border:2px solid #1c0a10;border-radius:12px;padding:10px 14px;margin-top:12px;display:flex;gap:14px;align-items:center;font-size:23px}}.c i{{font-style:normal;font-weight:750;font-size:16px;width:31px;height:31px;border:2px solid #1c0a10;border-radius:50%;display:grid;place-items:center;flex:none}}.on{{border-color:{C};box-shadow:0 0 0 2px {C}}}.on i{{background:{C};border-color:{C};color:#fff}}</style>
<div class="l"><div class="b">Margin</div><h1>Free SAT practice, harder than the real test.</h1><p>10 full tests and 3,000+ questions, all explained. No account.</p></div>
<div class="k"><span class="n">14</span><div>If 4<em>x</em>² − 25<em>y</em>² = 33 and 2<em>x</em> + 5<em>y</em> = 11, what is the value of 2<em>x</em> − 5<em>y</em>?</div>{ch('A','22')}{ch('B','11')}{ch('C','6')}{ch('D','3',1)}</div>'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1080,'height':1080}); g.set_content('<style>body{margin:0}svg{display:block;width:1080px}</style>'+mark(D)); g.screenshot(path='margin-pfp.png')
    g.set_viewport_size({'width':1200,'height':630}); g.set_content(og); g.wait_for_timeout(400); g.screenshot(path='og.png')
    s=mark(D); g.set_viewport_size({'width':900,'height':420}); g.set_content(f'<style>body{{margin:0;background:#fff;display:flex;gap:36px;align-items:center;padding:30px}}svg{{border-radius:50%;flex:none}}</style>'+''.join(s.replace('<svg',f'<svg width="{w}" height="{w}"',1) for w in(360,150,77,32))); g.screenshot(path='/tmp/pf2.png'); b.close()
