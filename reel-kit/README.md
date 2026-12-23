# Reel kit

Everything needed to rebuild Margin's animated Reels: characters, scenes, voices, music, sound effects and render scripts. There is no video editor involved. Each Reel is drawn, voiced and mixed by code, so any line, joke or color can be changed and rendered again.

| Reel | Folder | Length | What happens |
|---|---|---|---|
| Never use calculus on the SAT | `reels/01-x-calculus` | 34.5 s | x says he's three. A pencil uses calculus on him anyway. |
| 3 of these 4 are lying | `reels/02-noir-lineup` | 33 s | A pencil detective interrogates four answer choices. |
| This pigeon doubles every second | `reels/03-doubling-pigeon` | 18.5 s, loops | One 3D pigeon becomes 8,192 in an SAT room, until the glass goes. |
| How to solve 1 + 1 on the SAT | `reels/04-one-plus-one` | 20 s | A pigeon professor proves it with calculus while a tiny chick panics. |
| 4 ways to cheat on the SAT | `reels/05-four-ways-to-cheat` | 26 s | Three doomed schemes, and one that is just studying. |

![Frames from the calculus Reel](reels/01-x-calculus/preview.jpg)
![Frames from the noir Reel](reels/02-noir-lineup/preview.jpg)

## Setup (once)

You need Python 3.11 or newer, ffmpeg and a C compiler.

```bash
git clone -b reel-kit --single-branch https://github.com/therealfibonacc-pixel/marginsat
cd marginsat/reel-kit
bash setup.sh             # enough to render both Reels
bash setup.sh --voices    # also downloads the voice engines (about 1 GB), only for new lines
```

If your system refuses to install Python packages, make a virtual environment first: `python3 -m venv .venv && source .venv/bin/activate`.

Tested on Linux with Python 3.13. The setup script also has Mac steps, but those haven't been tested yet.

## Render each Reel

```bash
python3 render.py 01-x-calculus      # -> out/01-x-calculus.mp4
python3 render.py 02-noir-lineup     # -> out/02-noir-lineup.mp4
```

Each takes about two to three minutes on two CPU cores. No graphics card is needed. The output is 1080 x 1920, 30 fps, ready to post. For the cover, use the first frame of the calculus Reel and the frame at 0.6 s of the noir Reel.

The pigeon Reel is 3D and works differently, so it has its own scripts. Run `./setup.sh` once, then `./build.sh`, inside `reels/03-doubling-pigeon`. A full render takes about 25 to 60 minutes on two cores. [Its README](reels/03-doubling-pigeon/README.md) covers the rest, including the pigeon model.

The two classroom Reels, 04 and 05, share a 3D pigeon, chick and classroom in `classroom/`. Inside that folder, run `./setup.sh` once, then `./render.sh ../reels/04-one-plus-one` or `./render.sh ../reels/05-four-ways-to-cheat`. Each takes about 20 to 30 minutes on two cores. [Its README](classroom/README.md) covers the rest.

Handy extras for the first two:

```bash
python3 render.py 02-noir-lineup --stills 0.6,5.2,20.5   # just those moments, as one picture
python3 render.py 02-noir-lineup --sound                 # new sound on the last render, about 10 seconds
python3 tools/check.py 02-noir-lineup                    # is every line clear and loud enough? (needs --voices)
```

Always look at stills before a full render. It saves the most time.

## What's where

```
render.py            draws, mixes and exports a Reel
engine/eng.py        easing, springs, the inflated toy shading, faces, text
engine/props.py      pencil, press, snake, ghost, exam page, scribbles, window light
engine/snd.py        instruments and sound effects, all synthesized
engine/pf.c          the fast part of the shading
voices/engines.py    three text-to-speech engines and the tools that score takes
fonts/               the fonts, with their licenses
reels/<name>/
  timeline.py        when each line and each hit happens
  film.py            scenes, camera, acting, captions
  mix.py             the score, effects and voice levels
  cast.py            who says what, and how it was recorded
  voice/             the finished takes
  hooks.txt          the hooks that were tried
```

## Characters

| Character | Draw it with | File |
|---|---|---|
| x | `draw_x`, posed with `XPose` or `limbs()` | `engine/eng.py`, `reels/01-x-calculus/film.py` |
| 1 (x after the derivative) | `draw_1` | `engine/eng.py` |
| +C | `draw_C` | `engine/eng.py` |
| i, the imaginary friend | `ghost` | `engine/props.py` |
| Integral snake | `snake` | `engine/props.py` |
| Pencil | `pencil` | `engine/props.py` |
| d/dx press | `press` | `engine/props.py` |
| Suspects 4, 8, 9 and 12 | `num` | `reels/02-noir-lineup/characters.py` |
| Pencil detective and fedora | `detective`, `hat` | `reels/02-noir-lineup/characters.py` |

A `Face` controls the acting: `look`, `lid`, `tilt` (angry or worried), `pup` (pupil size), `o` (mouth open), `cv` (smile or frown), `es` (eye size), `sweat`, `bags`.

To see the noir cast in all three lighting moods, run this inside `reels/02-noir-lineup`: `PYTHONPATH=../../engine python3 characters.py`.

## Changing things

**Re-time a line or a hit:** edit `timeline.py`. `S` holds the start of each line in seconds. One beat is 0.5 s.

**Change a line:**
1. Edit the text in `cast.py`, then record it: `python3 cast.py d4`. The noir Reel tries five takes and keeps the best one. All five stay in `takes/` in case you prefer another.
2. Update the caption for that line in `film.py` (look for `CAP`).
3. Make sure the new take still ends before the next line starts in `timeline.py`.
4. Render again. The mouths follow the new audio by themselves.

**Change the music or an effect:** edit `mix.py`, then use `--sound`.

**Change an outfit, color or prop:** edit the character's function, then check it with `--stills`.

## Making a new Reel

1. Copy the closest Reel to `reels/03-your-name` and edit `reel.json`.
2. Write the script and lock the voices first. Everything else is timed to them.
3. Put the big hits on the beat in `timeline.py`.
4. Build the scenes in `film.py`, checking stills as you go.
5. Render, then run `tools/check.py`.

What we learned along the way is in [NOTES.md](NOTES.md). Font and voice engine licenses are in [THIRD_PARTY.md](THIRD_PARTY.md).
