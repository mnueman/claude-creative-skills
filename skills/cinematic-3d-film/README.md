# Cinematic 3D Film: realistic Blender films made by Claude

Makes short films and ads that look shot with a real camera: real lenses, light that changes with the time of day, scanned materials, and a working screen inside the scene.

## What to ask

- "Make a 15 second ad for my app with a laptop on a desk at night"
- "A cinematic shot of this gadget, close up, blurred background"
- "Film this old radio outdoors at dusk, like a real movie"
- "Show a room going from sunset to night while someone types"

## Install

In Claude Code, this installs all eleven skills:

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install mnueman-creative-skills@mnueman-skills
```

Only this one, for Claude Code, Codex, Cursor and others:

```bash
npx skills add mnueman/claude-creative-skills --skill cinematic-3d-film
```

For the Claude app, see the [main page](../../README.md#install).

## Questions

**What makes it look real?**
Everything is modeled at its true size, seen through a lens with a real focal length and aperture, and lit as if by the sun, the moon or a lamp. Every edge is slightly rounded and no surface is perfectly even.

**Do I have to know which look I want?**
No. Say what the film is about. Claude works out which approach fits, tells you in one line, and uses only the techniques that one needs.

**How does the laptop screen work?**
The screen is a web page, photographed frame by frame and played on the model. Keys, screen, camera and sound share one clock, so a key goes down on the frame its letter appears.

**Do I need a graphics card?**
Not for stills and drafts. A full 4K film is slow without one, so Claude times a frame first and tells you.

**Where do the materials come from?**
Free CC0 scans from Poly Haven, fetched by the included script.

## Files

Instructions: [SKILL.md](SKILL.md). Included: `scripts/film.py` (camera, light, materials and render), `scripts/world.py` (photographed sky, ground, plants, haze, dust and glow), `scripts/lens.py` (grain and soft corners), three scenes in `examples/`, `scripts/assets.py` (free scans and models), `scripts/shots.mjs` (a web page as screen frames).

License: MIT. Part of [Claude creative skills](../../README.md).
