"""python3 tools/posts/add.py tools/posts/SLUG.md [YYYY-MM-DD]
Adds or updates one blog post without a full site build: cover image, article page, blog list,
posts.json, sitemap and the home page search. The .md starts with url/title/seo/desc lines, then a blank line.
Copies the header, footer and styles from the newest existing post."""
import sys, os, re, json, html, base64, hashlib, subprocess, datetime
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = 'https://marginsat.com'
rd = lambda p: open(R + '/' + p, encoding='utf-8').read()
def wr(p, t): os.makedirs(os.path.dirname(R + '/' + p), exist_ok=True); open(R + '/' + p, 'w', encoding='utf-8').write(t)
def sub1(pat, new, t, flags=0):
    t, n = re.subn(pat, lambda m: new, t, count=1, flags=flags); assert n == 1, pat; return t
e = html.escape
head, body = open(sys.argv[1], encoding='utf-8').read().split('\n\n', 1)
d = dict(l.split(': ', 1) for l in head.split('\n')); slug = d['url']; url = f'/blog/{slug}/'
P = json.loads(rd('assets/posts.json')); old = next((p for p in P if p.get('url') == url), None)
date = sys.argv[2] if len(sys.argv) > 2 else old['date'] if old else datetime.date.today().isoformat()
post = {'title': d['title'], 'seo': d['seo'], 'desc': d['desc'], 'date': date, 'url': url, 'body': body.strip(), 'images': []}
tpl = next(p for p in P if p.get('url') and p['url'] != url)['url'].strip('/')
if old: P[P.index(old)] = post
else: P.insert(0, post)
pj = json.dumps(P, ensure_ascii=False, indent=1); wr('assets/posts.json', pj)
day = datetime.date.fromisoformat(date).strftime('%B %-d, %Y')

# cover, same design as the other posts
font = base64.b64encode(open(R + '/assets/fonts/hanken-grotesk-latin-wght-normal.woff2', 'rb').read()).decode()
s, subt = (d['title'].split(': ', 1) + [''])[:2]
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); g = b.new_page(viewport={'width': 1200, 'height': 630})
    g.set_content(f'''<style>@font-face{{font-family:HG;src:url(data:font/woff2;base64,{font});font-weight:100 900}}*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;padding:70px 76px;background:#8a1c34;color:#fff;font-family:HG;display:flex;flex-direction:column;justify-content:space-between}}b{{font-size:44px;font-weight:850;letter-spacing:-.035em}}h1{{font-size:{84 if len(s) < 38 else 70}px;font-weight:800;letter-spacing:-.04em;line-height:1.04;max-width:1020px;text-wrap:balance}}p{{font-size:32px;font-weight:500;color:#f8d9df}}</style><b>Margin</b><h1>{e(s)}</h1><p>{e(subt or d.get('sub', 'Free SAT practice'))}</p>''')
    g.evaluate('document.fonts.ready'); g.wait_for_timeout(200); os.makedirs(f'{R}/blog/{slug}', exist_ok=True); g.screenshot(path=f'{R}/blog/{slug}/cover.png'); b.close()
# the full build (tools/theme/build.py) picks covers up from here
open(f'{R}/tools/theme/13/content/{slug}.png', 'wb').write(open(f'{R}/blog/{slug}/cover.png', 'rb').read())

# article page
h = subprocess.run(['node', '-e', rd('tools/theme/13/post.js') + ';console.log(JSON.stringify(post(JSON.parse(require("fs").readFileSync(0,"utf8")))))'], input=json.dumps(post), capture_output=True, text=True); assert not h.returncode, h.stderr
h = json.loads(h.stdout); full = S + url; img = full + 'cover.png'; strip = lambda x: html.unescape(re.sub('<[^>]+>', '', x))
t = rd(tpl + '/index.html').replace(S + '/' + tpl + '/', full)
t = sub1(r'<title>.*?</title>', '<title>' + e(d['seo']) + '</title>', t)
t = sub1(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="' + e(d['seo']) + '">', t)
for k in ('name="description"', 'property="og:description"'): t = sub1('<meta ' + k + ' content="[^"]*">', '<meta ' + k + ' content="' + e(d['desc']) + '">', t)
t = sub1(r'<meta property="article:published_time" content="[^"]*">', f'<meta property="article:published_time" content="{date}">', t)
t = sub1(r'<h1 class="title">.*?</h1>', '<h1 class="title">' + e(d['title']) + '</h1>', t, re.S)
t = sub1(r'<time datetime="[^"]*">[^<]*</time>', f'<time datetime="{date}">{day}</time>', t)
t = sub1(r'<article class="post doc bp">.*?</article>', '<article class="post doc bp">' + h + '</article>', t, re.S)
faq = re.findall(r'<h3>([^<]*\?)</h3><p>(.*?)</p>', h.split('Frequently asked questions</h2>')[-1]) if 'Frequently asked questions</h2>' in h else []
gr = [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Margin', 'item': S + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': S + '/blog/'}, {'@type': 'ListItem', 'position': 3, 'name': d['title']}]},
      {'@type': 'BlogPosting', '@id': full + '#post', 'mainEntityOfPage': full, 'headline': d['title'], 'description': d['desc'], 'image': [img], 'datePublished': date, 'dateModified': date, 'author': {'@type': 'Person', 'name': 'Lamai Hons', 'url': S + '/about/', 'sameAs': ['https://www.instagram.com/lamai.hons/']}, 'publisher': {'@type': 'Organization', 'name': 'Margin', 'url': S + '/', 'logo': {'@type': 'ImageObject', 'url': S + '/apple-touch-icon.png'}}, 'inLanguage': 'en-US', 'wordCount': len(strip(h).split())}]
if faq: gr.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in faq]})
t = sub1(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': gr}, ensure_ascii=False).replace('</', '<\\/') + '</script>', t, re.S)
wr(f'blog/{slug}/index.html', t)

# blog list, with a new address for posts.json so nobody sees an old list
t = rd('blog/index.html'); li = f'<li><a href="{url}">{e(d["title"])}</a><p>{e(d["desc"])}<br>{day}</p></li>'
if f'<li><a href="{url}">' in t: t = sub1(r'<li><a href="' + re.escape(url) + r'">.*?</li>', li, t, re.S)
else: t = t.replace('<ul class="bloglist">', '<ul class="bloglist">' + li, 1)
t = re.sub(r'posts\.json\?v=\w+', 'posts.json?v=' + hashlib.md5(pj.encode()).hexdigest()[:8], t); assert li in t; wr('blog/index.html', t)

# sitemap
t = rd('sitemap.xml'); row = f'<url><loc>{full}</loc><lastmod>{date}</lastmod><priority>0.8</priority></url>\n'
t = re.sub(r'<url><loc>' + re.escape(full) + r'</loc>.*?</url>\n', '', t); t = sub1(r'<url><loc>https://marginsat.com/blog/</loc><lastmod>[^<]*</lastmod></url>\n', f'<url><loc>{S}/blog/</loc><lastmod>{max(p["date"] for p in P)}</lastmod></url>\n' + row, t); wr('sitemap.xml', t)

# home page search
t = rd('index.html'); item = json.dumps([url, d['title'], 'Blog', d['desc']], ensure_ascii=False) + ','
t = re.sub(r'\["' + re.escape(url) + r'", "(?:[^"\\]|\\.)*", "Blog", "(?:[^"\\]|\\.)*"\],', '', t); assert t.count('const PAGES6 = [') == 1
wr('index.html', t.replace('const PAGES6 = [', 'const PAGES6 = [' + item))
print('added', url, date, len(strip(h).split()), 'words,', len(faq), 'FAQ entries')
