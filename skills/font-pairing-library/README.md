# Font Pairing Library: Google Fonts skill for Claude

80 open-license fonts and 20 pairings, matched to what the design is about, with measurements you can compare.

![Twenty Google Fonts pairings shown on real objects](../../assets/font-pairings.png)

## What to ask

- "What fonts should I use for a hiking club poster?"
- "This menu looks generic, change the type"
- "Font pairing for a law firm website"
- "Which Google Fonts have numbers that line up in tables?"

## Install

In Claude Code, this installs all eleven skills:

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install mnueman-creative-skills@mnueman-skills
```

Only this one, for Claude Code, Codex, Cursor and others:

```bash
npx skills add mnueman/claude-creative-skills --skill font-pairing-library
```

For the Claude app, see the [main page](../../README.md#install).

## Questions

**How does it choose?**
It asks what the design would be as a physical thing, such as a receipt, trail sign or concert program, and uses the type that belongs there.

**What is measured?**
Height of small letters against capitals, average width, and whether digits line up, all read from the font files.

**What should I use instead of Inter, Poppins or Montserrat?**
It depends on the subject. For plain product text try Work Sans, Red Hat Text or IBM Plex Sans. For anything with a voice, start from the object list.

## Files

Instructions: [SKILL.md](SKILL.md). Included: All in `SKILL.md`.

License: MIT. Part of [Claude creative skills](../../README.md).
