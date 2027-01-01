---
name: design-directions
description: "Shows three real design options side by side before building one. Use when the user wants to see choices for a website, app or component: \"show me a few directions\", \"give me 3 versions\", \"I don't know what style I want\", \"compare these designs\", or when they rejected a design and want something clearly different. Also use to rebuild a page or screen from a screenshot. Makes three different first screens with the same content, puts them on one page with desktop and phone views, and the user picks one. Not for building one design right away, and not for polishing a page that keeps its look. For a showy 3D or scrolling site use award-site-builder after the pick."
license: MIT
---

# Design directions

Choosing is easier than describing. Put real screens next to each other, let the user point, then build only the winner. Do this only when they want options. If they want one design, just build it.

## 1. Agree on what stays the same

Write down in a few lines: who it is for, the one job of the first screen, the main action, the real content, and anything fixed (logo, brand colors, a must-have section). Every direction uses this same content. Take it from the user's site, repo or brief. Mark anything made up as a placeholder.

Use three directions unless the user gave a number. If the brand is fixed, vary layout, image and pace, not the brand.

## 2. Make them really different

Describe each direction in one line for each of four parts: **layout**, **type**, **color**, **main image or object**. Then compare them in pairs. If a pair gives the same answer for two of the four, start one of them over. Recoloring one layout three times doesn't count as a choice.

- Take each idea from the subject's own world: its materials, places, tools, paperwork. An idea that would suit any other company is too general.
- At least one is the safe choice done very well, and at least one is a risk. Don't include a weak one to make another look good.
- Every one must be buildable and must still work on page ten.
- Use a different font pairing and palette in each. `font-pairing-library` and `color-palette-library` have tested sets, if installed.
- Flat mockups look lifeless. Use real photos, renders or texture where the idea needs them, and give every option a name and a one-line description.

## 3. Build first screens only

One self-contained HTML file for each direction: the first screen at 1440 x 900 and at 390 x 844, real text, no other pages, no scroll effects. Screenshot each at both sizes and look. Fix overlaps, clipped text and anything that looks unfinished. Then shrink all three to 480 px wide and compare: if they look alike at that size, they are alike.

## 4. Put them side by side

Write one more page, saved next to the three files, that shows them together:

- One card for each direction, side by side, one column on a phone. Each card has the name, one line on the idea and one line on what it costs or risks.
- Each card shows the real file in a frame, drawn at its full size (1440 x 900 or 390 x 844) and scaled down to fit the card, so the layout is the true one.
- Two buttons at the top switch every card between desktop and phone.
- Each card links to the full-size file and has a "Choose this" button that copies "Go with" and the name, ready to paste into the chat. If copying is blocked, show that text instead.
- Keep the page itself plain grey with system type, so it doesn't compete with the designs.

Put the current design first when there is one.

Where framed files don't load, such as inside some published pages, set `iframe.srcdoc` to each file's HTML instead of `src`. Send the page, plus one picture with all three, because the user may be on a phone.

Say which one you would pick and why, in one or two sentences. Then stop and let them choose, unless they told you to decide. If they like parts of two, make that mix as one new first screen before building the rest.

## 5. Build the winner

Build the rest from the chosen file. For a showy 3D or scrolling site use `award-site-builder`, if installed. Record the choice and what was rejected with the reason, so it isn't offered again.

## Rebuild from a screenshot

Only for the user's own design, something they have the right to use, or as a study. Don't copy another company's page to publish as theirs, and never make a copy of a login or payment page.

1. Read the screenshot at full size. Write down the grid, margins, type sizes, line heights, colors (sample the pixels) and radii.
2. Identify the fonts, or the closest licensed match, and say which ones are guesses.
3. Build at the screenshot's exact width, then screenshot the result and lay it over the original at half opacity. Fix position first, then size, then color.
4. Work out the phone layout yourself and say so, since the screenshot doesn't show it.

## Check

- All three load, at desktop and phone size, with no sideways scrolling.
- Any two differ in at least three of the four parts.
- Text in the picture is readable, and the content is the same in each.
