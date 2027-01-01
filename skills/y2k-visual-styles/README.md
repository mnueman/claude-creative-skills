# Y2K Visual Styles: Y2K chrome, acid rave and Frutiger Aero skill for Claude

Turns your words into a looping video or poster in a named style. Each style is a tested scene, so you get the look below instead of a guess at it.

| Y2K chrome | Acid rave | Frutiger Aero |
|---|---|---|
| ![Chrome 3D letters reading Dial Up on quilted blue vinyl](../../assets/styles/y2k-chrome.jpg) | ![Liquid metal letters reading No Sleep over acid green rings](../../assets/styles/acid-rave.jpg) | ![Glossy gel letters reading Fresh Air on a grass hill with bubbles](../../assets/styles/frutiger-aero.jpg) |

## What to ask

- "Make a Y2K chrome loop that says DIAL UP"
- "Acid rave poster for my set, it should say NO SLEEP"
- "Frutiger Aero story, 1080x1920, that says FRESH AIR"

## Install

In Claude Code, this installs all eleven skills:

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install mnueman-creative-skills@mnueman-skills
```

Only this one, for Claude Code, Codex, Cursor and others:

```bash
npx skills add mnueman/claude-creative-skills --skill y2k-visual-styles
```

For the Claude app, see the [main page](../../README.md#install).

## Questions

**What is Frutiger Aero?**
The glossy look of software and ads from about 2004 to 2013: gel buttons, bubbles, water, green grass and blue sky.

**Do I need Blender or a graphics card?**
No. Y2K chrome and Frutiger Aero use Blender, which installs as a Python package and renders on the processor. Acid rave runs in a browser.

**Can I use my own words, colors and logo?**
Yes. One or two short lines work best. Colors sit near the top of each script, and any black and white logo can be inflated the same way as the letters.

**Do the videos have sound?**
Not from this skill. `motion-graphics-studio` can score them.

## Files

Instructions: [SKILL.md](SKILL.md). Scenes: `scripts/y2k_chrome.py`, `scripts/frutiger_aero.py` and `scripts/acid_rave.html`. Shared parts: `scripts/kit.py`. Video export: `scripts/capture.mjs`.

License: MIT. Part of [Claude creative skills](../../README.md).
