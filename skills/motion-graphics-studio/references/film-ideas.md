# Film ideas

Read the part you need: explainers, shots, cuts, handmade looks, or the last look.

## Explain something technical

For a blog post, a security finding, a repo, a paper or a feature turned into a short film.

1. **Read the source first,** all of it that matters. Write `facts.md`: each claim the film will make, and where it comes from (file and line, section, or link). A claim with no source doesn't go in the film.
2. **One idea.** Finish this sentence: "After this, someone can explain that ___." Everything that doesn't serve it goes.
3. **The first frame asks or states something,** in eight words or fewer, readable at thumbnail size. A wrong belief, a number that seems off, or the broken result. Not the title, not a logo.
4. **Link scenes with "but" or "so", never "and then".** "The model only reads the page. But the page can talk back. So it does what the page says."
5. **Show the thing.** The real request, the real log line, the real code, cropped to the three lines that matter. Diagrams are for what can't be seen.
6. **One picture stays all the way through** and changes: the same box gets a hole, the same message gets poisoned. New picture every scene means the viewer starts over every scene.
7. **Words on screen: twelve at most.** If there is a voice, the screen shows the noun and the voice says the sentence.
8. **Something changes every two to three seconds,** and a stop of a full second after the point lands.
9. **Words that are said and words that are shown can differ.** Write the spoken version for a voice: "sequel injection" for SQL, "oh auth" for OAuth.
10. **Hide secrets.** Keys, tokens, names, internal addresses and customer data are replaced, not blurred. Security films show how it breaks and how to fix it, never a working attack on a real target.

A minute has about 130 to 150 spoken words. Shape for 45 seconds: 0 to 3 the hook, to 12 how it should work, to 28 how it goes wrong, to 40 the fix, to 45 the one line to remember.

## Shots to choose from

Pick by what the scene must say. One strong shot beats four.

**Opening**

| Shot | Says |
|---|---|
| Light comes up on an object that was there in the dark | Calm, expensive |
| Wall of work drifts, then dives into one tile | There is a lot, and this one matters |
| A line is typed, deleted, typed better | Someone is thinking |
| One word per cut over different pictures, then the whole line | Energy |
| One dot splits into a network | This grows, or this spreads |
| Huge word half hidden behind the object | Confidence |

**Show the thing**

| Shot | Says |
|---|---|
| Extreme close-up glides over a surface, one pull back shows what it is | Curiosity, then an answer |
| Outline draws, then fills with real material | From idea to product |
| Layers lift apart, three labels, close again | How it's built |
| Tilted screen, only the active row in focus | Look here |
| Number rolls fast and settles slowly | Proof. Only a real number |
| Before and after with one dragged line | It works |
| Same object, lens changes while the camera moves back | Something is about to change |

**Show it working**

| Shot | Says |
|---|---|
| Camera pushes to the button, holds for the click, pulls back to the result | Cause and effect |
| Control on one side, result on the other, both change on the same frame | You are in charge |
| Tasks pile up until the screen is full, one sweep clears them | Relief |
| Grey shapes rearrange, then fill with content | It adapts |
| A dot travels the steps of a loop, a card opens at each stop | A process |
| Several named cursors on one page | Together |

**Ending**

| Shot | Says |
|---|---|
| Everything on screen gathers into the mark | It was all this |
| Object turns and stops where its outline is the logo | One thing, one name |
| Name slides out from behind the mark, holds two seconds | Plain, always works |
| First frame again, now with its answer | Loop, good for social |

## Cuts

Before building, write one line for every cut: **what carries over**. A shape, a color, a position, a direction, a speed, or a sound. If nothing does, make it a hard cut on a beat and mean it. A cross-fade because nothing else came to mind is the sign of a film made in pieces.

- The thing that carries sits at the same spot and size on both sides of the cut, within a few pixels.
- Motion keeps its speed through the cut. It doesn't stop, cut, and start again.
- Use two or three kinds of cut in the whole film, not one of each.

## Handmade looks

Starting points, not tested as finished films. Make one still that looks right before moving anything.

- **Clay:** round, slightly lumpy shapes, never a perfect sphere. Matte with a soft shine on the edges, thumbprints in the bump. Small set, short depth of field. Pose 12 times a second, each pose held for two frames at 24. Shift the lumps and prints slightly on every pose, or it looks like plastic. No motion blur.
- **Toy bricks:** everything sits on one grid and comes apart into real pieces. Small gaps, rounded edges, light scratches. Pieces snap into place, they don't slide. No real brand's logo, figure or packaging.
- **Cut paper:** flat colors, a thin light edge, a hard shadow close to the sheet, layers at different depths. Things hinge, slide and drop. Edges a little uneven.
- **Whiteboard or pen:** draw in the order a hand would, faster on straights and slower on turns. Redraw every line with a tiny wobble eight times a second so it lives while it stands still. Keep the hand out unless it's drawn well.
- **Blocks and pixels:** choose the grid once and never mix sizes. Move in whole steps.

For all of them: write five things that never change (light direction, lens, palette, frame rate, texture size) and check every shot against that list. Looks drift between shots.

## The last look

Look as someone who didn't make it. Start from "this isn't ready" and make the film prove otherwise.

1. A sheet of one frame a second. Can you follow it without sound?
2. Eight frames in a row around each cut. Does something carry over?
3. The first frame at 200 px wide. Would you tap it?
4. On a phone screen size. Can you read every word at normal speed?
5. The last frame next to the first. If it loops, is the join invisible?
6. Each claim against `facts.md`.

Write each fault as time, what is wrong, and the fix: "12.4 s, the label is late for the voice, start it 0.4 s earlier." Fix the three worst, render, and look again. "Make it more dynamic" is not a finding.
