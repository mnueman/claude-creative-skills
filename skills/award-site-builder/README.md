# Award Site Builder: 3D website and scroll animation skill for Claude

Working notes for building cinematic websites with photoreal renders, WebGL and smooth scrolling, including the mistakes to avoid.

## What to ask

- "Build a cinematic landing page for this headphone"
- "My position sticky section stopped working"
- "Why is my Blender chrome black?"
- "The scroll animation stutters on my phone"

## Install

In Claude Code, this installs all eleven skills:

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install mnueman-creative-skills@mnueman-skills
```

Only this one, for Claude Code, Codex, Cursor and others:

```bash
npx skills add mnueman/claude-creative-skills --skill award-site-builder
```

For the Claude app, see the [main page](../../README.md#install).

## Questions

**Why does position: sticky stop working?**
Often because `overflow-x: hidden` is set on both `html` and `body`. Use `overflow-x: clip` on `body` only.

**Why is my metal render black?**
Metal shows only what it reflects. Give it an environment map and put a white card at the mirror angle.

**How many frames does a scroll image sequence need?**
At least 60, with a crossfade between neighbors. At 18 it looks broken.

## Files

Instructions: [SKILL.md](SKILL.md). Included: All in `SKILL.md`.

License: MIT. Part of [Claude creative skills](../../README.md).
