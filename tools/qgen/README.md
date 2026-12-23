# qgen: Margin question bank generator

Builds the expanded question bank on the `bigbank` branch. **Not published.** The Reading and Writing questions still need to be made harder before this goes into `main`.

## What's here

- `mg/`: math templates (`algebra.py`, `advanced.py`, `psda.py`, `geo.py`, `stats2.py`) and `run.py`, which generates `out/math.json`. Seeded, so reruns give identical output.
- `rw/`: hand-written Reading and Writing items (`*_1.py`, `*_2.py`, `coeq_gen.py`) and the harder rewrites of the old Easier/Medium items (`rewrite_*.py`, `_misc_sharpen.py`), keyed by their existing ids.
- `build.py`: validates everything, renders math with KaTeX (`tex.js`), balances answer letters, and writes `bank/bank.json` plus the bank index in `index.html`.
- `PLAN.md`, `PROGRESS.md`: notes from the build.

## Running it

From this folder:

```
npm install                 # KaTeX, used by tex.js
cd mg && python3 run.py && cd ..   # regenerate out/math.json
python3 build.py --check    # validate and print counts, writes nothing
python3 build.py            # write bank/bank.json and the index in index.html
```

`build.py` starts from `main`'s `bank/bank.json` (via `git show`), so run it inside the repo.

Current counts: 1,344 new math, 776 new Reading and Writing, 126 rewrites. The bank goes from 630 to 2,750 questions, and the site total from about 2,056 to about 4,176.
