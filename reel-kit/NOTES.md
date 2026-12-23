# Notes

What worked, what didn't, and why things are built the way they are.

## Story

- **One joke, three tries, one turn.** Each beat raises the same joke, then the last one flips it. In the noir Reel, three suspects lie and the fourth is too shy to say he's right.
- **Set up the ending in the first five seconds.** x says "I'm three" at the start, so "I SAID THAT" pays off 26 seconds later.
- **The math has to be right.** The derivative of x is 1. The integral of 1 is x + C. x stands at 3 on the real axis. He goes around i counterclockwise, which is why the integral of dz/(z - i) comes out as 2πi. People will check.
- **Wrong answers should be real mistakes.** With 3x + 2 = 14, the choices for 2x + 1 are x (4), 2x (8), 2x + 1 (9) and 3x (12).
- **End where you started.** Both Reels finish on "question two" or "next question" and cut back into the first frame.
- **Write about ten hooks and rank them.** The best ones were under ten words and said something surprising straight away.

## Pacing

- 120 BPM at 30 fps makes one beat exactly 15 frames. Cuts, slams, pops and landings go on beats.
- Silence sells the punchline. The music cuts out just before the press lands, before the scream and before the balloon pops.
- Give every big move a small move the other way first. x squashes before he jumps, and inhales before he screams.
- Change the frame on every line. Holding one shot for more than about three seconds feels slow.

## Look

- Characters look like inflated vinyl toys. Each shape is filled with a smooth height map, then lit from a painted sphere. That gives a 3D look without 3D models.
- Every light setup is a "mood": `day`, `night`, `noir`, `line`, `neon` and `dark`.
- Big eyes do most of the acting. Change where they look before the head or body moves.
- Motion blur is drawn by averaging several in-between frames. `BLUR` in `film.py` says when, and how many. Use more for fast camera moves or you'll see ghost copies.
- Keep text and faces between y = 230 and y = 1440, and out of the right edge near the bottom. Instagram's buttons and caption cover the rest.
- The first frame is the cover, so eyes have to be open and the title readable.

## Voices

- The first version of the noir Reel sounded quiet and a bit robotic. What helped:
  - better engines, with several takes of each line
  - much lighter processing, with little or no pitch shifting
  - music and effects turned well down under the voices
- Raising a voice more than about three semitones starts to sound processed. The calculus Reel uses 5.5 for x on purpose, because he's a tiny cartoon letter.
- Low, flat voices sound bored. `voices/engines.py` measures how much a take moves in pitch, and that's part of its score.
- Very short lines ("Plus?", "No.") are the hardest to make clear. Always caption them.
- New takes won't be identical to old ones, even with the same text. The finished takes in `voice/` are the ones to keep.

## Sound

- Everything is synthesized: bass, vibes, sax, clicks, squeaks, rain. There are no samples or licensed songs.
- Each voice line pulls the music and effects down automatically, and carves out the range where speech lives.
- The calculus Reel is mastered to about -14 LUFS, the noir Reel to about -12. Keep peaks under about -1 dB so Instagram's compression doesn't crackle.

## Things that broke

- Raising a negative number to a fractional power in Python returns a complex number. It crashed the scene set in the complex plane.
- Read a cairo surface with `bytes(...)`. Otherwise the memory is freed and characters lose their shading.
- Don't use Python's `hash()` for anything visual. It changes between processes, so the two halves of a render won't match.
