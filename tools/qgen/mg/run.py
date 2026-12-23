import sys, json, random, importlib, collections, re
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from core import Retry
mods = sys.argv[1:] or ['algebra', 'advanced', 'psda', 'geo', 'stats2']
out, stats = [], collections.Counter()
for mname in mods:
    m = importlib.import_module(mname)
    for fn, n in m.TEMPLATES:
        r = random.Random(f"{mname}.{fn.__name__}")
        got, seen, tries = 0, set(), 0
        while got < n and tries < n * 400:
            tries += 1
            try: it = fn(r)
            except Retry: continue
            except ZeroDivisionError: continue
            k = it['stem'] + str(it.get('choices')) + it.get('figure', '')
            if k in seen: continue
            def fix(t):
                return re.sub(r"\$([^$]+)\$", lambda m: "$" + re.sub(r"(?<![\d.}{^])(-?)1(?=[a-z](?![a-z]))", r"\1", m.group(1)) + "$", t)
            for f in ("stem", "explain"): it[f] = fix(it[f])
            if it.get("choices"): it["choices"] = [fix(c) for c in it["choices"]]
            seen.add(k); out.append(it); got += 1
        stats[fn.__name__] = got
        if got < n: print(f"SHORT {fn.__name__}: {got}/{n}")
json.dump(out, open(os.path.join(HERE, '..', 'out', 'math.json' if len(sys.argv) == 1 else 'math_partial.json'), 'w'), ensure_ascii=False, indent=0)
print(len(out), 'items')
