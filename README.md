# Claude creative skills: Y2K chrome, acid rave and Frutiger Aero, made with code

Give Claude a few words and a style. Get back a looping video or a poster. Every frame is rendered with code: no video generator, no After Effects.

| Y2K chrome | Acid rave | Frutiger Aero |
|---|---|---|
| ![Looping video of inflated chrome letters reading Dial Up on quilted cobalt vinyl, rendered in Blender by a Claude skill](assets/styles/y2k-chrome.gif) | ![Looping video of melting liquid metal letters reading No Sleep over acid green op-art rings, made in code by a Claude skill](assets/styles/acid-rave.gif) | ![Looping video of glossy gel letters reading Fresh Air on a grass hill with soap bubbles, rendered in Blender by a Claude skill](assets/styles/frutiger-aero.gif) |
| `Make a Y2K chrome loop that says DIAL UP` | `Make an acid rave loop that says NO SLEEP` | `Make a Frutiger Aero loop that says FRESH AIR` |
| [Poster](assets/styles/y2k-chrome.jpg) · [Source](skills/visual-styles/scripts/y2k_chrome.py) | [Poster](assets/styles/acid-rave.jpg) · [Source](skills/visual-styles/scripts/acid_rave.html) | [Poster](assets/styles/frutiger-aero.jpg) · [Source](skills/visual-styles/scripts/frutiger_aero.py) |

Copy a prompt and swap in your own words. Want another style? [Ask for it](https://github.com/mnueman/claude-creative-skills/issues).

## Install

**Claude Code**

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install creative-skills@mnueman-skills
```

**Codex, Cursor and other agents, or a single skill**

```bash
npx skills add mnueman/claude-creative-skills
npx skills add mnueman/claude-creative-skills --skill visual-styles
```

**Claude app and claude.ai:** download this repository, zip one folder from `skills/`, then open [claude.ai/plugins](https://claude.ai/plugins), press **Add**, choose **Upload plugin** and pick the ZIP. Turn on code execution in settings first. Repeat for each skill you want.

**By hand:** copy any folder from `skills/` into `~/.claude/skills/`.

## All seven skills

The styles above are one skill. Six more cover the rest of the job, from longer videos to 3D prints.

| Skill | What it does | Ask for |
|---|---|---|
| [visual-styles](skills/visual-styles) | Looping videos and posters of your words in a named style: Y2K chrome, acid rave, Frutiger Aero | "Make a Y2K chrome loop that says DIAL UP" |
| [animation-studio](skills/animation-studio) | Motion graphics and video from code: showreels, promos, logo animation, explainers, math animation, 3D characters, physics. Uses a built-in engine, Remotion, Motion Canvas, Manim, Blender or Matter.js | "Make a 15 second promo video for my app" |
| [graphic-studio](skills/graphic-studio) | Posters, flyers, covers, YouTube thumbnails and 3D chrome lettering with real light and materials from Blender | "Design a Y2K flyer for Friday's party" |
| [font-pairing-library](skills/font-pairing-library) | 80 open-license Google Fonts and 20 pairings, chosen by subject, with measured size, width and number alignment | "What fonts fit a coffee shop menu?" |
| [color-palette-library](skills/color-palette-library) | 50 color palettes that pass WCAG AA contrast, with named roles, CSS variables, JSON and a contrast checker | "Pick colors for a fintech dashboard in dark mode" |
| [award-site-builder](skills/award-site-builder) | Showy 3D websites: photoreal Blender renders, WebGL, scroll animation and 60 fps on phones | "Build a cinematic landing page for this watch" |
| [bambu-print-files](skills/bambu-print-files) | Slices and checks 3D print files for Bambu Lab printers with the Bambu Studio command line | "Turn this STL into a file my P1S can print" |

Claude chooses a skill by reading its description, so you usually don't have to name one. If it misses, say "use graphic-studio".

## More of what they make

![Motion graphics reel made entirely from code by Claude: a dot becomes a background, letters slide in, a liquid chrome drop, a wave of cubes and 70,000 points](assets/motion-graphics-reel.gif)

| Chrome lettering from `graphic-studio` | Font pairings from `font-pairing-library` |
|---|---|
| ![Poster with inflated 3D chrome letters reading After Hours over red satin, rendered in Blender by Claude](assets/chrome-poster.jpg) | ![Twenty Google Fonts pairings, each set as a real object: repair manual, till receipt, trail sign, concert program and more](assets/font-pairings.png) |

![All 50 accessible color palettes from color-palette-library, each shown with its background, text and two button colors](assets/color-palettes.png)

## Questions

**How do I make Y2K or Frutiger Aero graphics with Claude?**
Install `visual-styles`, then name the style and your words. One or two short lines work best. The Y2K chrome and Frutiger Aero loops are rendered in Blender: 2 to 4 minutes on an NVIDIA RTX 3070, 4 to 7 minutes on an Apple M4, and roughly 15 to 45 minutes at a smaller size with no graphics card. A poster takes seconds on a graphics card and a few minutes without one. The acid rave loop takes about a minute.

**Can Claude make videos?**
Yes. With `animation-studio`, Claude writes a program that draws every frame, renders it, adds a soundtrack and saves an MP4. It doesn't use a video generator. On 4 processor cores with no graphics card, a 1080p reel takes about 15 to 20 seconds of work per second of video.

**How do I stop Claude's designs from looking AI-made?**
Give it a decision to make before it draws. `graphic-studio` makes Claude choose one idea, one material and one light, render it with real reflections, and then criticize and fix its own picture. `font-pairing-library` stops the habit of using the same few fonts for everything.

**Do I need Blender or a graphics card?**
No. When a job needs Blender, the skill installs it as a Python package and renders on the processor. A graphics card makes it faster.

**Are the fonts free for commercial use?**
Yes. All 80 are on Google Fonts under the SIL Open Font License or Apache 2.0.

**Do these skills cost anything or send my data anywhere?**
The skills are free, and contain no tracking or accounts. Claude may download open-source tools while it works, such as Playwright or Blender. Check the license of the tool you use: Remotion charges larger companies.

**How do I print a 3MF from Claude on a Bambu Lab printer?**
Use `bambu-print-files`. It makes a sliced `.gcode.3mf`, because the printer and the Bambu Handy app can't print an unsliced project.

## Tested

| Part | How it was checked |
|---|---|
| Three styles | Stills and full 4 second loops rendered, then a still of each with different words |
| Reel engine, video capture, beat and flash checker | Rendered to MP4 on Linux with no graphics card, frames checked by eye |
| Motion Canvas starter and render script | Rendered to MP4 with version 3.17.2 |
| Chrome lettering | Rendered with Blender 5.3.1, portrait and landscape |
| Color palettes | All 50 pass the included contrast script |
| Fonts | Every name, license and measurement read from the Google Fonts files. All 20 pairings rendered |
| Bambu slicing steps | Worked out on Bambu Studio 2.4.0. Newer versions may differ |

Found something wrong? [Open an issue](https://github.com/mnueman/claude-creative-skills/issues) with what you asked for and what you got.

## License

[MIT](LICENSE). Use, change and share them, also at work. Fonts and tools keep their own licenses.

Claude is a trademark of Anthropic. This is an independent project, not made or endorsed by Anthropic.
