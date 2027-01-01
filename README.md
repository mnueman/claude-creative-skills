# Claude creative skills: motion graphics, video editing, UI animation, 3D films, posters, fonts, colors, 3D websites and 3D printing

Eleven free [Agent Skills](https://agentskills.io) that make Claude finish creative work instead of describing it. Ask for a promo video and you get an MP4 with sound. Ask for a flyer and you get a rendered poster. They work in Claude Code and the Claude app, and the `SKILL.md` format also works in other coding agents that support it, such as Codex and Cursor.

<p align="center"><a href="skills/motion-graphics-studio"><img src="assets/motion-graphics-reel.gif" width="100%" alt="Motion graphics reel made entirely from code by Claude: a dot becomes a background, letters slide in, a liquid chrome drop, a wave of cubes and 70,000 points"></a></p>

<p align="center"><b><a href="skills/motion-graphics-studio">motion-graphics-studio</a></b>: "Make a 15 second promo video for my app"</p>

<table>
<tr>
<td width="33%" valign="top">
<a href="skills/graphic-studio"><img src="assets/examples/record-fair.jpg" width="100%" alt="Poster for a record fair: a black vinyl record half out of its cream sleeve on a red background, with the event details printed on the sleeve. Rendered in Blender by Claude"></a><br>
<b><a href="skills/graphic-studio">graphic-studio</a></b><br>
"Design a poster for a Sunday record fair"
</td>
<td width="33%" valign="top">
<a href="skills/award-site-builder"><img src="assets/examples/switch-site.gif" width="100%" alt="Scrolling website where a red keyboard key comes apart into keycap, stem, housing, spring, contact and base, each with a label"></a><br>
<b><a href="skills/award-site-builder">award-site-builder</a></b><br>
"Build a scrolling page that takes a keyboard switch apart"
</td>
<td width="33%" valign="top">
<a href="skills/cinematic-3d-film"><img src="assets/examples/night-shift.gif" width="100%" alt="A realistic desk with a laptop, rendered in Blender by Claude, going from sunset to night until a brass lamp comes on"></a><br>
<b><a href="skills/cinematic-3d-film">cinematic-3d-film</a></b><br>
"Make a film of a desk going from sunset to night"
</td>
</tr>
<tr>
<td width="33%" valign="top">
<a href="skills/bambu-print-files"><img src="assets/examples/twisted-pot.gif" width="100%" alt="A teal twisted plant pot being printed layer by layer, drawn from the real toolpaths in the sliced file"></a><br>
<b><a href="skills/bambu-print-files">bambu-print-files</a></b><br>
"Make a twisted plant pot my P1S can print without supports"
</td>
<td width="33%" valign="top">
<a href="skills/video-caption-editor"><img src="assets/examples/captions.gif" width="100%" alt="A scene from the 1940 film His Girl Friday, cropped to follow the speaker, with each word of the caption turning yellow as it is said"></a><br>
<b><a href="skills/video-caption-editor">video-caption-editor</a></b><br>
"Crop this to the person talking and caption every word"
</td>
<td width="33%" valign="top">
<a href="skills/design-directions"><img src="assets/examples/directions.png" width="100%" alt="Three different designs for the same ferry website: a departure board, a sea chart and a paper ticket"></a><br>
<b><a href="skills/design-directions">design-directions</a></b><br>
"Show me three directions for a ferry website"
</td>
</tr>
<tr>
<td width="33%" valign="top">
<a href="skills/y2k-visual-styles"><img src="assets/styles/y2k-chrome.gif" width="100%" alt="Looping video of inflated chrome letters reading Dial Up on quilted cobalt vinyl"></a><br>
<b><a href="skills/y2k-visual-styles">y2k-visual-styles</a></b><br>
"Make a Y2K chrome loop that says DIAL UP"
</td>
<td width="33%" valign="top">
<a href="skills/font-pairing-library"><img src="assets/examples/fonts.png" width="100%" alt="Six font pairings set as a trail sign, arcade screen, taco stand, perfume box, fight poster and county fair sign"></a><br>
<b><a href="skills/font-pairing-library">font-pairing-library</a></b><br>
"What fonts fit a taco stand?"
</td>
<td width="33%" valign="top">
<a href="skills/color-palette-library"><img src="assets/examples/colors.png" width="100%" alt="Twenty of the fifty color palettes, each shown as a background with its two main colors"></a><br>
<b><a href="skills/color-palette-library">color-palette-library</a></b><br>
"Pick colors for a music app in dark mode"
</td>
</tr>
<tr>
<td colspan="3" valign="top">
<a href="skills/ui-motion"><img src="assets/examples/ui-motion.gif" width="100%" alt="A yellow bike repair board being used: a form opens from its button, a new row slides in, a tick draws itself, a button fills while held, and a removed row comes back with Undo"></a><br>
<b><a href="skills/ui-motion">ui-motion</a></b> made it move, <b><a href="skills/video-caption-editor">video-caption-editor</a></b> filmed it<br>
"Make this app feel alive, then record a demo of it"
</td>
</tr>
</table>

Claude made or edited every picture here with these skills. The code for the poster, the website, the pot, the ferry pages and the repair board is in [`examples/`](examples). The black and white clip is from *His Girl Friday* (1940), which is in the public domain in the US.

## The skills

| Skill | What it does | Ask for |
|---|---|---|
| [motion-graphics-studio](skills/motion-graphics-studio) | Motion graphics and video from code: showreels, promos, logo animation, explainers, math animation, 3D characters, physics. Uses a built-in engine, Remotion, Motion Canvas, Manim, Blender or Matter.js | "Make a 15 second promo video for my app" |
| [video-caption-editor](skills/video-caption-editor) | Edits footage you recorded: cuts pauses, makes vertical clips, adds captions, puts lists and pictures above a person talking, fixes iPhone HDR color. Fits music and voice to a finished video, and films demos of web apps | "Cut the pauses and add captions" |
| [ui-motion](skills/ui-motion) | Animations, transitions and micro-interactions in websites and apps: builds them, fixes janky ones, finds missing feedback, and tests them in a browser | "Make this menu feel nicer" |
| [cinematic-3d-film](skills/cinematic-3d-film) | Short films and ads that look shot with a real camera, in Blender: outdoors under a photographed sky, one product in a dark room, small characters at work, or a desk with a working screen | "Make an ad with my app on a laptop at night" |
| [graphic-studio](skills/graphic-studio) | Posters, flyers, covers, YouTube thumbnails and 3D chrome lettering with real light and materials from Blender | "Design a Y2K flyer for Friday's party" |
| [y2k-visual-styles](skills/y2k-visual-styles) | Looping videos and posters of your words in a named style: Y2K chrome, acid rave, Frutiger Aero | "Make a Y2K chrome loop that says DIAL UP" |
| [font-pairing-library](skills/font-pairing-library) | 80 open-license Google Fonts and 20 pairings, chosen by subject, with measured size, width and number alignment | "What fonts fit a coffee shop menu?" |
| [color-palette-library](skills/color-palette-library) | 50 color palettes that pass WCAG AA contrast, with named roles, CSS variables, JSON and a contrast checker | "Pick colors for a fintech dashboard in dark mode" |
| [design-directions](skills/design-directions) | Three different designs side by side on one page, so you can pick before anything is built | "Show me three directions for my site" |
| [award-site-builder](skills/award-site-builder) | Showy 3D websites: photoreal Blender renders, WebGL, scroll animation and 60 fps on phones | "Build a cinematic landing page for this watch" |
| [bambu-print-files](skills/bambu-print-files) | Slices and checks 3D print files for Bambu Lab printers with the Bambu Studio command line | "Turn this STL into a file my P1S can print" |

Claude chooses a skill by reading its description, so you usually don't have to name one. If it misses, say "use graphic-studio".

**Which one for what?** There is one skill for each thing you end up with:

| You want | Use |
|---|---|
| A video from footage you have, sound on a finished video, or a demo of a web app | `video-caption-editor` |
| A video from nothing | `motion-graphics-studio`, or `cinematic-3d-film` if it should look filmed, or `y2k-visual-styles` for those looks |
| A picture that holds still | `graphic-studio` |
| A website | `design-directions` to choose a look, `award-site-builder` for a showy one |
| Motion inside a website or app | `ui-motion` |
| Fonts or colors for any of these | `font-pairing-library`, `color-palette-library` |
| A 3D print | `bambu-print-files` |

## Install

**Claude Code**

```
/plugin marketplace add mnueman/claude-creative-skills
/plugin install mnueman-creative-skills@mnueman-skills
```

**Codex, Cursor and other agents, or a single skill**

```bash
npx skills add mnueman/claude-creative-skills
npx skills add mnueman/claude-creative-skills --skill graphic-studio
```

**Claude app and claude.ai:** download this repository, zip one folder from `skills/`, then open [claude.ai/plugins](https://claude.ai/plugins), press **Add**, choose **Upload plugin** and pick the ZIP. Turn on code execution in settings first. Repeat for each skill you want.

**By hand:** copy any folder from `skills/` into `~/.claude/skills/`.

## What the skills download

Nothing runs when you install. While working on your request, Claude may download the tools a skill needs. No skill uploads your files to another service.

| Skill | Fetches, when needed |
|---|---|
| motion-graphics-studio | Remotion, Motion Canvas, Playwright and Matter.js from npm. Manim, Blender (`bpy`), NumPy and SciPy from PyPI. CC0 sounds, about 1 GB, from two GitHub repos: `wyzowl/sfx-kit` and `sgossner/VSCO-2-CE` |
| video-caption-editor | faster-whisper and OpenCV from PyPI, and the Whisper speech model from Hugging Face. Speech is turned into text on your computer. For music librosa from PyPI, and for app demos Playwright from npm |
| ui-motion | Playwright from npm, NumPy and Pillow from PyPI |
| cinematic-3d-film | Blender (`bpy`) from PyPI, Playwright from npm, CC0 models and textures from Poly Haven, and the same sounds |
| y2k-visual-styles | Blender (`bpy`), SciPy and Pillow from PyPI, Playwright from npm, and three fonts from the Google Fonts repo on GitHub |
| graphic-studio | Blender (`bpy`), SciPy and Pillow from PyPI, the fonts a design uses, and CC0 light, textures and models from Poly Haven and ambientCG |
| award-site-builder | Blender (`bpy`) from PyPI, and the web libraries and CC0 assets a site needs |
| bambu-print-files | Bambu Studio and its printer profiles from Bambu Lab's GitHub, if you don't have them. It asks first |
| design-directions, font-pairing-library, color-palette-library | Nothing of their own. Pages you make may load fonts from Google Fonts |

## More of what it makes

| Acid rave loop from `y2k-visual-styles` | Frutiger Aero loop from `y2k-visual-styles` | Chrome poster from `graphic-studio` |
|---|---|---|
| ![Looping video of melting liquid metal letters reading No Sleep over acid green op-art rings](assets/styles/acid-rave.gif) | ![Looping video of glossy gel letters reading Fresh Air on a grass hill with soap bubbles](assets/styles/frutiger-aero.gif) | ![Poster with inflated 3D chrome letters reading After Hours over red satin, rendered in Blender by Claude](assets/chrome-poster.jpg) |

**All 20 font pairings**

![Twenty Google Fonts pairings, each set as a real object: repair manual, till receipt, trail sign, concert program and more](assets/font-pairings.png)

**All 50 color palettes**

![All 50 accessible color palettes from color-palette-library, each shown with its background, text and two button colors](assets/color-palettes.png)

## Questions

**Can Claude make videos?**
Yes. With `motion-graphics-studio`, Claude writes a program that draws every frame, renders it, adds a soundtrack and saves an MP4. It doesn't use a video generator. On 4 processor cores with no graphics card, a 4K frame takes about 1 to 2 seconds of work.

**Can Claude edit my own video?**
Yes, with `video-caption-editor`. It cuts on the spoken words, keeps the face in frame, adds captions and sets the loudness, without an editing app.

**How do I stop Claude's designs from looking AI-made?**
Give it a decision to make before it draws. `graphic-studio` makes Claude choose one idea, one material and one light, render it with real reflections, and then criticize and fix its own picture. `font-pairing-library` stops the habit of using the same few fonts for everything.

**How do I make Y2K or Frutiger Aero graphics with Claude?**
Install `y2k-visual-styles`, then name the style and your words. One or two short lines work best. The Y2K chrome and Frutiger Aero loops are rendered in Blender: 2 to 4 minutes on an NVIDIA RTX 3070, 4 to 7 minutes on an Apple M4, and roughly 15 to 45 minutes at a smaller size with no graphics card. A poster takes seconds on a graphics card and a few minutes without one. The acid rave loop takes about a minute.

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
| Record fair poster | Rendered with Blender 5.3.1 and checked at full size |
| Keyboard switch website | Every scene opened in Chromium at desktop, tablet and phone size. Speed on a real phone not measured |
| Twisted plant pot | Model checked as watertight, then sliced for a P1S in Bambu Studio 2.9.2 with no errors: 460 layers, 87 g, about 2.5 hours, no supports. The picture is drawn from the sliced file. Not printed on a real printer yet |
| Captioned clip | Cropped and captioned with `cut.py` from a supplied transcript. The word times were spread across each line, not taken from speech recognition |
| Desk film | One shot of a 14.5 second test film, rendered at a small size |
| Three styles | Stills and full 4 second loops rendered, then a still of each with different words |
| Reel engine, video capture, beat and flash checker | Rendered to MP4 on Linux with no graphics card, frames checked by eye |
| Video caption editor | `cut.py` run on speech, silent and sideways HDR phone-style clips, frames and loudness checked. The speech to text step, `words.py`, was not run |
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
