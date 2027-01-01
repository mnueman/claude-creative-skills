---
name: color-palette-library
description: "50 ready-made color palettes with accessible contrast (WCAG AA) and a named role for every color. Use when choosing colors or a color scheme for anything visual: website, landing page, app, dashboard, dark mode, poster, flyer, social graphic, thumbnail, logo, slides or video. Also use when colors look generic, muddy, washed out or AI-made, when text is hard to read, or when the user asks for hex codes, a brand palette, CSS color variables or design tokens. Pick by subject and mood, with a CSS pattern, a JSON file and the contrast formula included."
license: MIT
---

# Color palette library

50 palettes, 27 dark and 23 light. Every palette has 13 roles and passes WCAG AA: text and muted 4.5:1 on bg, on_primary/on_accent 4.5:1 on their fill, primary and accent 3:1 on bg. Arctic-glass surface has alpha (frosted panels).

## How to use
- Pick by the subject's feeling, not by trend. Read the 'good for' column; adjust one hue if the brand needs it and re-check contrast.
- Roles: bg (page), surface (cards), raised (popovers), border, text, muted (secondary text), primary (brand), accent (the one loud action), on_* (text on that fill), danger/warning/success (meaning only, never decoration).
- One loud color does the shouting. Accent and primary get different jobs. One accent action per view.
- Dark backgrounds lean slightly toward the primary's hue; light ones are warm or cool paper, rarely pure white.
- On the web, write the roles as CSS variables from the table, as shown under "In CSS" below. For other code, `assets/palettes.json` holds the same values.
- Always show a palette as swatches on a mock of the real page; a hex code alone tells a person nothing.
- For a graphic or video use only three or four roles: bg over most of the picture, text, primary, and accent once. Skip cards, borders and status colors. In a rendered 3D scene treat the hex as the paint color, then compare the finished render, because light shifts it.
- After any change, work the contrast out again with the formula under "Check contrast". Calculate it, don't judge it by eye.

## In CSS

One block per palette, all 13 roles. Set `data-palette` on the page's root element to switch.

```css
[data-palette="void-signal"] {
  color-scheme: dark;
  --bg: #05040A; --surface: #101018; --raised: #1A1528; --border: #2A2342;
  --text: #EDE9FE; --muted: #9B95B8;
  --primary: #A855F7; --on-primary: #0A0012;
  --accent: #C6FF3D; --on-accent: #0D1400;
  --danger: #FF3B5C; --warning: #FFB224; --success: #3DDC97;
}
```

## Check contrast

The WCAG ratio of two colors, step by step:

1. Divide each of red, green and blue by 255.
2. Make each one linear. At or below 0.04045, divide by 12.92. Above it, add 0.055, divide by 1.055, then raise to the power 2.4.
3. Lightness is 0.2126 of red plus 0.7152 of green plus 0.0722 of blue.
4. Add 0.05 to both lightness values and divide the larger by the smaller.

Needed: 4.5 for text, 3 for large text, icons, buttons and shapes. To test your working, `#EDE9FE` on `#05040A` comes out at 17.20.

## Palettes
| slug | D/L | good for | bg | surface | raised | border | text | muted | primary | on_primary | accent | on_accent | danger | warning | success |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| void-signal | D | Security / AI | #05040A | #101018 | #1A1528 | #2A2342 | #EDE9FE | #9B95B8 | #A855F7 | #0A0012 | #C6FF3D | #0D1400 | #FF3B5C | #FFB224 | #3DDC97 |
| honeycore | L | Playful studio | #FFE500 | #FFF4A3 | #FFFFFF | #0B0B0B | #0B0B0B | #4A4300 | #0B0B0B | #FFE500 | #C8211A | #FFFFFF | #A30E1E | #B45309 | #0F7B4F |
| midnight-amber | D | Security, violet with alert amber | #07060D | #120E1F | #1C1630 | #2E2647 | #F1EDFF | #A39CC0 | #A855F7 | #0A0012 | #FFB224 | #1F1300 | #FF4D6D | #FFB224 | #3DDC97 |
| hologram | D | Futuristic product, X-ray, scans | #04070C | #0A1220 | #111C2E | #1E2F47 | #E6F6FF | #8FA6BF | #5EEAD4 | #00211C | #A78BFA | #12052E | #FF5C7A | #FBBF24 | #34D399 |
| chrome-noir | D | Luxury, automotive, metal renders | #0A0A0B | #141416 | #1E1E21 | #2E2E33 | #F2F2F3 | #9A9BA1 | #C9CCD1 | #0A0A0B | #D8B67A | #1E1505 | #E5484D | #F5A524 | #46A758 |
| infrared | D | Agencies, bold launches | #0B0607 | #170D0F | #221417 | #3A2226 | #F7F1F1 | #B19A9D | #FF2E3B | #0B0607 | #F2F4F7 | #0B0607 | #FF2E3B | #FFB224 | #3DDC97 |
| ember-watch | D | Hardware, sport, titanium glow | #0B0B0D | #151518 | #1F1F23 | #303036 | #F4F3F1 | #A7A9AC | #FF6A13 | #1A0800 | #8FD3FF | #00243A | #FF4D4F | #FFB224 | #4ADE80 |
| forest-terminal | D | Dev tools, CLIs | #06110C | #0C1C15 | #13281E | #1F3D2E | #E5F7EC | #8DB3A0 | #59F2A3 | #002614 | #FFC857 | #261A00 | #FF6B6B | #FFC857 | #59F2A3 |
| cobalt-lab | L | Research, SaaS, docs | #FBFBFD | #F1F3F9 | #FFFFFF | #D9DEEA | #0E1220 | #566079 | #2B4BFF | #FFFFFF | #D2401A | #FFFFFF | #B42318 | #B54708 | #067647 |
| arctic-glass | L | Glassmorphism UIs | #EAF0F8 | #F7FAFDCC | #FFFFFF | #C9D5E6 | #0B1324 | #4F5D75 | #4F46E5 | #FFFFFF | #0E7490 | #FFFFFF | #DC2626 | #B45309 | #047857 |
| seltzer-pop | L | Consumer brands, color blocks | #FFE4F5 | #FFF5FB | #FFFFFF | #1B1B1B | #1B1B1B | #5C3550 | #D11F33 | #FFFFFF | #0A7350 | #FFFFFF | #B4141F | #B45309 | #0E7A50 |
| graphite-paper | L | Editorial, portfolios | #F3F4F1 | #E9EBE6 | #FFFFFF | #C8CCC3 | #111418 | #555B61 | #111418 | #F3F4F1 | #2340FF | #FFFFFF | #C42B1C | #9A5B00 | #1E7A46 |
| obsidian-orchid | D | Studios, music, nightlife | #09070B | #141017 | #1E1822 | #33283A | #F6EEF7 | #A898AD | #E03CFF | #000000 | #FFD23F | #000000 | #FF4D6A | #FFB224 | #3DDC97 |
| deep-sea | D | Ocean, climate, data science | #030B14 | #081626 | #0E2136 | #173250 | #E3F1FF | #8AA4C0 | #22D3EE | #000000 | #F472B6 | #000000 | #FF5C7A | #FBBF24 | #34D399 |
| mars-colony | D | Space, aerospace launches | #0E0806 | #1A110D | #251813 | #3D2820 | #F6ECE6 | #B39E93 | #FF6B3D | #000000 | #9EC5FF | #000000 | #FF4D4F | #FFC14D | #5EDC8C |
| neon-tokyo | D | Gaming, streetwear, cyberpunk | #07050F | #110C1F | #1A132D | #2C2147 | #F4EEFF | #A59CC4 | #FF2E88 | #000000 | #00E5FF | #000000 | #FF3355 | #FFD000 | #2EF2A4 |
| radar-green | D | Defense, monitoring, ops | #020804 | #07140B | #0D1F12 | #173521 | #DDFBE6 | #86AD92 | #39FF88 | #000000 | #F5F542 | #000000 | #FF5252 | #F5F542 | #39FF88 |
| blackbox | D | Minimal tech, devtools | #000000 | #0D0D0D | #171717 | #262626 | #FAFAFA | #A3A3A3 | #3B82F6 | #000000 | #FAFAFA | #000000 | #EF4444 | #F59E0B | #22C55E |
| aurora | D | Wellness tech, AI assistants | #050A0E | #0B151B | #122029 | #1D3340 | #E8F7F4 | #93ADAA | #4DFFB8 | #000000 | #B79CFF | #000000 | #FF6B8A | #FFC857 | #4DFFB8 |
| copper-vault | D | Finance, crypto, private banking | #0C0B0A | #171513 | #211E1B | #35302B | #F5F0EA | #A9A097 | #E08A4B | #000000 | #7FD1B9 | #000000 | #F0544F | #F5B748 | #54C48A |
| ultraviolet | D | Concerts, AI art, Web3 | #0D0221 | #170833 | #211046 | #35206A | #F3ECFF | #AC9DD3 | #9D4DFF | #000000 | #3DF5FF | #000000 | #FF4D8D | #FFD166 | #3DF5A8 |
| volcanic | D | Energy, fitness, power tools | #0B0909 | #161212 | #201A1A | #352B2B | #F7F1EF | #ABA09E | #FF4D1A | #000000 | #FFE14D | #000000 | #FF3B3B | #FFE14D | #4ADE80 |
| signal-blue | D | Fintech, security dashboards | #060A14 | #0D1424 | #141E33 | #22304D | #EAF0FF | #94A2C2 | #4D7CFF | #000000 | #FF7A59 | #000000 | #FF4D6A | #FFC24D | #3DDC97 |
| noir-gold | D | Watches, hotels, premium | #080807 | #121210 | #1C1B18 | #2E2C27 | #F4F0E6 | #A8A396 | #D4AF37 | #000000 | #E8E4D8 | #000000 | #E5484D | #E8A33D | #4CAF7A |
| toxic | D | Energy drinks, esports | #0A0C0A | #141714 | #1D211D | #2E352E | #F0F7EE | #9EAB9B | #A6FF00 | #000000 | #FF3EA5 | #000000 | #FF4040 | #FFD400 | #A6FF00 |
| moonlit-sage | D | Calm apps, journaling | #0E1210 | #161B18 | #1F2622 | #2F3833 | #E6EDE8 | #9AA79F | #9CC5A1 | #000000 | #E3C58F | #000000 | #E5787A | #E3C58F | #9CC5A1 |
| plasma | D | Physics, AI labs, generative art | #05030A | #0E0A18 | #171127 | #281D42 | #F1EBFF | #A49BC0 | #FF4FD8 | #000000 | #4F8BFF | #000000 | #FF4F6E | #FFB84F | #4FFFB0 |
| carbon-race | D | Motorsport, automotive | #0A0A0A | #141414 | #1E1E1E | #303030 | #F5F5F5 | #A6A6A6 | #FFD600 | #000000 | #E10600 | #FFFFFF | #FF3B30 | #FFD600 | #34C759 |
| tidal-mint | D | Health tech, climate SaaS | #041312 | #0A1F1E | #102C2A | #1B4340 | #E2FAF6 | #8CB3AE | #2DE2C4 | #000000 | #FFB4A2 | #000000 | #FF6B6B | #FFD166 | #2DE2C4 |
| dusk-rose | D | Beauty, fashion after dark | #120A10 | #1D1119 | #291923 | #422A38 | #F8ECF3 | #B59CAA | #FF8FB8 | #000000 | #F8D49B | #000000 | #FF5A6E | #F8C46B | #6EDBA5 |
| desert-night | D | Outdoor gear, adventure | #0B0D18 | #141727 | #1D2136 | #2E3452 | #F2EEE6 | #A8A6B3 | #F2B56B | #000000 | #7C8CFF | #000000 | #FF6B6B | #F2B56B | #5EDC8C |
| solar-flare | D | Energy, solar, keynotes | #07060A | #110F16 | #1B1822 | #2D2838 | #F6F1E7 | #A9A2AE | #FFB020 | #000000 | #FF4D8D | #000000 | #FF4D4D | #FFB020 | #4ADE80 |
| paper-press | L | Newsrooms, long reads | #F7F4EC | #EFEADF | #FFFFFF | #D6CFBF | #16130E | #5A5245 | #C1121F | #FFFFFF | #1D3557 | #FFFFFF | #A4161A | #8A5A00 | #2B7A3D |
| oat-milk | L | Cafes, food, lifestyle | #F6EFE6 | #EEE3D6 | #FFFFFF | #DCCDBB | #2A1F17 | #6B5A4B | #8A4B2A | #FFFFFF | #3F6B4E | #FFFFFF | #A8321F | #8A5A00 | #2F6B45 |
| swiss-red | L | Architecture, design studios | #FFFFFF | #F4F4F4 | #FFFFFF | #DADADA | #111111 | #595959 | #E30613 | #FFFFFF | #111111 | #FFFFFF | #B00010 | #9A5B00 | #1E7A46 |
| mint-fresh | L | Consumer fintech, health apps | #F2FBF7 | #E5F6EE | #FFFFFF | #C6E8D8 | #0B2219 | #47645A | #0A8F5B | #000000 | #5B3FD6 | #FFFFFF | #C2281F | #9A5B00 | #0A8F5B |
| lavender-lab | L | AI products, education | #F6F3FF | #ECE7FD | #FFFFFF | #D7CEF5 | #1A1238 | #5A5180 | #6D3AE8 | #FFFFFF | #D9480F | #000000 | #C2283A | #9A5B00 | #18794E |
| sunbaked | L | Travel, hospitality, summer | #FBF1E6 | #F5E4D1 | #FFFFFF | #E7CDB0 | #2B1A0E | #6E5440 | #C2410C | #FFFFFF | #0F6E78 | #FFFFFF | #A61B1B | #8A5A00 | #2F6B45 |
| blueprint | L | Engineering, hardware specs | #EEF3FA | #E2EAF6 | #FFFFFF | #BFD0EA | #0A1A33 | #4A5C78 | #1F4FD1 | #FFFFFF | #E8590C | #000000 | #C02030 | #9A5B00 | #1E7A46 |
| riso-print | L | Zines, indie brands, events | #FAF7F0 | #F1ECE0 | #FFFFFF | #D9D2C2 | #1A1A1A | #5B5750 | #E8327C | #000000 | #00838F | #000000 | #C4183C | #9A5B00 | #1E7A46 |
| gallery-white | L | Museums, photographers | #FCFCFA | #F3F3F0 | #FFFFFF | #E2E2DC | #121212 | #5E5E5A | #121212 | #FFFFFF | #7A5C2E | #FFFFFF | #B3261E | #8A5A00 | #2E6B3F |
| citrus | L | Juice, kids, playful SaaS | #FFFDF2 | #FBF6DC | #FFFFFF | #E8E0B4 | #1C1A0C | #5E5A3C | #E85D04 | #000000 | #2D7D0A | #FFFFFF | #C1121F | #8A5A00 | #2D7D0A |
| nordic-fog | L | Furniture, interiors, B2B | #F2F4F5 | #E7EBED | #FFFFFF | #CDD5DA | #14202A | #56636D | #1F5C4A | #FFFFFF | #B5542C | #FFFFFF | #B3261E | #8A5A00 | #1F5C4A |
| peach-fuzz | L | Beauty, wellness, DTC | #FFF0EB | #FCE2D9 | #FFFFFF | #F0C9BC | #2E1420 | #6E4A57 | #B33A5B | #FFFFFF | #3D5A80 | #FFFFFF | #A4161A | #8A5A00 | #2F6B45 |
| electric-chalk | L | Dev tool landings, hackathons | #FAFAFB | #F0F0F3 | #FFFFFF | #DCDCE3 | #0C0C14 | #55556A | #5B21FF | #FFFFFF | #00A37A | #000000 | #D11A2A | #9A5B00 | #00A37A |
| matcha | L | Tea, wellness, slow brands | #F5F3EA | #EAE7DA | #FFFFFF | #D3CFBC | #1E2418 | #585F4E | #4A6B2A | #FFFFFF | #9C4A2F | #FFFFFF | #A4161A | #8A5A00 | #4A6B2A |
| y2k-chrome | L | Fashion drops, music releases | #EEF0F4 | #E1E5EC | #FFFFFF | #C5CCD8 | #101421 | #4E5668 | #E0218A | #000000 | #2B59FF | #FFFFFF | #C4183C | #9A5B00 | #1E7A46 |
| brutalist | L | Portfolios, manifestos | #E8E6E1 | #DDDAD3 | #F4F3F0 | #111111 | #111111 | #4D4B46 | #111111 | #FFFFFF | #0038FF | #FFFFFF | #C00000 | #8A5A00 | #1E6B3A |
| cream-cobalt | L | Agencies, publishing | #FBF6EC | #F3EBDC | #FFFFFF | #E0D3BC | #0E1A4D | #4D5679 | #1F3FD8 | #FFFFFF | #E4572E | #000000 | #B3261E | #8A5A00 | #2E6B3F |
| candy-shop | L | Kids, games, confectionery | #FFF5FA | #FFE8F3 | #FFFFFF | #F7C6DD | #2A0F1F | #6E4560 | #D6246E | #FFFFFF | #0077B6 | #FFFFFF | #B4141F | #8A5A00 | #1E7A46 |