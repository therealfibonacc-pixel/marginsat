"""Build the question pool for ranked battles from the question bank.

  python3 tools/battle_pool.py

Writes battle/pool.json (what the page shows) and tools/battle-server/netlify/functions/battle/key.json
(what the server grades with). Run it again after the bank changes, then redeploy the server.
"""
import json, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bank = json.load(open(os.path.join(ROOT, "bank/bank.json"), encoding="utf-8"))
TYPED = 110      # typed-answer math questions to include, spread evenly over the bank

pool, typed = {}, []
for q in bank.values():
    if q.get("choices"):
        pool[q["id"]] = q
    elif q["sec"] == "math" and re.fullmatch(r"-?\d+(/\d+)?|-?\d*\.\d+", q["accept"][0]) and not q.get("figure"):
        typed.append(q)
# keep every Hard and Extreme level represented: walk the list sorted by level at an even step
typed.sort(key=lambda q: (q["tier"], q["id"]))
for i in range(TYPED):
    q = typed[i * len(typed) // TYPED]
    pool[q["id"]] = q

out, key = {}, {}
for i in sorted(pool):
    q = pool[i]
    item = {k: q[k] for k in ("sec", "tier", "skill", "stem", "passage", "choices", "figure", "answer", "accept", "explain") if q.get(k)}
    for k in ("figure", "stem", "passage"):
        if k in item:
            item[k] = item[k].replace('src="bank/', 'src="/bank/')
    out[i] = item
    key[i] = [q["sec"], [q["answer"]] if q.get("choices") else q["accept"], 1 if q.get("choices") else 0]

json.dump(out, open(os.path.join(ROOT, "battle/pool.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump(key, open(os.path.join(ROOT, "tools/battle-server/netlify/functions/battle/key.json"), "w"), separators=(",", ":"))
shutil.copy(os.path.join(ROOT, "battle/rules.js"), os.path.join(ROOT, "tools/battle-server/netlify/functions/battle/rules.js"))
from collections import Counter
print(len(out), Counter((q["sec"], q["tier"], bool(q.get("choices"))) for q in pool.values()))
