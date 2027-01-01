---
name: award-site-builder
description: "Builds showy 3D websites and landing pages: photoreal product renders made in Blender, WebGL and Three.js shaders, scroll-driven animation and smooth 60 fps motion on phones. Use when the user wants an award-winning, cinematic, immersive or interactive website, a 3D product page, a scrollytelling page, a launch site or a portfolio with wow factor, or sends a video of a site and wants that feel. Also use to fix choppy scroll animation, position sticky that stopped working, fake-looking 3D, black or washed-out chrome and glass in Blender, or a WebGL page that is slow on mobile. Not for plain business sites, dashboards or app screens, and not for a video file."
license: MIT
---

# Award-style site builder

The recipe: one idea that belongs to this subject, a hero object that looks photographed, live motion on top, and scrolling that tells the story in order. These are working notes from real builds, including what went wrong.

## 1. Decide what it is

1. Write down in one sentence what the site is: a blog, a portfolio, a product page or a tool. A blog is about the writing, so don't turn it into a sales pitch.
2. Check the facts with the owner: name, title, city, links. Their current site is often out of date.
3. Find the idea in the subject's own objects. A coffee roaster has a drum, a crack and smoke. A bank has a vault. If another company in the same trade could use the page unchanged, look for a better idea.
4. Choose the one scene people will describe to a friend. Spend most of the effort there and let the rest of the page be calm.
5. Save this as a short `DESIGN.md` with the palette, fonts and the verbs the page moves with (pours, snaps, drifts).

**Look at current work first.** Open three recent prize-winning sites close to this subject, on a gallery such as Awwwards, Godly or Codrops. For each, note the one idea, the scene people remember, and what it does on a phone. If you can't reach them, say so and go on. Learn from them, never copy one.

**If there is a reference video:** make a contact sheet of 12 evenly spaced frames, then crop three or four key moments at full size to see the fine detail. For each effect, work out whether it was rendered ahead or runs live, and whether scroll or time drives it. Then decide what it will carry on this site. Rebuild the technique with a new idea. Never copy the brand, the product or the layout.

## 2. Lock the look

- Give colors jobs: background, surface, border, text, muted text, brand, and one loud color for the thing to click. Text needs 4.5:1 contrast, large shapes and buttons 3:1. `color-palette-library` has ready sets, if installed.
- Two typefaces, plus a mono only when the subject really uses one. `font-pairing-library` has pairs by subject, if installed.
- Show color and type choices on a mock of the real page, never as a list of hex codes.
- Make the hero object first. It decides whether people believe the rest. Objects drawn in CSS look cheap next to a render.

## 3. Build the page

- Use real pages or tabs. Keep tall pinned scroll scenes to one or two. Other scenes play in a framed player with pause, scrub and replay, all driven by one progress number from 0 to 1.
- A pinned scene is a tall container with a sticky `100svh` box inside. Its progress is how far the container has scrolled.
- Measure every section once, and again on resize. Reading `getBoundingClientRect` or `offsetTop` inside the animation loop causes stutter.
- Let the visitor do something with the subject: turn it, open it, try to break it. Decoration is forgotten, a toy is not.
- Each scene should hand over to the next: a pour of liquid fills the view, and its color is the background of what follows.

**Scroll scenes**

- One number from 0 to 1 runs the whole scene. Movement tied to scroll is linear, because the hand does the easing.
- A scene says one thing, then rests for its last 15 percent, or people scroll past the ending.
- Never change scroll speed or snap someone who is reading.
- Ideas that work: an object taken apart and labelled, a camera path through one room, a line drawn along a route, a wall of work sliding sideways, one sentence filling in word by word, a day passing.

Where the browser can do it, CSS alone runs it off the main thread. Tested in Chromium. With reduced motion, and in browsers without it, people see the finished state.

```css
.scene { height: 300vh; view-timeline: --s block; }                /* taller = slower */
.stage { position: sticky; top: 0; height: 100svh; overflow: clip; }
@supports (animation-timeline: view()) { @media (prefers-reduced-motion: no-preference) {
  .stage .object { animation: turn linear both; animation-timeline: --s; animation-range: contain 0% contain 100%; }
  .stage .line   { animation: show linear both; animation-timeline: --s; animation-range: contain var(--a) contain var(--b); }
} }
@keyframes turn { from { transform: rotate(-12deg) scale(.8); } to { transform: rotate(0) scale(1); } }
@keyframes show { from { opacity: 0; transform: translateY(24px); } }
```

`<p class="line" style="--a:20%;--b:35%">` appears in that part of the scene.

With GSAP ScrollTrigger: pin the section and animate what is inside it, never the pinned element. Use `ease: "none"` on anything that moves sideways with scroll. Create triggers in page order. Refresh once after fonts and pictures load, not on every frame. In React, clean up with `useGSAP`. On phones drop the pin if the scene can do without it.

**Effects that earned their place**

| Effect | How |
|---|---|
| Glass lens over a headline | Draw the headline to a canvas texture. Sample it with a stronger pull near the rim than the middle, and read red, green and blue at slightly different strengths for the colored edge |
| X-ray scan | Render the object twice from the same camera, once real and once as a hologram. Reveal one over the other with two nested boxes moving in opposite directions, plus a glowing line at the seam |
| Labels on a 3D object | Export the 2D position of each 3D point from Blender, then draw thin lines from there to tidy columns of text |
| Screen content on a rendered device | Export the four corners of the screen and map a live page onto them with CSS `matrix3d` |
| Liquid glass panels | SVG `feDisplacementMap` through `backdrop-filter`. Works in Chromium only, so give other browsers a frosted blur |
| Film grain | One 160 px noise tile on an oversized fixed layer, nudged with transforms. No blend mode. Hold it still on phones |
| Tunnel or field of parts | One Three.js `InstancedMesh` with fog and a studio environment map |

**Finish:** loader, share image at 1200x630 made from the hero render, canonical link, visible focus rings, skip link, `prefers-reduced-motion`, and sound only if the visitor turns it on.

## 4. Keep it at 60 fps

- One `requestAnimationFrame` loop for the page. Each scene returns at once when it is off screen. Ease toward targets: `p += (target - p) * .14`.
- Move things with transforms and opacity. Per-frame changes to filter, clip-path, width or top on large elements are what make pages stutter.
- Write to the page only when a value changed.
- Cap canvas pixel ratio at 1.25 on desktop and 1 on phones. Run heavy shaders at 60 to 80 percent size. Use at most two `backdrop-filter` panels at a time.
- Scroll-driven image sequences need at least 60 frames, with a crossfade between neighbors. At 18 frames it looks broken.
- Log frames, average work and worst frame in a `window.__perf` object, and check every section.

**Phones** get their own layout: shorter headline lines, one-line labels in one column, touch or automatic motion in place of hover, and less than about 5 MB in total.

## 5. Photoreal renders in Blender

Blender also comes as a Python module, `bpy`, which renders without opening the app. Follow Blender's own install instructions, and ask the user before installing it. With no way to run Blender, say so and build the hero object live in Three.js instead of passing off a flat drawing as a render. Cycles works without a graphics card, only slowly: about 8 to 10 minutes for a large hero still on 2 cores. Test at 35 to 45 percent size on the real page color first.

- **Shapes:** bevel every edge with 5 to 8 segments. Make clear shells from thin walls, not solid blocks. Fix the random seed.
- **Insides:** through clear plastic, the inside is what sells it. Lay parts out as an engineer would, in rows, groups and routed lines. Random scatter looks fake however dense it is.
- **Materials:** Principled shader. Clear plastic: transmission 1, roughness 0.03, IOR 1.49. Chrome: metallic 1, roughness 0.035. Gold: metallic 1, roughness 0.1. Then dirty them a little: smudges and hairline scratches in the roughness, dust in the corners. Keep bumps on metal tiny, about 0.006, or it turns to foil.
- **Light:** a studio HDRI (Poly Haven's are CC0) plus key, fill, a tall rim light and one thin strip. Size the light to the object. Start exposure near -1.3.
- **Black mirror?** A polished surface shows what faces it. Put a white card at the mirror angle and hide it from diffuse light with `visible_diffuse = False`.
- **White rectangles on glass?** Turn off `visible_glossy` for that light, or move it lower so it grazes the side.
- **Camera:** 70 mm from three-quarters, 85 mm for close-ups, slight depth of field, AgX color, transparent film, 16 transmission bounces, denoise on.
- **Hologram pass:** mix emission and transparency by viewing angle, raised to a power near 2.4 or it turns to haze. Wireframe on big parts only. Add the bloom afterward in an image tool.
- **Turntable:** still camera, turning object, at least 60 frames. Lock the hero still first or you render everything twice.
- Save WebP at quality 80 to 86.

Liquid, smoke and breaking glass that must look real are simulated offline and shipped as video. Live shader liquid looks computer-made up close. For fluid use the full Blender app, because the fluid solver in the Python module did not work for us. In Blender 5 set `image_settings.media_type = 'VIDEO'` before choosing FFmpeg.

Judge each render next to a photo of a similar object, both at 100 percent, and say which looks more real and why. Fix the biggest difference, then compare again.

## 6. Traps

- `overflow-x: hidden` on both `html` and `body` silently breaks every `position: sticky`. Use `overflow-x: clip` on `body` only.
- Grid children need `min-width: 0`, and long strings need `overflow-wrap: anywhere`, or phones scroll sideways.
- ES modules don't load from `file://`. Test with a local server.
- `document.fonts.check()` says yes for a font that was never declared.
- Rendering in Blender starves a headless browser on the same machine. Raise the test timeout to 180 seconds or run them one after the other.
- Ship libraries as local files. Useful ones: Three.js, OGL for shader-only work, GSAP with ScrollTrigger, Lenis for smooth scrolling. Check each license.
- "Remake it" means a new structure and new scenes, not the old page with new colors.

## 7. Check before delivery

1. Take headless Chrome screenshots of every section at 1440x900 and 390x844, with software WebGL turned on, and put them on one sheet.
2. Step each animated scene from 0 to 1 in 20 steps and look at every frame. Nothing should show before its moment.
3. Click everything and confirm the result. Tab through with the keyboard.
4. Confirm the page is no wider than the phone screen.
5. A machine without a graphics card proves the layout, not the speed. Say so, and test speed on a real phone.
6. Answer honestly: Does it load fast? Can a stranger say what the site is for in five seconds? Is it comfortable to read? Would the pinned scene still impress with the sound off and the motion stopped? Fix the weakest answer first.

Ask before publishing. Bundle only fonts and assets whose license allows it.
