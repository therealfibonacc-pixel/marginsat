# Notes

## Why this idea

Public view counts read off Instagram on December 23, 2026:

| Format | Example | Views or likes |
|---|---|---|
| Balls multiply, "will it overflow?" | @theballrace, about 55K followers | 11.3M and 8.4M views, and one with 2M likes |
| Machine fills with balls | @nexusboxlab, about 52K followers | 17M views |
| Counter against a limit ("max 9,999") | @visualanimationss, about 8K followers | 200K likes in a day |
| Something cut in half over and over | @cuttafi1, about 2K followers | 8M and 4.5M views |
| "What if your dinner doubled every second?" | @verpaxen | 256K likes |
| 3D pigeons, deadpan | @sonus.works3d | 324K likes, 69K sends |

Small accounts get millions of views with these, so the format is doing the work, not the following. We kept the shape (one rule, a climbing number, will it hold?) and made our own character, setting, joke and ending.

Instagram has said that sends per reach matters most for reaching people who don't follow you. So the last line is something you'd want to tell a friend: one second ago, it was half empty.

## Hooks we considered

1. **This pigeon doubles every second.** (used) One rule, understood with the sound off.
2. This room is three percent full. You have five seconds. (became the mid-point line)
3. He's harmless. For about ten seconds.
4. At eight seconds the room looks completely fine.
5. You have thirteen seconds before this room is full of pigeons.
6. Guess the second this room breaks.
7. What if a pigeon doubled every second of your SAT?
8. How many pigeons fit in one SAT room?
9. One pigeon. Every second, it doubles.
10. Nobody in this room knows what is about to happen.

## House style

- 3D pigeon: round, red glasses, red scarf, half-closed eyes. He is never excited. That's the joke.
- Movement is smooth, and his head and body are one shape with no gap.
- Few words on screen. Hook up in the first frame, Anton for big type, Inter Display Black for captions.
- Keep text between 230 and 1440 pixels from the top, away from Instagram's own buttons.
- Put jokes in the background for people who rewatch ("NO PIGEONS" on the board, "QUIET PLEASE" on the glass).

## What we learned making it

- **Make the rule readable.** In the first version the second pigeon flew off screen, so "doubles" made no sense. 2, 4 and 8 now line up on the desk.
- **Snap the camera on the beat.** A steady drift felt flat.
- **Silence is the loudest part.** The music stops dead when the room is full. Don't use automatic loudness levelling on the export, because it flattens that contrast. `comp.py` uses a fixed gain and a limiter.
- **Act the pause.** Everyone glances at the crack, then blinks at the same moment.
- **Loop through motion.** He hits the lens on the last frame and bounces off it on the first.
- **Preview first.** A one-third-size pass of the whole Reel takes a few minutes and shows every timing problem.
- Blender's own renderer took 25 to 50 seconds a frame at half size on 2 cores. `rend.c` takes roughly 3 to 15 at full size.

## The narrator

Version 1 used a low, bored voice (95 Hz, little pitch movement). It read as flat and quiet, so version 2 is an excited one at about 255 Hz with roughly twice the movement. What worked was exaggerating a reference clip first (higher, wider pitch swings, brighter) and letting Pocket TTS copy its tone. Turning up a flat read only makes it a loud flat read. The voice is mixed on top of the finished music instead of into it, so it can go up without squashing everything else.

## The maths

8,192 is 2 to the 13th. The room is 30 x 40 x 48 pigeon-radii, which is what 8,192 loosely packed spheres fill. 256 of 8,192 is 3.1%, so "three percent full" is exact, and the room really does go from half full to full in the last second.
