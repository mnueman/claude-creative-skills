---
name: y2k-visual-styles
description: "Makes looping videos and posters of the user's words in a named retro style: Y2K chrome, acid rave or Frutiger Aero. Use when the user names one of these styles, or asks for Y2K, McBling, chrome or inflated 3D letters, liquid metal, acid graphics, a 90s rave flyer, glossy aqua or gel letters, bubbles and grass, or a 2000s nostalgia look for a clip, title, cover, flyer or post. Each style ships as a tested script that renders a still or a seamless 4 second loop. For a design with no named style use graphic-studio, and for longer videos use motion-graphics-studio."
license: MIT
---

# Y2K visual styles

Each style is a finished scene that takes the user's words. Render it, look at it, fit it to the job, deliver the file. Don't redraw the look from scratch.

| Style | What it is | Script | Font it was made for |
|---|---|---|---|
| **Y2K chrome** | Inflated chrome letters and sparkles on quilted cobalt vinyl, pink in the reflections | `scripts/y2k_chrome.py` (Blender) | Rubik Mono One |
| **Acid rave** | Melting liquid metal letters and thorns over op-art rings in acid green | `scripts/acid_rave.html` (browser) | Anton |
| **Frutiger Aero** | Glossy gel letters on a grass hill, soap bubbles, blue sky | `scripts/frutiger_aero.py` (Blender) | Titan One |

## 1. Settle it

Take the words, style and size from the request. If no style is named, choose the closest and say why. Words are one or two short lines, best at 2 to 6 letters a line, since each line is stretched to the full width. Longer copy goes in an HTML layer over the art, set small. Never invent dates, prices, names or places.

Sizes: 1080x1350 for a post, 1080x1920 for a story, 1920x1080 for YouTube.

## 2. Set up

Copy the files from `scripts/` into a new project folder and work there. Fonts are free under the SIL Open Font License:

```bash
G=https://raw.githubusercontent.com/google/fonts/main/ofl
curl -fLO $G/rubikmonoone/RubikMonoOne-Regular.ttf        # Y2K chrome
curl -fLO $G/titanone/TitanOne-Regular.ttf                # Frutiger Aero
curl -fL -o display.ttf $G/anton/Anton-Regular.ttf        # Acid rave, must be named display.ttf
```

The two Blender styles need `python3 -m venv v && v/bin/pip install bpy scipy pillow`, with the Python version that bpy asks for. They use a graphics card when there is one, and don't need one.

## 3. Render

**Y2K chrome and Frutiger Aero.** Arguments: font, words with `|` between lines, output, width, height, samples. Add a first and last frame for the loop, which is 96 frames at 24 fps.

```bash
v/bin/python y2k_chrome.py RubikMonoOne-Regular.ttf "DIAL|UP" draft.png 540 675 12          # draft
v/bin/python y2k_chrome.py RubikMonoOne-Regular.ttf "DIAL|UP" poster.png 1080 1350 48       # still
v/bin/python y2k_chrome.py RubikMonoOne-Regular.ttf "DIAL|UP" frames 640 800 8 0 95         # loop
ffmpeg -framerate 24 -i frames/%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart loop.mp4
```

Time one frame first (the second one, since the first includes setup), multiply by 96 and tell the user. Measured seconds a frame:

| Machine | Size, samples | Y2K chrome | Frutiger Aero |
|---|---|---|---|
| NVIDIA RTX 3070 | 1080x1350, 16 | 2.0 | 1.1 |
| Apple M4, 10 graphics cores | 1080x1350, 16 | 4.2 | 2.6 |
| 4 processor cores, no graphics card | 1080x1350, 16 | 66 | 37 |

Use 1080x1350 and 16 samples with a graphics card. Without one, use 640x800 and 8 samples (roughly 10 to 30 seconds a frame) and run the loop in the background. If a run stops, start again from the first missing frame.

**Acid rave.** Change `LINES` and the colors at the top of `acid_rave.html`. Needs Node, Playwright and ffmpeg.

```bash
node capture.mjs acid_rave.html loop.mp4 4 30 1080x1350                                     # loop, about a minute
node capture.mjs acid_rave.html one.mp4 0.5 2 1080x1350 1 && ffmpeg -i one.mp4 -frames:v 1 poster.png
```

## 4. Look, then fit it

Open the draft before the full render, and frames 0, 24, 48 and 72 of a loop. Check that every letter reads, nothing important is cut off and the last frame runs into the first. Then change what the job needs:

- **Colors:** the materials and sky stops near the top of each Blender script, or `ACID`, `INK` and `HOT` in the page. The user's brand wins.
- **Font:** heavy and round for the Blender styles, tall and heavy for acid rave. Thin strokes and serifs don't inflate well.
- **Shape:** wide formats suit one line, tall formats suit two.
- **A logo:** in the Blender scripts, pass any black and white image as an array to `inflate()`.

Small text goes over the art in HTML, in a face that fits the object the art comes from. Keep it at 24 px or more on a 1080 px post.

## 5. Deliver

Send the MP4 or PNG first, then the source folder. Give the size and length. The loops are silent: `motion-graphics-studio` can score one.

Don't copy a known character, brand or living artist's piece, and don't publish or post for the user.
