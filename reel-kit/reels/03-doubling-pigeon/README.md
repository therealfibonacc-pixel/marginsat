# This pigeon doubles every second

One pigeon in an SAT room. He doubles every second. At 8 seconds the room is 3% full, and at 13 it's packed to the ceiling. Then the glass goes.

This Reel is full 3D, so it has its own setup and build scripts instead of using the kit's `render.py`.

```bash
cd reel-kit/reels/03-doubling-pigeon
./setup.sh             # once: ffmpeg, FluidSynth and Blender's Python module
./build.sh preview     # small version in about 4 minutes, for checking changes
./build.sh             # full 1080x1920 version: out_full.mp4
```

It needs Python 3.13, because that's what this version of Blender's module supports. No graphics card is needed. If pip complains about a managed environment, use a virtual environment or run `PIP_FLAGS=--break-system-packages ./setup.sh`.

The research, hooks and lessons are in [NOTES.md](NOTES.md). The kit's own guide is the [main README](../../README.md).

| 0.8 s | 3.5 s | 13.7 s | 15.7 s | 17.5 s | 18.5 s |
|---|---|---|---|---|---|
| ![](stills/0024.jpg) | ![](stills/0105.jpg) | ![](stills/0411.jpg) | ![](stills/0470.jpg) | ![](stills/0525.jpg) | ![](stills/0554.jpg) |

## What each file does

| File | Job |
|---|---|
| `model.py` | The pigeon, built in Blender. `VAR` at the bottom lists his ten expressions (deadpan, look left, look right, blink, coo, panic, three wing flaps, look up). |
| `bird_preview.py` | Renders him alone. Good starting point for a new Reel. |
| `tex.py` | Draws the chalkboard, door sign, laptop screen and floor. Change the jokes here. |
| `scene.py` | The room, lights and original camera, in Blender. |
| `export.py` | Turns the Blender scene into `birds.bin`, `room.bin` and a light bake. |
| `sim.c` | Physics for 8,192 pigeons: the doubling, the pile and the burst. |
| `rend.c` | The renderer. Soft shadows, motion blur and depth of field without a graphics card. |
| `drive.py` | The director: camera moves, acting, cracks, glass, and which frames to render. |
| `voice.py` | Narrator lines (Pocket TTS, copying the excited tone of `voice/reference.wav`). The finished lines are in `voice/`, with word timings in `words.json`. |
| `score.py` | The music, written out note by note, then played by FluidSynth. |
| `sfx.py` | Pops, coos, cracks, shatter, and the final mix. |
| `comp.py` | Hook, counter, captions, colour grade, and export. |
| `birds.bin`, `room.bin`, `room.json`, `baked_light.npz` | Saved output of `export.py`, so you can render without redoing it. |

## Change something

| To change | Edit | Then run |
|---|---|---|
| Hook, captions, counter, colour | `comp.py` | `python3 comp.py v frames out_full.mp4` (about 1 minute) |
| Sound or music | `sfx.py`, `score.py` | `python3 score.py && python3 sfx.py`, then the `comp.py` line above |
| Narrator lines | `voice.py`, `voice/words.json`, plus the caption words in `comp.py` | `bash ../../setup.sh --voices` once, then `python3 voice.py`, `python3 sfx.py`, and `comp.py` |
| How loud he is | `DR` in `sfx.py` | `python3 sfx.py`, then `comp.py` |
| Camera or acting | `drive.py` (`Dk` distance, `Xk` and `Zk` position, `act()` expressions) | delete the affected files in `frames/`, then `./build.sh` |
| The physics | `sim.c` | delete `frames/`, then `./build.sh` |
| The pigeon, room or lighting | `model.py`, `tex.py`, `scene.py` | `python3 tex.py && python3 export.py`, delete `frames/`, then `./build.sh` |

`build.sh` skips frames that already exist, so an interrupted render picks up where it stopped.

Check single moments before a full render. This writes `c_0045.jpg` and `c_0492.jpg`:

```bash
python3 drive.py s 1 1.5,16.4
```

## Timeline

| Seconds | What happens |
|---|---|
| 0.0 | Pigeon bounces back off the lens, which continues the last frame |
| 1.9 | First doubling. One more every second, and the camera snaps back each time |
| 8.9 | 256 pigeons, 3% full. "Four seconds left!" |
| 12.9 | 4,096, half full |
| 13.9 | 8,192, full. The music cuts dead at 14.4 |
| 15.0, 16.0, 16.75 | The glass cracks. They all glance at it, blink together, then panic |
| 17.1 | The glass goes, in slow motion |
| 18.4 | One pigeon hits the lens, and it loops |

The first doubling (1.9) and the break (17.1) are written into `build.sh`, `drive.py`, `score.py`, `sfx.py` and `comp.py`. Change them in all five.
