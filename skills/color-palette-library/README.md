# Color Palette Library: accessible color schemes for Claude

50 palettes, 27 dark and 23 light. Every one passes WCAG AA for text and buttons, and every color has a job.

![Fifty accessible color palettes](../../assets/color-palettes.png)

## What to ask

- "Dark mode palette for a music app"
- "Colors for a bakery website"
- "Is this grey readable on white?"
- "Give me CSS variables for a warm light theme"

## Install

In Claude Code, this installs all eleven skills:

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install mnueman-creative-skills@mnueman-skills
```

Only this one, for Claude Code, Codex, Cursor and others:

```bash
npx skills add mnueman/claude-creative-skills --skill color-palette-library
```

For the Claude app, see the [main page](../../README.md#install).

## Questions

**What does a palette include?**
Thirteen roles: background, surface, raised, border, text, muted, primary, accent, the text colors on top of both, and danger, warning and success.

**Can I use it without Claude?**
Yes. Copy a block from `assets/palettes.css` or read `assets/palettes.json`.

**How do I check my own colors?**
Run `python scripts/contrast.py '#EDE9FE' '#05040A'`. It prints the WCAG contrast ratio.

## Files

Instructions: [SKILL.md](SKILL.md). Included: `assets/palettes.css`, `assets/palettes.json`, `scripts/contrast.py`.

License: MIT. Part of [Claude creative skills](../../README.md).
