# Progress
- [x] build.py pipeline (validate, KaTeX via tex.js, merge into bank + cb-bank meta). Run `python3 build.py --check` then `python3 build.py` on branch bigbank.
- [x] Math: qgen/mg/{core,algebra,advanced,psda,geo}.py; `cd mg && python3 run.py` -> out/math.json = 1,128 items.
- [~] RW new: done wic 148, bnd 82, fss ~150, trn ~73, rs 71 (rs_1 tier3, rs_2), inf_1 37, coeq_gen 75 (generated). Remaining: coet ~70, cid ~60, tsp ~75, ctc ~45, inf_2 ~35. Fallback for count margin: bump math template counts in mg/*.py.
- [ ] RW rewrites of 126 tier1-2 bank items: qgen/rw/rewrite_*.py (REWRITE dict id->item).
- [ ] Review file + site test + counts. Then add "largest free bank of original SAT questions" comparison + skill coverage table (Lamai asked; keep claim verifiable).

## 2026-12-12: review build ready (branch bigbank, commit 5ecb933, NOT pushed)
- new math 1,344 (adds mg/stats2.py; dropped old in_moe/in_moe_size/cl_causation), new R&W 776, 126 old tier-1/2 R&W rewritten (rw/rewrite_*.py + _misc_sharpen.py)
- bank 630 -> 2,750; site total 2,056 -> 4,176; runtest 840/430/410 OK; bank pages render with KaTeX
- coeq_gen now dedupes by passage key (upto()/add())
- review page: generated locally (not in the repo)
- waiting on Lamai's review. After approval: configure.py, build_pages.py, prerender, push; then the verified claims (comparison table + per-skill coverage)
