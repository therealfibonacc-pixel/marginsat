"""Build one page per practice test (/sat-practice-tests/test-N/) and the hardest-question pages (/hard-sat-math-questions/).

  NODE_PATH=<folder with katex 0.16>/node_modules python3 tools/build_test_pages.py

Reads the tests from data/, and the head, menu and footer from sat-practice-tests/index.html, so rerun it after either changes.
It also adds the pages to sitemap.xml and points that page's Start buttons at test.html. Safe to run again."""
import datetime, glob, html, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hard_questions import Q

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
SITE = "https://marginsat.com"
rd = lambda p: open(p, encoding="utf-8").read()
core = json.load(open(glob.glob("data/core.*.json")[0]))
T = {t: json.load(open(core["files"][t])) for t in sorted(core["files"], key=int)}
MODS = [("RW1", "Reading and Writing, Module 1", 32), ("RW2", "Reading and Writing, Module 2", 32), ("M1", "Math, Module 1", 35), ("M2", "Math, Module 2", 35)]
esc = lambda s: html.escape(s, quote=True)


def tex(strings):
    """TeX to HTML with the site's renamed KaTeX classes"""
    js = r'''const k=require("katex"),L=JSON.parse(require("fs").readFileSync(0,"utf8"));
      console.log(JSON.stringify(L.map(([s,d])=>k.renderToString(s,{displayMode:d,output:"html",strict:false}).replace(/class="base"/g,'class="katex-base"').replace(/class="strut"/g,'class="katex-strut"').replace(/class="(sizing|fontsize-ensurer)/g,'class="katex-$1'))))'''
    return json.loads(subprocess.run(["node", "-e", js], input=json.dumps(strings), capture_output=True, text=True, check=True).stdout)


PAT = re.compile(r"\$\$(.+?)\$\$|\$(.+?)\$", re.S)
bank = {}


def m(s):
    return PAT.sub(lambda x: '<div class="mth">' + bank[(x[1], True)] + "</div>" if x[1] else bank[(x[2], False)], s)


def load_math():
    text = [y for q in Q for y in [q["short"], q["see"], *q["steps"], q["trap"], q["check"], *q["twist"]]]
    keys = {(x[1], True) if x[1] else (x[2], False) for y in text for x in PAT.finditer(y)}
    keys = sorted(keys)
    bank.update(zip(keys, tex([list(k) for k in keys])))


plain = lambda s: re.sub(r"\s+", " ", re.sub(r"\\tfrac\{?(\d)\}?\{?(\d)\}?", r"\1/\2", s.replace("\\sqrt{x+a}", "√(x + a)").replace("^2", "²").replace("$", "")))

tpl = rd("sat-practice-tests/index.html")
HEAD, BODY = tpl.split('<body class="static">')
NAV = BODY[:BODY.index('<header class="band">')]
FOOT = BODY[BODY.index("</main>"):]
CSS = """<style>
.mth{margin:12px 0;overflow-x:auto;overflow-y:hidden;font-size:1.1em}.doc .stp{display:block;margin:12px 0 0;padding-left:26px}.stp li{margin:0 0 14px;padding-left:6px}.stp li,.stp{max-width:100%}.doc{min-width:0}.doc p .katex,.doc li>.katex{white-space:normal}.doc .mth .katex,.doc .katex-base{white-space:nowrap}.stp li::marker{font-weight:700;color:#8a1c34}
.vsb{margin:0 0 28px;padding:20px 24px;background:#fbe9ec;border-radius:12px;font-size:18px}.vsb b{display:block;font-size:26px;line-height:1.2;color:#8a1c34}
.tgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(88px,1fr));gap:10px}.tgrid a{display:block;text-align:center;padding:12px 6px;border:1px solid #d9cfd1;border-radius:10px;text-decoration:none;color:inherit;font-weight:600}.tgrid a:hover,.tgrid a[aria-current]{border-color:#8a1c34;color:#8a1c34}
.hq{list-style:none;margin:0;padding:0}.hq li{padding:14px 0;border-top:1px solid #e4dbdd}.hq li:first-child{border:0}.hq a{font-weight:650;font-size:18px}.hq span.d{display:block;margin-top:2px}
.ex figure,.ex .fig{margin:12px 0}.ex .fig>svg{max-width:100%;height:auto}.exs>*{min-width:0}
</style>"""


def page(path, title, desc, crumbs, body, ld=()):
    url = SITE + "/" + path + "/"
    h = HEAD
    h = re.sub(r"<title>.*?</title>", lambda _: "<title>" + esc(title) + "</title>", h)
    for a in ('name="description"', 'property="og:description"'):
        h = re.sub("<meta " + a + ' content="[^"]*">', lambda _: "<meta " + a + ' content="' + esc(desc) + '">', h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', lambda _: '<meta property="og:title" content="' + esc(title) + '">', h)
    h = h.replace('<link rel="canonical" href="' + SITE + '/sat-practice-tests/">', '<link rel="canonical" href="' + url + '">').replace('property="og:url" content="' + SITE + '/sat-practice-tests/"', 'property="og:url" content="' + url + '"')
    items = [{"@type": "ListItem", "position": i + 1, "name": n, **({"item": SITE + u} if u else {})} for i, (n, u) in enumerate(crumbs)]
    graph = [{"@type": "BreadcrumbList", "itemListElement": items}, {"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc, "inLanguage": "en", "isPartOf": {"@id": SITE + "/#website"}}, *ld]
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda _: '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/") + "</script>", h, flags=re.S)
    os.makedirs(path, exist_ok=True)
    nav = NAV.replace(' aria-current="page"', "")
    open(path + "/index.html", "w", encoding="utf-8").write(h.replace("</head>", CSS + "\n</head>") + '<body class="static">' + nav + body + "\n" + FOOT)


def band(crumbs, h1, lead, row, side):
    c = '<span aria-hidden="true">/</span>'.join('<a href="' + u + '">' + n + "</a>" for n, u in crumbs if u)
    return ('<header class="band"><div class="halo" aria-hidden="true"></div><div class="hero wrap"><div class="hello"><nav class="eyebrow" aria-label="Breadcrumb">' + c + '</nav><h1 class="title">' + h1 + '</h1><p class="lead">' + lead + "</p>" +
            ('<div class="row">' + row + "</div>" if row else "") + "</div>" + ('<div class="hside">' + "".join("<div><b>" + a + "</b><span>" + b + "</span></div>" for a, b in side) + "</div>" if side else "") + '</div></header>\n<main class="main wrap" id="main">\n')


fig_abs = lambda s: re.sub(r'((?:src|href)=\\?")(bank/|assets/)', r"\1/\2", s)
key = lambda q: q["answer"] if q.get("choices") else " or ".join(q["accept"])


def question(q, lab, src, answer=True):
    fig = '<div class="fig">' + q["figure"] + "</div>" if q.get("figure") else ""
    h = '<div class="ex"><p class="ex-lv">' + lab + "</p>" + (fig + '<div class="ex-psg">' + q["passage"] + "</div>" if q.get("passage") else "") + '<div class="ex-stem">' + q["stem"] + "</div>" + ("" if q.get("passage") else fig)
    if q.get("choices"):
        h += '<ol class="ex-ch">' + "".join("<li><b>" + "ABCD"[i] + "</b><span>" + c + "</span></li>" for i, c in enumerate(q["choices"])) + "</ol>"
    if answer:
        h += '<details><summary>Show the answer</summary><div class="ex-ans"><span class="ok">Answer: ' + key(q) + "</span>" + q["explain"] + "</div></details>"
    return fig_abs(h + '<p class="ex-src">' + src + "</p></div>")


def works(t):
    """The books and poems this test's passages come from"""
    out = []
    for k in ("RW1", "RW2"):
        for q in T[t][k]:
            x = re.search(r"following text is (?:adapted )?from ([^.<]*?(?:<i>.*?</i>|[“\"].*?[”\"]))", q.get("passage") or "")
            if x:
                w = x[1].strip()
                if w not in out: out.append(w)
    return out


def sample(t):
    rw = [q for q in T[t]["RW1"] if not q.get("figure") and q["skill"] in ("Words in Context", "Inferences", "Central Ideas and Details")]
    hard = [str(v[1]) for v in core.get("videos", {}).get(t, []) if v[0] == "M2"]
    ma = [q for q in T[t]["M2"] if q.get("choices") and not q.get("figure") and str(q["n"]) in hard] or [q for q in reversed(T[t]["M2"]) if q.get("choices") and not q.get("figure") and int(q["n"]) >= 14] or [q for q in T[t]["M2"] if q.get("choices") and not q.get("figure")]
    return rw[int(t) % len(rw)], ma[-1]


def test_page(t):
    d = T[t]; alls = [q for k, *_ in MODS for q in d[k]]; math = d["M1"] + d["M2"]
    typed = sum(1 for q in math if not q.get("choices")); figs = sum(1 for q in alls if q.get("figure") or re.search("<(svg|table|img)", q["stem"] + (q.get("passage") or "")))
    crumbs = [("Margin", "/"), ("Free SAT practice tests", "/sat-practice-tests/"), ("Test " + t, None)]
    title = "Free SAT Practice Test " + t + " With Answers (Full-Length, Digital) | Margin"
    desc = "Take Margin’s SAT Practice Test " + t + " free: 98 original questions, real digital SAT timing, an estimated score and every answer explained. Online or as a PDF. No sign-up."
    start = "/test.html#start-" + t
    b = band(crumbs, "SAT Practice Test " + t, "A free full-length digital SAT practice test, with an estimated score and every answer explained. No sign-up.",
             '<a class="btn primary" href="' + start + '" data-start>Start Test ' + t + '</a><a class="btn" href="/tests/margin-sat-test-' + t + '.pdf">Download the PDF</a>', [("98", "questions"), ("2 h 14 min", "on the clock")])
    b += '<section class="vsb" id="beat" hidden></section>\n'
    b += '<section class="sheet"><header class="sh"><h2>What’s in Test ' + t + '</h2></header><div class="tablewrap" tabindex="0" role="region" aria-label="Table"><table class="kv"><thead><tr><th class="l">Part</th><th>Questions</th><th>Time</th></tr></thead><tbody>' + "".join('<tr><th scope="row">' + n + "</th><td>" + str(len(d[k])) + "</td><td>" + str(mi) + " min</td></tr>" for k, n, mi in MODS) + "</tbody></table></div>"
    w = works(t)
    b += '<p style="margin-top:14px">' + str(typed) + " of the 44 Math questions have no choices, so you type your answer, like on the real test. " + str(figs) + " questions come with a graph, table or figure. Module 2 is the harder version in both sections." + (" Reading passages include " + (", ".join(w[:-1]) + " and " + w[-1] if len(w) > 1 else w[0]) + "." if w else "") + "</p></section>\n"
    def skills(ks):
        c = {}
        for k in ks:
            for q in d[k]: c.setdefault(q["domain"], {}).setdefault(q["skill"], 0); c[q["domain"]][q["skill"]] += 1
        return "".join('<tr class="grp"><th scope="row"><b>' + esc(dm) + "</b></th><td><b>" + str(sum(s.values())) + "</b></td></tr>" + "".join('<tr><th scope="row">' + esc(a) + "</th><td>" + str(n) + "</td></tr>" for a, n in sorted(s.items(), key=lambda x: -x[1])) for dm, s in c.items())
    b += '<section class="sheet"><header class="sh"><h2>Skills this test covers</h2></header><div class="tablewrap" tabindex="0" role="region" aria-label="Table"><table class="kv"><thead><tr><th class="l">Skill</th><th>Questions</th></tr></thead><tbody>' + skills(["RW1", "RW2"]) + skills(["M1", "M2"]) + "</tbody></table></div></section>\n"
    r, q = sample(t)
    b += '<section class="sheet"><header class="sh"><h2>Two questions from Test ' + t + '</h2></header><div class="exs">' + question(r, "Reading and Writing · " + esc(r["skill"]), "Test " + t + ", Reading and Writing Module 1, question " + str(r["n"])) + question(q, "Math · " + esc(q["skill"]), "Test " + t + ", Math Module 2, question " + str(q["n"])) + "</div></section>\n"
    hq = [x for x in Q if str(x["test"]) == t]
    if hq:
        b += '<section class="sheet"><header class="sh"><h2>Hard questions from this test, solved</h2><a class="more" href="/hard-sat-math-questions/">All hard questions</a></header><p class="fine">Take the test first, because these give away the answers.</p><ul class="hq">' + "".join(li(x) for x in hq) + "</ul></section>\n"
    b += ('<section class="sheet"><header class="sh"><h2>Good to know</h2></header><div class="doc" style="padding:0"><h3>Is this an official SAT practice test?</h3><p>No. Margin wrote every question. Margin isn’t affiliated with College Board, whose official practice tests are in its Bluebook app. Take those too, and use these when you need more.</p>'
          '<h3>How is it scored?</h3><p>You get an estimated score from 400 to 1600, made from the number you got right in each section. It’s a close guess, not an official score.</p>'
          '<h3>Can I stop and finish later?</h3><p>Yes. Save and exit, and the test waits in this browser with your answers and the time you had left. You can also take one section or one module at a time from the <a href="/#tests">home page</a>.</p>'
          '<h3>Can I take it on paper?</h3><p>Yes. The <a href="/tests/margin-sat-test-' + t + '.pdf">PDF</a> has an answer sheet and the explanations, and <a href="/paper/?test=' + t + '">paper mode</a> times you and scores what you wrote.</p></div></section>\n')
    b += '<section class="sheet"><header class="sh"><h2>All 20 free tests</h2></header><nav class="tgrid" aria-label="Practice tests">' + "".join('<a href="/sat-practice-tests/test-' + x + '/"' + (' aria-current="page"' if x == t else "") + ">Test " + x + "</a>" for x in T) + "</nav></section>\n"
    b += '<section class="sheet"><div class="cta"><div><h2>Ready for Test ' + t + '?</h2><p>Set aside 2 hours and 14 minutes, plus a 10-minute break.</p></div><div class="row"><a class="btn primary" href="' + start + '" data-start>Start Test ' + t + "</a></div></div></section>"
    b += '''
<script>
/* a "beat my score" link: ?beat=1340 shows the friend's score and carries it into the test */
(function(){ var n = +(new URLSearchParams(location.search).get("beat") || 0); if(!(n >= 400 && n <= 1600 && n % 10 === 0)) return;
  var b = document.getElementById("beat"); b.innerHTML = "<b>Your friend got an estimated " + n + ". Can you beat it?</b>Take the same test, and your report will show who’s ahead."; b.hidden = false;
  document.querySelectorAll("[data-start]").forEach(function(a){ a.href += "-vs-" + n; }); })();
</script>'''
    page("sat-practice-tests/test-" + t, title, desc, crumbs, b, [{"@type": "Quiz", "name": "Margin SAT Practice Test " + t, "url": SITE + "/sat-practice-tests/test-" + t + "/", "educationalLevel": "High school", "isAccessibleForFree": True, "about": {"@type": "Thing", "name": "Digital SAT"}, "provider": {"@type": "Organization", "name": "Margin", "url": SITE + "/"}}])


li = lambda x: '<li><a href="/hard-sat-math-questions/' + x["slug"] + '/">' + x["title"] + '</a><span class="d">' + m(x["short"]) + "</span></li>"


def hard_page(i, x):
    t = str(x["test"]); q = next(q for q in T[t]["M2"] if str(q["n"]) == str(x["n"])); a = key(q)
    crumbs = [("Margin", "/"), ("Hard SAT Math questions", "/hard-sat-math-questions/"), (x["title"], None)]
    desc = plain(x["short"]) + " A hard SAT-style Math question solved step by step, with the common trap and a second one to try."
    nx = Q[(i + 1) % len(Q)]
    b = band(crumbs, x["title"], "A hard SAT Math question, solved step by step.", "", [])
    b += '<section class="sheet"><header class="sh"><h2>The question</h2></header><div class="exs" style="grid-template-columns:1fr">' + question(q, "Math · " + esc(q["skill"]), 'From <a href="/sat-practice-tests/test-' + t + '/">Margin Practice Test ' + t + "</a>, Math Module 2, question " + str(x["n"]), False) + "</div></section>\n"
    b += '<article class="sheet doc"><h2>What to notice</h2><p>' + m(x["see"]) + '</p><h2>Solution</h2><ol class="stp">' + "".join("<li>" + m(s) + "</li>" for s in x["steps"]) + "</ol><p><b>Answer: " + (a + ", " + q["choices"]["ABCD".index(a)] if q.get("choices") else m("$" + "-\\tfrac{13}{3}" + "$") if a.startswith("-13/3") else a.split(" or ")[0].replace("-", "−")) + "</b></p><h2>The trap</h2><p>" + m(x["trap"]) + "</p><h2>Check it</h2><p>" + m(x["check"]) + "</p></article>\n"
    b += '<section class="sheet"><header class="sh"><h2>Now you try</h2></header><div class="exs" style="grid-template-columns:1fr"><div class="ex"><div class="ex-stem">' + m(x["twist"][0]) + '</div><details><summary>Show the answer</summary><div class="ex-ans">' + m(x["twist"][1]) + "</div></details></div></div></section>\n"
    b += '<section class="sheet"><div class="cta"><div><h2>Get more like this</h2><p>Practice Test ' + t + " has 97 more questions, free, with every answer explained.</p></div><div class=\"row\"><a class=\"btn primary\" href=\"/sat-practice-tests/test-" + t + '/">Open Test ' + t + '</a><a class="btn" href="/sat-math-concepts/' + x["concept"][0] + '/">Practice ' + x["concept"][1][0].lower() + x["concept"][1][1:] + "</a></div></div></section>\n"
    b += '<section class="sheet"><header class="sh"><h2>Next hard question</h2><a class="more" href="/hard-sat-math-questions/">All ' + str(len(Q)) + '</a></header><ul class="hq">' + li(nx) + "</ul></section>"
    page("hard-sat-math-questions/" + x["slug"], x["title"] + " | Hard SAT Math", desc, crumbs, b)


def main():
    bank[("-\\tfrac{13}{3}", False)] = tex([["-\\tfrac{13}{3}", False]])[0]
    load_math()
    for t in T: test_page(t)
    for i, x in enumerate(Q): hard_page(i, x)
    crumbs = [("Margin", "/"), ("Hard SAT Math questions", None)]
    page("hard-sat-math-questions", "The Hardest SAT Math Questions, Solved Step by Step | Margin", "Twelve of the hardest SAT-style Math questions from Margin’s free practice tests, each solved step by step with the trap to avoid and another one to try.", crumbs,
         band(crumbs, "Hard SAT Math questions, solved", "Twelve of the hardest Math questions from Margin’s free practice tests, each with full steps, the trap, and another one to try.", '<a class="btn primary" href="/sat-practice-tests/">Take a free test</a>', []) +
         '<section class="sheet"><header class="sh"><h2>Pick a question</h2></header><p class="fine">Each one is from a practice test. If you plan to take that test, do it first.</p><ul class="hq">' + "".join(li(x) for x in Q) + "</ul></section>")
    # the main tests page
    s = tpl.replace("/#start-", "/test.html#start-")
    s = re.sub(r'<span class="tn">Practice Test (\d+)</span>', r'<a class="tn" href="/sat-practice-tests/test-\1/">Practice Test \1</a>', s)
    if "/hard-sat-math-questions/" not in s:
        s = s.replace('<section class="sheet"><header class="sh"><h2>Questions</h2></header>', '<section class="sheet"><div class="cta"><div><h2>Stuck on the hardest Math?</h2><p>Twelve hard questions from these tests, solved step by step.</p></div><div class="row"><a class="btn" href="/hard-sat-math-questions/">See the solutions</a></div></div></section>\n<section class="sheet"><header class="sh"><h2>Questions</h2></header>', 1)
    open("sat-practice-tests/index.html", "w", encoding="utf-8").write(s)
    # sitemap
    sm = rd("sitemap.xml"); day = os.environ.get("DAY") or datetime.date.today().isoformat()
    sm = re.sub(r"<url><loc>" + SITE + r"/(?:sat-practice-tests/test-|hard-sat-math-questions/).*?</url>\n", "", sm)
    new = [("sat-practice-tests/test-" + t + "/", "0.9") for t in T] + [("hard-sat-math-questions/", "0.8")] + [("hard-sat-math-questions/" + x["slug"] + "/", "0.8") for x in Q]
    sm = sm.replace("</urlset>", "".join("<url><loc>" + SITE + "/" + p + "</loc><lastmod>" + day + "</lastmod><priority>" + pr + "</priority></url>\n" for p, pr in new) + "</urlset>")
    sm = re.sub(r"(<loc>" + SITE + r"/sat-practice-tests/</loc><lastmod>)[\d-]+", r"\g<1>" + day, sm)
    open("sitemap.xml", "w", encoding="utf-8").write(sm)
    print(len(T), "test pages,", len(Q) + 1, "hard-question pages")


if __name__ == "__main__":
    main()
