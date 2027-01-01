# Bambu Print Files: Bambu Studio command line skill for Claude

Builds a 3MF, slices it with Bambu Studio without a screen, and checks the result before anyone prints it.

## What to ask

- "Make this STL printable on my Bambu Lab P1S"
- "Slice this 3MF on Linux without the app"
- "Bambu Studio crashes when I load my generated 3MF"
- "Why can't Bambu Handy print this file?"

## Install

In Claude Code, this installs all eleven skills:

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install mnueman-creative-skills@mnueman-skills
```

Only this one, for Claude Code, Codex, Cursor and others:

```bash
npx skills add mnueman/claude-creative-skills --skill bambu-print-files
```

For the Claude app, see the [main page](../../README.md#install).

## Questions

**Why can't Bambu Handy print my 3MF?**
Handy is not a slicer. The printer needs a sliced `.gcode.3mf`, not a project file.

**Why does the Bambu Studio command line crash with a segfault?**
One cause we found: in `project_settings.config`, the lists `different_settings_to_system` and `inherits_group` must be as long as the number of filaments plus 2.

**Which printers does it cover?**
It was written for the P1S with a 0.4 mm nozzle. Other Bambu Lab printers need their own profile names, bed size and printer id.

## Files

Instructions: [SKILL.md](SKILL.md). Included: All in `SKILL.md`.

License: MIT. Part of [Claude creative skills](../../README.md).
