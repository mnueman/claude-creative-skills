# Design Directions: compare three website designs side by side

Builds three different first screens with the same content and puts them on one page, on desktop and phone, so you can point at the one you like.

## What to ask

- "Show me three directions for my bakery website"
- "I don't know what style I want for this app"
- "I don't like this design, show me something different"
- "Rebuild this page from a screenshot"

## Install

In Claude Code, this installs all eleven skills:

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install mnueman-creative-skills@mnueman-skills
```

Only this one, for Claude Code, Codex, Cursor and others:

```bash
npx skills add mnueman/claude-creative-skills --skill design-directions
```

For the Claude app, see the [main page](../../README.md#install).

## Questions

**How are these different from three color themes?**
Each option is planned on four things: layout, type, color and main image. If two options agree on more than one of them, Claude starts one over.

**What happens after I pick?**
Claude builds the rest from the one you chose and writes down what you turned down, so it doesn't come back.

**Can I mix two of them?**
Yes. Claude makes the mix as a new first screen before building anything else.

## Files

Instructions: [SKILL.md](SKILL.md). Included: `assets/compare.html` (the side by side page).

License: MIT. Part of [Claude creative skills](../../README.md).
