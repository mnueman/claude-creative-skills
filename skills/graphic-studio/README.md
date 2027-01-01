# Graphic Studio: poster, flyer and thumbnail design skill for Claude

Makes still graphics with real light, metal, glass and texture instead of flat gradients and rounded boxes.

![Chrome 3D lettering poster rendered in Blender by Claude](../../assets/chrome-poster.jpg)

## What to ask

- "Design a flyer for our robotics club night"
- "YouTube thumbnail, 3D chrome text that says NIGHT MARKET"
- "This poster looks AI-made, fix it"
- "Album cover, Y2K, two colors"

## Install

In Claude Code, this installs all eleven skills:

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install mnueman-creative-skills@mnueman-skills
```

Only this one, for Claude Code, Codex, Cursor and others:

```bash
npx skills add mnueman/claude-creative-skills --skill graphic-studio
```

For the Claude app, see the [main page](../../README.md#install).

## Questions

**How does it make 3D chrome text?**
`scripts/chrome.py` turns any font or black and white shape into smooth inflated metal and renders it in Blender with something bright to reflect.

**Do I need Blender installed?**
No. The skill can install Blender as a Python package. A draft takes seconds to a minute on a normal processor.

**Can it make print files?**
Yes, a PDF with embedded fonts and bleed when a print shop needs it.

## Files

Instructions: [SKILL.md](SKILL.md). Included: `scripts/chrome.py`.

License: MIT. Part of [Claude creative skills](../../README.md).
