# UI Motion: animations, transitions and micro-interactions for websites and apps with Claude

Adds the motion an interface needs, takes out what it doesn't, and tests it in a real browser. One skill covers a single hover effect, a whole page entrance, a janky menu and "make it move like this video".

![A yellow repair board: a form opens from its button, a new row slides in, a tick draws itself, a button fills while held, and a removed row comes back with Undo](../../assets/examples/ui-motion.gif)

The code for this page is in [`examples/repair-board`](../../examples/repair-board).

## What to ask

- "Make this menu feel nicer"
- "My page transitions are choppy, find out why"
- "This app feels dead. What's missing?"
- "Make my drawer move like the one in this screen recording"
- "Review the animations in this project"
- "Let people swipe this sheet away" or "Make delete a hold, not a click"

## Install

In Claude Code, this installs all eleven skills:

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install mnueman-creative-skills@mnueman-skills
```

Only this one, for Claude Code, Codex, Cursor and others:

```bash
npx skills add mnueman/claude-creative-skills --skill ui-motion
```

For the Claude app, see the [main page](../../README.md#install).

## Questions

**How do I stop Claude from adding too much animation?**
The skill asks first how often a person will see the motion and what it explains. Keyboard shortcuts and things people do all day get none.

**How does it check an animation?**
`scripts/probe.mjs` clicks the real page, lists what moves and for how long, flags properties that force the page to lay itself out again, turns the animation around halfway to see if it jumps, and repeats it with reduced motion on.

**Can it copy an animation from a video?**
It measures the length and the easing from a screen recording with `scripts/measure.py`. On test clips a 500 ms move came back as 500 ms, and a 320 ms move with a very soft stop as 283 ms.

**Does it work with React, Motion or Tailwind?**
Yes. The parts kit is plain CSS, so it works anywhere. The skill also covers the usual React and Motion mistakes, such as exits that make people wait.

**Does it do iPhone apps?**
It has rules for SwiftUI and React Native gestures. Those were not tested on a device here.

## Files

Instructions: [SKILL.md](SKILL.md). Included: `assets/kit.css` (ready-made parts), `scripts/probe.mjs` (browser test), `scripts/measure.py` (timing from a recording).

License: MIT. Part of [Claude creative skills](../../README.md).
