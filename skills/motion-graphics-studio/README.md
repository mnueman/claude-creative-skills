# Motion Graphics Studio: video and animation skill for Claude

Turns a request into a finished MP4, made from code. No After Effects, no video generator and no graphics card needed.

![Motion graphics reel made from code](../../assets/motion-graphics-reel.gif)

## What to ask

- "Make a 15 second launch video for my app, vertical for TikTok"
- "Animate this logo with a sound hit at the end"
- "Explain how a cache works with moving boxes and arrows"
- "Animate the proof of the Pythagorean theorem"
- "Make 40 balls fall into a jar and bounce"

## Install

In Claude Code, this installs all eleven skills:

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install mnueman-creative-skills@mnueman-skills
```

Only this one, for Claude Code, Codex, Cursor and others:

```bash
npx skills add mnueman/claude-creative-skills --skill motion-graphics-studio
```

For the Claude app, see the [main page](../../README.md#install).

## Questions

**Which tools does it use?**
A built-in engine for showreels and type, plus Remotion, Motion Canvas, Manim, Blender and Matter.js. It picks one from what you ask for.

**Does it add sound?**
Yes. It scores the picture from free recordings: a real orchestra, drums and studio sound effects, each placed on the same beat grid as the picture. It can also follow the tempo of a track you supply. The skill lists free sound effect, music, HDRI, texture and 3D model libraries with their licenses.

**How long does a render take?**
For the built-in engine, 1 to 2 seconds of work for each 4K frame on 4 cores with no graphics card, and less at 1080p. A stopped render carries on where it left off.

**How does it check its own work?**
It opens a contact sheet, looks at the frames around every cut, and runs a script that finds blank frames, frozen stretches and unsafe flashing.

**Can it edit a video I recorded?**
That is [video-caption-editor](../video-caption-editor). For 3D that looks filmed, see [cinematic-3d-film](../cinematic-3d-film).

## Files

Instructions: [SKILL.md](SKILL.md). Included: `scripts/engine.js` (sharp type, motion blur, smooth gradients, points, shaders), `scripts/capture.mjs` (any web page to 10-bit video or a still), `scripts/mixer.py` and `scripts/get-sounds.sh` (soundtrack from recorded sounds), `scripts/sound.mjs` (quick drum bed), `scripts/check.mjs`, `scripts/render_motion_canvas.mjs`, `references/film-ideas.md` (explainers, shot ideas, cuts, handmade looks, a last review), `assets/reel.html`, `assets/score.py`, `assets/motion-canvas/`.

License: MIT. Part of [Claude creative skills](../../README.md).
