# Claude creative skills: motion graphics, video editing, 3D films, posters, fonts, colors, 3D websites and 3D printing

Nine free [Agent Skills](https://agentskills.io) that make Claude finish creative work instead of describing it. Ask for a promo video and you get an MP4 with sound. Ask for a flyer and you get a rendered poster. They work in Claude Code and the Claude app, and the `SKILL.md` format also works in other coding agents that support it, such as Codex and Cursor.

![Motion graphics reel made entirely from code by Claude: a dot becomes a background, letters slide in, a liquid chrome drop, a wave of cubes and 70,000 points](assets/motion-graphics-reel.gif)

## The skills

| Skill | What it does | Ask for |
|---|---|---|
| [animation-studio](skills/animation-studio) | Motion graphics and video from code: showreels, promos, logo animation, explainers, math animation, 3D characters, physics. Uses a built-in engine, Remotion, Motion Canvas, Manim, Blender or Matter.js | "Make a 15 second promo video for my app" |
| [video-editor](skills/video-editor) | Edits footage you recorded: cuts pauses, makes vertical clips, adds captions, fixes iPhone HDR color, levels the sound | "Cut the pauses and add captions" |
| [cinematic-3d-film](skills/cinematic-3d-film) | Short films and ads that look shot with a real camera, in Blender, with a working screen in the scene | "Make an ad with my app on a laptop at night" |
| [graphic-studio](skills/graphic-studio) | Posters, flyers, covers, YouTube thumbnails and 3D chrome lettering with real light and materials from Blender | "Design a Y2K flyer for Friday's party" |
| [font-pairing-library](skills/font-pairing-library) | 80 open-license Google Fonts and 20 pairings, chosen by subject, with measured size, width and number alignment | "What fonts fit a coffee shop menu?" |
| [color-palette-library](skills/color-palette-library) | 50 color palettes that pass WCAG AA contrast, with named roles, CSS variables, JSON and a contrast checker | "Pick colors for a fintech dashboard in dark mode" |
| [design-directions](skills/design-directions) | Three different designs side by side on one page, so you can pick before anything is built | "Show me three directions for my site" |
| [award-site-builder](skills/award-site-builder) | Showy 3D websites: photoreal Blender renders, WebGL, scroll animation and 60 fps on phones | "Build a cinematic landing page for this watch" |
| [bambu-print-files](skills/bambu-print-files) | Slices and checks 3D print files for Bambu Lab printers with the Bambu Studio command line | "Turn this STL into a file my P1S can print" |

Claude chooses a skill by reading its description, so you usually don't have to name one. If it misses, say "use graphic-studio".

**Which one for video?** If you already have footage, `video-editor`. If the video starts from nothing, `animation-studio`. If it should look filmed, `cinematic-3d-film`.

## Install

**Claude Code**

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install creative-skills@mnueman-skills
```

**Codex, Cursor and other agents, or a single skill**

```bash
npx skills add mnueman/claude-creative-skills
npx skills add mnueman/claude-creative-skills --skill graphic-studio
```

**Claude app and claude.ai:** download this repository, zip one folder from `skills/`, then open [claude.ai/plugins](https://claude.ai/plugins), press **Add**, choose **Upload plugin** and pick the ZIP. Turn on code execution in settings first. Repeat for each skill you want.

**By hand:** copy any folder from `skills/` into `~/.claude/skills/`.

## What it makes

| Chrome lettering from `graphic-studio` | Font pairings from `font-pairing-library` |
|---|---|
| ![Poster with inflated 3D chrome letters reading After Hours over red satin, rendered in Blender by Claude](assets/chrome-poster.jpg) | ![Twenty Google Fonts pairings, each set as a real object: repair manual, till receipt, trail sign, concert program and more](assets/font-pairings.png) |

![All 50 accessible color palettes from color-palette-library, each shown with its background, text and two button colors](assets/color-palettes.png)

## Questions

**Can Claude make videos?**
Yes. With `animation-studio`, Claude writes a program that draws every frame, renders it, adds a soundtrack and saves an MP4. It doesn't use a video generator. On 4 processor cores with no graphics card, a 4K frame takes about 1 to 2 seconds of work.

**Can Claude edit my own video?**
Yes, with `video-editor`. It cuts on the spoken words, keeps the face in frame, adds captions and sets the loudness, without an editing app.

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
| Reel engine, video capture, beat and flash checker | Rendered to MP4 on Linux with no graphics card, frames checked by eye |
| Video editor | `cut.py` run on speech, silent and sideways HDR phone-style clips, frames and loudness checked. The speech to text step, `words.py`, was not run |
| Cinematic film scripts | Used for a five-shot 3D desk film, rough version checked. The screen capture script was run again after its last change |
| Design compare page | Opened at desktop and phone width with no errors |
| Motion Canvas starter and render script | Rendered to MP4 with version 3.17.2 |
| Chrome lettering | Rendered with Blender 5.3.1, portrait and landscape |
| Color palettes | All 50 pass the included contrast script |
| Fonts | Every name, license and measurement read from the Google Fonts files. All 20 pairings rendered |
| Bambu slicing steps | Worked out on Bambu Studio 2.4.0. Newer versions may differ |

Found something wrong? [Open an issue](https://github.com/mnueman/claude-creative-skills/issues) with what you asked for and what you got.

## License

[MIT](LICENSE). Use, change and share them, also at work. Fonts and tools keep their own licenses.

Claude is a trademark of Anthropic. This is an independent project, not made or endorsed by Anthropic.
