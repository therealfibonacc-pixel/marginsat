# The classroom Reels

A calm pigeon professor and a doomed little chick, in a 3D classroom. These two Reels share everything in this folder.

| Reel | Folder | Length |
|---|---|---|
| How to solve 1 + 1 on the SAT | `../reels/04-one-plus-one` | 20 s |
| 4 ways to cheat on the SAT | `../reels/05-four-ways-to-cheat` | 26 s |

Run every command below from this folder, `reel-kit/classroom`.

## Set up once

You need Linux, Python 3.10 or newer, `gcc` and `ffmpeg`. No graphics card: the renderer is plain C and runs on the processor.

```bash
./setup.sh
```

## Render

```bash
./render.sh ../reels/04-one-plus-one
./render.sh ../reels/05-four-ways-to-cheat
```

Each writes `out.mp4` in its own Reel folder, 1080 x 1920 at 30 fps. That takes roughly 20 to 30 minutes on two cores. With more cores, use `WORKERS=8 ./render.sh ...`.

**Quick test:** `FRAMES=60 ./render.sh ../reels/04-one-plus-one` renders only the first two seconds.

**Look before you render.** This draws single frames in a few seconds each. Times are in seconds, or cue names from `timeline.py`:

```bash
cd ../reels/05-four-ways-to-cheat
python3 film.py s 0,kev+0.3,st1+0.2,kvd+0.6     # writes sheet.jpg plus s_0.jpg, s_1.jpg ...
```

**Only the sound changed?** In the Reel's folder, run `python3 mix.py`, then `../../classroom/engine/master.sh mix.wav parts/silent.mp4 out.mp4`.

## What is where

```
engine/render.c            fur and mesh renderer
engine/chars.py            pigeon, chick, recolors, hat, mustache, calculator, laptop
engine/chalk.py            handwritten chalk letters and math, drawn stroke by stroke
engine/math_.py            the equations and chalk colors
engine/cams.py             three cameras: A wide, B pigeon close-up, C chick close-up
engine/master.sh           final loudness
scene/plate_*.png          the finished classroom backgrounds
scene/build_classroom.py   rebuilds those backgrounds in Blender
make_voice.py              records a new line as the pigeon or the chick
STYLE.md                   pacing, acting and sound rules
../reels/04 and 05         timeline.py (script, cuts, captions), film.py (acting, camera),
                           mix.py (music, effects), voice/ (every line), preview.mp4
```

## Common changes

- **Change a line:** run `./setup.sh voices` once (about 550 MB of models), then
  `python3 make_voice.py pigeon "Keep your voice down." ../reels/05-four-ways-to-cheat/voice/l_kvd.wav --speed 0.85`.
  Update the caption in `timeline.py`. Timing, captions and beak movement follow the new recording by themselves.
- **Watch two words:** type `SAT`, not `S.A.T.` The dots make the voice stop on every letter. The voice also leaves a gap inside "calculator" (before the second c), so that take was trimmed by hand.
- **Use a real voice:** save it over the matching `l_*.wav` as 48 kHz mono.
- **Change the acting:** edit the `P` (pigeon) or `Kk` (chick) tracks in `film.py`. Each entry is `(time, [target], speed, damping)`.
- **Rebuild the classroom:** `./setup.sh scene`, then `python3 scene/build_classroom.py A 1 56`, `B 0.5 40` and `C 0.5 40`.
- **New Reel with these characters:** copy the closest Reel folder, then edit `timeline.py`, `film.py` and `mix.py` in that order.

The pigeon's voice is Kokoro, 60% `am_michael` and 40% `bm_fable`. The chick is Supertonic speaker 1, pitched up. The voices are computer-generated, so turn on Instagram's AI label when posting.
