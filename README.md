# Margin

The site behind [marginsat.com](https://marginsat.com): twenty free, full-length SAT practice tests in a Bluebook-style test screen, plus a paper mode for taking the PDFs with a pen.

This repository holds the built site, served by GitHub Pages. Progress is saved in each visitor's browser; there is no server.

- `index.html`: the practice app (tests, reports, history, redo drills, Tailored practice, concept drills, a checklist of every SAT skill with progress bars, guide). It holds a static copy of the home page so it shows before the test data loads.
- `data/core.<hash>.json`: loaded at startup: test list, sizes and the video links for each test's hardest questions
- `data/t<N>.<hash>.json`: one file per test, loaded when a student opens it
- `assets/`: `app.css` (the app's styles), `katex.css` (math typesetting), `site.css` and `site.js` (landing pages)
- `bank/extra.<hash>.json`: 488 extra Math questions for the bonus rounds on Tests 11 to 20 and for Tailored practice
- `bank/bank.json`: the old question bank. It's off the site for now (its questions became Tests 11 to 20) and kept so it can come back; the app loads it only to show sets students took earlier
- `bank/concepts/`: 26 concept drills (mixtures, work rates, circle equations and more), each with a short lesson and 36 questions on three levels
- `paper/`: paper mode, a PDF viewer with pen markup, module timers and an answer sheet
- `tests/`: the twenty practice tests as PDFs
- `sat-practice-tests/`, `sat-question-bank/`, `sat-math-concepts/` (one page per drill), `sat-guide/`, `about/`, `privacy/`: plain landing pages for search engines, built by `tools/build_pages.py`

- `battle/`: ranked battles. `rules.js` holds the scoring rules and the estimated SAT score, `battle.js` the page, `pool.json` the questions. The server is `tools/battle-server/`, a Netlify function (project `margin-battles`) that saves finished runs without names and hands them out as opponents. If it can't be reached, players get bots.

## Tools

- `tools/build_pages.py` still has the wording from before Tests 11 to 20, so update it before running it again
- `python3 tools/battle_pool.py` rebuilds the battle questions after the bank changes; `sh tools/battle-server/pack.sh <folder>` makes the folder to deploy to `margin-battles`.

- `python3 tools/build_pages.py` rebuilds the landing pages and `sitemap.xml` from the data.
- `python3 tools/prerender.py` refreshes the static copy of the home page inside `index.html` (needs Playwright).
- `python3 tools/configure.py` switches analytics and ads on or off and refreshes asset versions:
  - `--goatcounter marginsat` counts visits at marginsat.goatcounter.com (no cookies)
  - `--adsense-client ca-pub-… --adsense-slot …` turns on the one manual ad unit and writes `ads.txt`
  - `--search-console <token>` adds Google's verification meta tag (DNS verification works too)

## Look and reviews

Since December 2026 every page except the test screen uses a plain style: one 15px text size, system fonts, underlined text links, actions shown as [bracketed] links, dashed rules between sections, and light gray and red boxes for key details. The rules are the "plain", "plain, organized" and "draft A" sections at the end of `assets/app.css`. New visitors see a centered welcome and, once, a five-step popup on how Margin works that ends with Start Test 1 (`Tour` in `index.html`; "Take the 1-minute tour" reopens it). The poll's votes go to GoatCounter as the events `poll-up` and `poll-down`. The Bluebook-style test screen is untouched.

The tests on the home page are tiles in the test screen’s blue (`testRow` and `testPic` in `index.html`; the `#tests` rules at the end of `assets/app.css`, with their source in `tools/theme/13/theme.css`).

Reviews: the form on the home page posts to a small Netlify project, `marginsat-reviews` (Netlify Forms, honeypot spam filter), whose `/thanks/` page sends the student back to `marginsat.com/#reviews-thanks`. New reviews wait in the Netlify dashboard under Forms. To publish one, add it to the `REVIEWS` list in `index.html` and run `python3 tools/prerender.py`. The "Trusted by" line is `TRUST_LINE` next to it.

Ads appear in one labeled slot near the bottom of the home page, reports, history, the bank and concept pages, and the landing pages. Never in the test screen, single bank questions, or paper mode. Add `?adpreview=1` to any URL to see where the slot goes before AdSense is set up (`?adpreview=0` turns the preview off).

### Welcome video
The popup new visitors see once (`Tour.start` in `index.html`, source in `tools/theme/parts/intro.js` and `intro.css`) holds Lamai's 55-second intro. Its files are in `assets/intro/`: `welcome.mp4`, `welcome.jpg` (the still shown before it plays) and `welcome.vtt` (captions). It loads only when someone presses play. "What is Margin?" in the footer reopens the popup.

### Score reports in the margins
Students send score screenshots through the "Share your score" form (Netlify form `score` on marginsat-reviews, with an image upload and a consent box). To add one: download it from Netlify, blur or crop any name, save a 300px-wide `.webp` in `assets/scores/`, add it to `SCORES` in `index.html`, then run the prerender. The columns only show on screens 1280px and wider, and never on the test screen.

## Where tests run, and the pages for each test

- Timed tests, sections, modules and drills run at `test.html`. It loads `index.html` without the ad code, so edit only `index.html`, and never put AdSense on `test.html`. Starting or resuming a test anywhere saves it in the browser and opens `test.html`. Old `/#start-N` links still work.
- `tools/build_test_pages.py` builds `/sat-practice-tests/test-N/`, `/hard-sat-math-questions/` and their sitemap lines. The worked solutions are in `tools/hard_questions.py`. Rerun it after a test's questions, or the menu or footer on `/sat-practice-tests/`, change.
- A "beat my score" link is `/sat-practice-tests/test-N/?beat=1340`. It holds only the test number and the estimated score.
