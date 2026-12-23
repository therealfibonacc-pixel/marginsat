"""Merge generated math + hand-written RW into Margin's bank (on branch bigbank).
Usage: python3 build.py [--check]   (--check validates and reports without writing)
"""
import json, re, sys, subprocess, glob, importlib.util, collections, os, hashlib

Q = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(Q))  # repo root (tools/qgen -> ..)
CHECK = "--check" in sys.argv

RW = {  # code: (domain, skill, default stem, needs blank)
 "WIC": ("Craft and Structure", "Words in Context", "Which choice completes the text with the most logical and precise word or phrase?", True),
 "TSP": ("Craft and Structure", "Text Structure and Purpose", None, False),
 "CTC": ("Craft and Structure", "Cross-Text Connections", None, False),
 "CID": ("Information and Ideas", "Central Ideas and Details", None, False),
 "COET": ("Information and Ideas", "Command of Evidence (Textual)", None, False),
 "COEQ": ("Information and Ideas", "Command of Evidence (Quantitative)", None, False),
 "INF": ("Information and Ideas", "Inferences", "Which choice most logically completes the text?", True),
 "BND": ("Standard English Conventions", "Boundaries", "Which choice completes the text so that it conforms to the conventions of Standard English?", True),
 "FSS": ("Standard English Conventions", "Form, Structure, and Sense", "Which choice completes the text so that it conforms to the conventions of Standard English?", True),
 "TRN": ("Expression of Ideas", "Transitions", "Which choice completes the text with the most logical transition?", True),
 "RS": ("Expression of Ideas", "Rhetorical Synthesis", None, False),
}
MATH_SKILLS = {
 "Algebra": ["Linear equations in one variable", "Linear functions", "Linear equations in two variables", "Systems of two linear equations in two variables", "Linear inequalities in one or two variables"],
 "Advanced Math": ["Equivalent expressions", "Nonlinear equations in one variable and systems of equations in two variables", "Nonlinear functions"],
 "Problem-Solving and Data Analysis": ["Ratios, rates, proportional relationships, and units", "Percentages", "One-variable data: distributions and measures of center and spread", "Two-variable data: models and scatterplots", "Probability and conditional probability", "Inference from sample statistics and margin of error", "Evaluating statistical claims: observational studies and experiments"],
 "Geometry and Trigonometry": ["Area and volume", "Lines, angles, and triangles", "Right triangles and trigonometry", "Circles"],
}
SKILL2DOM = {s: d for d, ss in MATH_SKILLS.items() for s in ss}
BLANK = '<span class="blank" aria-label="blank"></span>'

def load_module(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def base_bank():
    out = subprocess.run(["git", "-C", ROOT, "show", "main:bank/bank.json"], capture_output=True, text=True, check=True).stdout
    return json.loads(out)

errors, warns = [], []
def err(i, msg): errors.append(f"{i}: {msg}")

def rw_item(x, where):
    code = x["s"]
    if code not in RW: err(where, f"bad skill {code}"); return None
    dom, skill, dstem, needs_blank = RW[code]
    stem = (x.get("q") or dstem).replace("___", BLANK)
    if not stem: err(where, "no stem"); return None
    p = x["p"].strip()
    if needs_blank and "___" not in p and not x.get("noblank"): err(where, "missing blank ___")
    p = p.replace("___", BLANK)
    c = x["c"]
    if len(c) != 4 or len(set(c)) != 4: err(where, "need 4 distinct choices")
    if x["a"] not in "ABCD" or len(x["a"]) != 1: err(where, "answer must be A-D")
    if x.get("t") not in (1, 2, 3, 4): err(where, "tier 1-4")
    if not x.get("e"): err(where, "no explanation")
    it = {"sec": "rw", "domain": dom, "skill": skill, "sub": x["sub"], "tier": x["t"], "traps": x.get("tr", ["concept"]),
          "answer": x["a"], "stem": stem, "passage": p, "choices": c, "explain": x["e"]}
    if x.get("fig"): it["figure"] = x["fig"]
    return it

def math_item(x, where):
    skill = x["skill"]
    if skill not in SKILL2DOM: err(where, f"bad math skill {skill}"); return None
    it = {"sec": "math", "domain": SKILL2DOM[skill], "skill": skill, "sub": x["sub"], "tier": x["tier"], "traps": x.get("traps", ["concept"]),
          "answer": x["answer"], "stem": x["stem"], "explain": x["explain"]}
    if x.get("choices"):
        c = x["choices"]
        if len(c) != 4 or len(set(c)) != 4: err(where, f"need 4 distinct choices {c}")
        if x["answer"] not in "ABCD": err(where, "answer must be A-D")
        it["choices"] = c
    else:
        it["accept"] = x["accept"]
        if not x["accept"]: err(where, "grid-in needs accept")
    if x.get("figure"): it["figure"] = x["figure"]
    return it

# ---------- gather ----------
bank = base_bank()
new_math, new_rw, rewrites = [], [], {}
mpath = f"{Q}/out/math.json"
if os.path.exists(mpath):
    for k, x in enumerate(json.load(open(mpath))):
        it = math_item(x, f"math#{k}")
        if it: new_math.append(it)
for f in sorted(glob.glob(f"{Q}/rw/*.py")):
    m = load_module(f)
    for k, x in enumerate(getattr(m, "ITEMS", [])):
        it = rw_item(x, f"{os.path.basename(f)}#{k}")
        if it:
            if getattr(m, "SHUFFLE", False): it["_shuffle"] = True
            new_rw.append(it)
    for rid, x in getattr(m, "REWRITE", {}).items():
        if rid not in bank: err(rid, "rewrite id not in bank"); continue
        it = rw_item(x, f"{os.path.basename(f)}:{rid}")
        if it:
            if getattr(m, "SHUFFLE", False): it["_shuffle"] = True
            rewrites[rid] = it

# duplicates (same opening of a passage / stem)
seen = {}
def key(it): return re.sub(r"\W+", "", (it.get("passage") or "") + it["stem"]).lower()[:140]
for v in bank.values():
    if v["id"] not in rewrites: seen[key(v)] = v["id"]
for it in new_rw + list(rewrites.values()):
    k = key(it)
    if k in seen: err(it["sub"], f"duplicate of {seen[k]}")
    seen[k] = it["sub"]

# ---------- balance answer positions for SHUFFLE modules ----------
pool = new_math + new_rw + list(rewrites.values())
used = collections.Counter(i["answer"] for i in pool if i.get("choices") and not i.get("_shuffle"))
for it in pool:
    if not it.pop("_shuffle", False): continue
    c = it["choices"]; k = "ABCD".index(it["answer"]); right = c[k]; others = c[:k] + c[k+1:]
    tgt = min("ABCD", key=lambda L: (used[L], L)); j = "ABCD".index(tgt)
    it["choices"] = others[:j] + [right] + others[j:]; it["answer"] = tgt; used[tgt] += 1

# ---------- render math ($...$) ----------
FIELDS = ["stem", "passage", "explain", "figure"]
texs = []
def collect(s):
    for m in re.finditer(r"\$([^$]+)\$", s or ""): texs.append(m.group(1))
for it in new_math + new_rw + list(rewrites.values()):
    for f in FIELDS: collect(it.get(f, ""))
    for c in it.get("choices", []): collect(c)
uniq = sorted(set(texs))
rendered = {}
if uniq:
    r = subprocess.run(["node", f"{Q}/tex.js"], input=json.dumps(uniq), capture_output=True, text=True)
    if r.returncode: print(r.stderr[:2000]); sys.exit(1)
    rendered = dict(zip(uniq, json.loads(r.stdout)))
def rend(s): return re.sub(r"\$([^$]+)\$", lambda m: rendered[m.group(1)], s) if s else s
for it in new_math + new_rw + list(rewrites.values()):
    for f in FIELDS:
        if it.get(f): it[f] = rend(it[f])
    if it.get("choices"): it["choices"] = [rend(c) for c in it["choices"]]

# ---------- report ----------
cnt = collections.Counter((i["sec"], i["skill"]) for i in new_math + new_rw)
tiers = collections.Counter((i["sec"], i["tier"]) for i in new_math + new_rw)
letters = collections.Counter(i["answer"] for i in new_math + new_rw if i.get("choices"))
base_n = len(bank)
total_bank = base_n + len(new_math) + len(new_rw)
print(f"new math {len(new_math)}  new rw {len(new_rw)}  rewrites {len(rewrites)}  -> bank {total_bank}  site total ~{total_bank + 490 + 936}")
print("tiers", sorted(tiers.items())); print("answer letters", dict(letters))
for (sec, s), n in sorted(cnt.items()): print(f"  {sec:4} {n:4}  {s}")
if warns: print("WARN", *warns[:20], sep="\n  ")
if errors: print(f"{len(errors)} ERRORS", *errors[:40], sep="\n  "); sys.exit(1)
if CHECK: sys.exit(0)

# ---------- write ----------
for rid, it in rewrites.items():
    it["id"] = rid; bank[rid] = it
def next_ids(prefix, start):
    n = start
    while True:
        i = f"{prefix}{n}"
        if i not in bank: yield i
        n += 1
mid, rid_ = next_ids("m", 5001), next_ids("r", 5001)
for it in new_math: it["id"] = next(mid); bank[it["id"]] = it
for it in new_rw: it["id"] = next(rid_); bank[it["id"]] = it
order = ["id", "sec", "domain", "skill", "sub", "tier", "traps", "answer", "accept", "stem", "passage", "figure", "choices", "explain"]
bank = {k: {f: v[f] for f in order if f in v} for k, v in bank.items()}
json.dump(bank, open(f"{ROOT}/bank/bank.json", "w"), ensure_ascii=False, separators=(",", ":"))

html = open(f"{ROOT}/index.html", encoding="utf-8").read()
m = re.search(r'(<script[^>]*id="cb-bank"[^>]*>)(.*?)(</script>)', html, re.S)
meta = json.loads(m.group(2))
meta["index"] = [{"id": v["id"], "sec": v["sec"], "d": v["domain"], "s": v["skill"], "sub": v["sub"], "t": v["tier"], "tr": v["traps"], "spr": 0 if v.get("choices") else 1} for v in bank.values()]
meta["n"] = len(meta["index"])
html = html[:m.start(2)] + json.dumps(meta, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + html[m.end(2):]
open(f"{ROOT}/index.html", "w", encoding="utf-8").write(html)
print("wrote bank.json and cb-bank meta:", meta["n"])
