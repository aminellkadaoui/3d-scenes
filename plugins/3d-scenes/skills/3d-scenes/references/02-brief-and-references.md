# 02 — Brief & references (Proven)

## One brief, one place
Users send ideas in pieces across many messages (an idea image, a motion reference, a lighting reference, "the floor should reflect like this"). Before building, consolidate **everything** into one brief and put it where they look (a design board such as Figma + a `brief.md` in the project folder). This stopped contradictions later (e.g. lens choice changed once the space reference arrived).

Brief sections: idea in 2 lines · each reference with **what it's for / what NOT to take from it** · measured numbers · decisions (each with the recipe it came from) · open questions · gaps in the knowledge base.

## Label every reference by its job
Typical split that worked:
| Reference | Use for | Don't use for |
|---|---|---|
| Idea frames (often low quality) | Story, animation beats | Lighting/materials |
| Motion reference (turntable reel) | Spin behaviour, render quality bar | Set dressing |
| Space reference (gallery, studio) | Floor reflection, room scale, light distribution | Props |

## Measure, don't eyeball
Convert references to numbers with ffmpeg + numpy (`scripts/ref_stats.py`):
- Luminance p1 / p50 / p99, region means (top third = background, bottom third = floor, centre box = hero), mean RGB.
- Diagnoses we made from numbers: background = 0.000 → "void" (needs a designed dark backdrop); floor brighter than hero (0.40 vs 0.38) → focal point lost; p99 0.42 → under-exposed; gallery p50 0.68 → high-key target.

## "Make me a scene like this picture" — Proven
Build nothing by eye. Order of work, each step before the next:
1. **Camera and depth first.** Points on the picture's lines (wall bases, a corner, a known object) → `scripts/solve_camera.py` → lens, eye height, pitch, distances in metres. A guessed lens is the first reason a copy looks flat: guessed 33 mm, measured 47 mm.
2. **Two cameras, one place:** one with the reference's own frame, only for comparing; one for the delivery format (crop with Lens + Shift, never by moving).
3. **Read every surface before choosing a material:** rough or smooth? does it mirror *things* or only *lights*? is the mirror sharp or blurred? dark or light? how many centimetres is its pattern? does the light on it have a hard or a melting edge? Write the answers down, then set the numbers.
4. **Light from its reflections:** where a line falls on glass or paint tells where the lamp stands.
5. **Compare numbers after each change:** `scripts/compare_regions.py`, 10–13 regions, small Cycles frame (≈5 s). Largest difference first.
6. Stuck on the same result twice? Stop turning the same knob; go back to step 3 for that surface.
7. Textures and depth are approved before anything moves.

## Pulling frames from video references
- Download via the user (private/age-gated Instagram needs their login; don't scrape with their session — ask them to send the file).
- Many 3D reels show Viewport / Render / Timeline stacked: crop **only the render panel** (find it on one full frame, then `crop=w:h:x:y`).
- Contact sheet to choose frames: `ffmpeg -i in.mp4 -vf "fps=2,scale=360:-2,tile=7x4" sheet.jpg`.
- Design boards: Figma does not display WebP uploads — convert to JPG/PNG first.
- ffmpeg not installed? `python3 -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"` gives a bundled binary.

## Screen content (UI on a laptop/monitor)
- Use **one clean frame** (no cursor drag, empty or full timeline as the story needs). Frame 0 of a UI animation is usually clean.
- Match aspect ratio of the screen's UVs (a MacBook screen mapped for 3456×2234 = 1.547). Check `img.size` ratio vs screen; mismatch = stretched UI.
- Keep the screen's existing emission strength from the approved project.
