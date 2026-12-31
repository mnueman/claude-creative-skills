---
name: font-pairing-library
description: "80 free open-license Google Fonts and 20 tested font pairings, matched to what the design is about. Use before choosing any font or font pairing: flyer, poster, invite, social graphic, thumbnail, logo, sign, menu, label, shirt, certificate, video title, slides, website, landing page, app or dashboard, even if the user never mentions fonts. Also use when type looks generic, boring, hard to read or AI-made, or when everything ended up in Inter, Poppins or Montserrat. Includes measured letter height, width and number alignment for each font, plus minimum sizes for print, social and screens. Latin alphabets only."
license: MIT
---

# Font pairing library

Pick type the way a printer would: ask what this thing would be if it were made of paper, metal or neon, then use the letters that belong on it.

All 80 fonts are on Google Fonts under the SIL Open Font License or Apache 2.0, so they are free for commercial work and can be bundled with a project. Keep the license file next to a font you bundle. Files and licenses: github.com/google/fonts.

## How to choose

1. **The user's fonts win.** If there is a brand font, use it and stop here.
2. **Name the object.** A circuit part comes with a datasheet. A jacket has a sewn label. A play has a program. A shop has a receipt. Say the object out loud, then go to its group below.
3. **Choose the small text on its own.** This is the step that gets skipped: the headline gets the care and the details fall into a bold default sans. Details are what people act on, so pick their font second, on purpose, and tell the user which one and why.
4. **Change the kind, not the name.** At small sizes one sans looks like another, so swapping them changes nothing. Go to a slab, a book serif, a condensed face or a mono, or change the layout.
5. **Check the pair.** The two should differ at a glance. If someone has to look twice, use one family for both.
6. **Show, don't list.** When the user chooses, render their real words in each option and label it. Names mean nothing to most people.

Fonts that say nobody chose them: Inter, Roboto, Open Sans, Montserrat and Poppins used with no reason. They are good fonts. They are also what appears when no decision was made.

## Pairings

| Object | Big words | Details | Use it for |
|---|---|---|---|
| Repair manual | Zilla Slab 700 | Zilla Slab 400 + Overpass Mono 500 for part numbers | electronics, kits, workshops |
| Till receipt | Sometype Mono 700 | Sometype Mono 400 | prices, schedules, line-ups |
| Trail sign | National Park 800 | National Park 400 | parks, camps, outdoor gear |
| Concert program | Spectral 600 | Spectral 400 and its italic | recitals, church, theater |
| County fair | Rye | Besley 500 | markets, barbecue, folk music |
| Almanac | Abril Fatface | Alegreya 400 | food, gardening, magazines |
| Game day | Graduate | Zilla Slab 500 | schools, leagues, reunions |
| Fight night | Anton | Barlow Condensed 500 | sport, gyms, sales |
| Arcade cabinet | Press Start 2P | VT323 | games, hackathons |
| Cockpit | Orbitron 700 | B612 400 | aerospace, dashboards for show |
| Cinema lobby | Limelight | Marcellus | film nights, cocktail bars |
| Warehouse party | Anybody 900, width 150 | Sometype Mono 500 | club nights, record labels |
| Field guide | Vollkorn 800 | Source Sans 3 400 | nature, museums, courses |
| Clinic form | Atkinson Hyperlegible Next 700 | the same at 400 | health, public services |
| Letterhead | Cinzel 500 | EB Garamond 400 | law, finance, certificates |
| Perfume box | Bodoni Moda 500 | Tenor Sans | beauty, fashion |
| Wedding suite | Great Vibes | Cormorant Garamond 500 | invitations |
| Taco stand | Shrikhand | Work Sans 500 | street food, festivals |
| Computer manual | IBM Plex Serif 600 | IBM Plex Mono 400 | tech events, docs |
| Operations desk | IBM Plex Sans 600 | IBM Plex Sans 400 + IBM Plex Mono for ids | dashboards, internal tools |

## Set it well

**Flyers, posters and social graphics**

- Put who, when, where and how to sign up in ruled rows, columns or a ticket stub, not one centered stack. Say each fact once.
- Details at 400 to 500 with one heavier line. When everything is bold, nothing leads.
- The lead line is at least twice the size of the details. On a poster, much more.
- On wood, fabric or a photo go one weight heavier and check the busiest spot.
- Test: cover the picture and look only at the text block. If it could sit on any other flyer, start again at step 2.

| Format | Smallest text | Watch for |
|---|---|---|
| Letter or A4 flyer | 11 pt, date and place 14 pt | Can someone find when and where in two seconds? |
| Wall poster | 24 pt | Read it from across a room |
| 1080 px social post | 28 px | Look at it at phone width |
| Thumbnail or video title | 5 words at most | Condensed and heavy; a solid backing beats a thin outline |
| Slides | 18 pt | The same title size on every slide |
| Sign or banner | 1 inch of letter height per 10 feet of distance | Wide, open shapes |
| Shirt, patch, sticker | nothing thinner than a pen line | Hairlines disappear in ink and thread |
| Lettering on a 3D print | strokes and gaps of 1 mm | Heavy sans or slab |
| Logo | judge at 16 px and in one color | Try the real name in six fonts from different groups |

**Websites and apps**

- Reading text 16 to 20 px, about 60 characters a line, line height near 1.5. Big headlines sit tighter, near 1, with the letters pulled slightly together.
- In a product, use fixed sizes, such as 12, 14, 16, 20, 24 and 32. Form fields at 16 px or more, or iPhones zoom in.
- Tables, prices, timers and counters need numbers that line up. "Switch on" in the tables below means `font-variant-numeric: tabular-nums`.
- Load only the weights in use, preload the headline font, and set `font-display: swap`.
- To prove a font really loaded: `[...document.fonts].some(f => f.family.replace(/"/g, '') === NAME && f.status === 'loaded')`. `document.fonts.check()` says yes even when the font was never declared.

**Print:** embed the fonts in the PDF and confirm with `pdffonts`.

## The fonts

How to read the numbers, which were measured from the font files:

- **Small letters:** height of the letter x next to a capital H. Above 0.72 stays readable when small. Below 0.65 needs a bigger size.
- **Width:** average lowercase width, as a share of the font size. Below 0.42 is condensed. Above 0.6 needs room.
- **Numbers line up:** yes by default, switch on with a setting, or no.
- **Weights:** "+ width" or "+ size" means the variable font also adjusts that.

### Receipts, forms and typewriters
Anything that reports facts: prices, times, serial numbers, orders.

| Font | Looks like | Weights | Small letters | Width | Numbers line up |
|---|---|---|---|---|---|
| Sometype Mono | plain, a little narrow; the best stand-in for till-receipt type | 400 to 700, italic | 0.72 | 0.58 | yes |
| Courier Prime | screenplay and carbon copy; sturdier than old Courier | 400 to 700, italic | 0.78 | 0.60 | yes |
| Cutive Mono | thin old typewriter; fades below 14 px | one | 0.66 | 0.61 | yes |
| IBM Plex Mono | engineering paperwork; real italics | 100 to 700, italic | 0.74 | 0.60 | yes |
| Space Mono | round and odd, very recognizable, so use a little | 400 to 700, italic | 0.71 | 0.61 | yes |
| Overpass Mono | wide and plain, like the print on a circuit board | 300 to 700 | 0.73 | 0.62 | yes |
| Red Hat Mono | soft corners; friendly data | 300 to 700, italic | 0.70 | 0.60 | yes |
| Special Elite | dirty ink and uneven keys; headings and notes only | one | 0.70 | 0.58 | no |

### Signs and wayfinding
Read from far away or in a hurry: directions, labels, safety, civic work.

| Font | Looks like | Weights | Small letters | Width | Numbers line up |
|---|---|---|---|---|---|
| Overpass | American highway sign | 100 to 900, italic | 0.73 | 0.50 | switch on |
| National Park | letters cut into a wooden trail sign | 200 to 800 | 0.75 | 0.49 | switch on |
| Barlow Condensed | number plates and bus blinds; nine weights | 100 to 900, italic | 0.72 | 0.38 | switch on |
| B612 | drawn for aircraft cockpit screens; clear when tiny | 400 to 700, italic | 0.73 | 0.54 | yes |
| Public Sans | government form, neutral on purpose | 100 to 900, italic | 0.72 | 0.51 | switch on |
| Atkinson Hyperlegible Next | made for low vision; every letter hard to confuse | 200 to 800, italic | 0.74 | 0.49 | switch on |
| Staatliches | capitals only, square and loud; museum banner | one | caps only | 0.44 | no |
| Saira Extra Condensed | departures board; fits long names | 100 to 900 | 0.74 | 0.34 | no |

### Books, programs and long reading
Paragraphs, menus, certificates, anything read slowly.

| Font | Looks like | Weights | Small letters | Width | Numbers line up |
|---|---|---|---|---|---|
| EB Garamond | classic book page; small letters, so set it larger | 400 to 800, italic | 0.62 | 0.44 | yes |
| Libre Baskerville | wide and formal; made for screens at 16 px | 400 to 700, italic | 0.69 | 0.59 | no |
| Spectral | light and elegant; good italics | 200 to 800, italic | 0.68 | 0.50 | yes |
| Newsreader | newspaper column; adjusts itself for small or huge sizes | 200 to 800 + size, italic | 0.64 | 0.46 | yes |
| Source Serif 4 | calm and technical; long documents | 200 to 900 + size, italic | 0.71 | 0.51 | yes |
| Alegreya | lively, a bit handwritten; fiction and food | 400 to 900, italic | 0.71 | 0.47 | switch on |
| Vollkorn | dark and hearty; holds up on rough paper | 400 to 900, italic | 0.68 | 0.51 | switch on |
| IBM Plex Serif | computer manual; sharp, engineered | 100 to 700, italic | 0.74 | 0.54 | yes |

### Wood type and old adverts
One to five words, printed large.

| Font | Looks like | Weights | Small letters | Width | Numbers line up |
|---|---|---|---|---|---|
| Besley | Victorian advert; the only one here that also works as text | 400 to 900, italic | 0.69 | 0.57 | switch on |
| Alfa Slab One | heavy slab; stamps and stickers | one | 0.71 | 0.61 | no |
| Ultra | the fattest slab; two words at most | one | 0.75 | 0.73 | no |
| Rye | saloon sign | one | 0.75 | 0.60 | no |
| Sancreek | circus poster, spurs on every stem | one | 0.84 | 0.54 | no |
| Abril Fatface | magazine cover; hairlines vanish when small | one | 0.68 | 0.54 | no |
| League Gothic | tall and tight; can be squeezed further | one + width | 0.74 | 0.29 | no |
| Oswald | news headline; seen everywhere, so pick it on purpose | 200 to 700 | 0.71 | 0.40 | no |

### Teams, schools and workshops
Jerseys, crates, tools, game days.

| Font | Looks like | Weights | Small letters | Width | Numbers line up |
|---|---|---|---|---|---|
| Graduate | college jersey; capitals and small capitals | one | 0.87 | 0.67 | yes |
| Zilla Slab | kit manual; friendly at every size | 300 to 700, italic | 0.68 | 0.49 | switch on |
| Rokkitt | geometric slab, thin to heavy | 100 to 900, italic | 0.68 | 0.48 | no |
| Black Ops One | stencil on a crate | one | 0.80 | 0.61 | switch on |
| Antonio | scoreboard; numbers line up by default | 100 to 700 | 0.85 | 0.41 | yes |
| Fjalla One | sturdy headline that survives small sizes | one | 0.81 | 0.43 | switch on |
| Bowlby One | swollen and cheerful; stickers, kids, snacks | one | 0.79 | 0.70 | no |
| Anton | fight poster; set it as large as the space allows | one | 0.85 | 0.46 | no |

### Machines, games and screens
Interfaces from the past or the future.

| Font | Looks like | Weights | Small letters | Width | Numbers line up |
|---|---|---|---|---|---|
| Press Start 2P | arcade cabinet; very wide, use 8, 16 or 24 px | one | 0.75 | 1.00 | yes |
| VT323 | green terminal; looks small, use 20 px or more | one | 0.71 | 0.40 | yes |
| Share Tech Mono | instrument readout | one | 0.71 | 0.54 | yes |
| Audiowide | car stereo, racing game | one | 0.75 | 0.63 | no |
| Kode Mono | modern code face with adjustable width and corners | 400 to 700 + roundness, width | 0.76 | 0.60 | yes |
| Pixelify Sans | pixel letters with bold weights | 400 to 700 | 0.71 | 0.58 | no |
| Major Mono Display | half capitals, half machine parts; one word | one | caps only | 0.74 | yes |
| Orbitron | spaceship panel; short labels only | 400 to 900 | 0.81 | 0.63 | no |

### Nightlife and culture
Venues, records, festivals, food with attitude.

| Font | Looks like | Weights | Small letters | Width | Numbers line up |
|---|---|---|---|---|---|
| Monoton | neon tubes in parallel lines; only above 60 px | one | 0.87 | 0.76 | no |
| Limelight | 1920s cinema | one | 0.76 | 0.61 | no |
| Shrikhand | hand-painted, leaning, sweet; food and festivals | one | 0.79 | 0.62 | no |
| Rubik Mono One | solid blocks, very wide | one | caps only | 0.85 | yes |
| Bungee | shop sign made to stack vertically | one | caps only | 0.71 | no |
| Anybody | from very narrow to very wide in one file; good for animation | 100 to 900 + width, italic | 0.88 | 0.46 | switch on |
| Righteous | art deco poster, softened | one | 0.75 | 0.52 | no |
| Faster One | speed lines built in; one word | one | 0.85 | 0.70 | no |

### Apps, forms and dashboards
Text people work in all day.

| Font | Looks like | Weights | Small letters | Width | Numbers line up |
|---|---|---|---|---|---|
| Work Sans | roomy and plain; best from 14 px up | 100 to 900, italic | 0.76 | 0.55 | switch on |
| Manrope | modern and geometric; one weight range for the whole product | 200 to 800 | 0.75 | 0.50 | switch on |
| IBM Plex Sans | precise and corporate; numbers line up by default | 100 to 700 + width, italic | 0.74 | 0.50 | yes |
| IBM Plex Sans Condensed | the same voice for tight tables | 100 to 700, italic | 0.74 | 0.46 | yes |
| Source Sans 3 | quiet, narrow, reads well in long help text | 200 to 900, italic | 0.72 | 0.45 | yes |
| Lexend | wide spacing meant to ease reading; education | 100 to 900 | 0.75 | 0.55 | no |
| Red Hat Text | open and friendly at small sizes | 300 to 700, italic | 0.70 | 0.50 | switch on |
| Recursive | slides from sans to code to casual in one file | 300 to 1000 + casual, mono, slant | 0.75 | 0.56 | yes |

### Handwriting and brush
A person speaking. Never for facts people must not misread.

| Font | Looks like | Weights | Small letters | Width | Numbers line up |
|---|---|---|---|---|---|
| Kalam | felt pen notes, three weights | 300 to 700 | 0.71 | 0.45 | no |
| Patrick Hand | neat printing; comics and worksheets | one | 0.71 | 0.40 | no |
| Permanent Marker | thick marker; capitals only | one | 0.80 | 0.55 | no |
| Homemade Apple | real cursive; signature or one line | one | 0.60 | 0.60 | no |
| Yellowtail | 1950s diner sign | one | 0.62 | 0.37 | no |
| Great Vibes | formal wedding script; small body, set it very large | one | 0.44 | 0.32 | no |
| Sacramento | thin single-line script; no small sizes | one | 0.41 | 0.33 | no |
| Pacifico | surf shop; heavily used | one | 0.54 | 0.46 | no |

### Formal and quiet
Invitations, perfume, law, hotels, architecture.

| Font | Looks like | Weights | Small letters | Width | Numbers line up |
|---|---|---|---|---|---|
| Cormorant Garamond | tall and delicate; 20 px or larger | 300 to 700, italic | 0.62 | 0.44 | switch on |
| Marcellus | stone inscription with lowercase | one | 0.71 | 0.50 | no |
| Cinzel | Roman capitals; names and titles | 400 to 900 | 0.86 | 0.64 | no |
| Italiana | thin and calligraphic; big sizes | one | 0.71 | 0.48 | no |
| Poiret One | art deco hairline; big sizes | one | 0.60 | 0.46 | switch on |
| Forum | classical, slightly wide; restaurant names | one | 0.64 | 0.45 | no |
| Bodoni Moda | fashion masthead; adjusts contrast to size | 400 to 900 + size, italic | 0.61 | 0.53 | switch on |
| Tenor Sans | elegant sans; captions beside a thin serif | one | 0.71 | 0.53 | no |

## Not covered

Arabic, Hebrew, Indic, Thai, Chinese, Japanese and Korean need fonts drawn for them. Look for a Noto family first and ask a reader of the language to check it.
