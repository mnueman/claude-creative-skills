# Examples

The code behind the pictures on the front page. Claude wrote all of it with these skills. The record fair, the keyboard switch, the ferry company and the repair shop are made up.

| Example | Skill | Make it again |
|---|---|---|
| [record-fair-poster](record-fair-poster) | graphic-studio | Put `Caprasimo-Regular.ttf`, `ZillaSlab-Medium.ttf` and `ZillaSlab-SemiBold.ttf` from Google Fonts in `fonts/`. Take a 2000x2000 screenshot of `sleeve.html` and a 1000x1000 one of `label.html`. Then `python record.py sleeve.png label.png poster.png 1080 1350 48` |
| [switch-site](switch-site) | award-site-builder | Open `index.html`. To render the frames again: `python render.py frames-png 1000 1250 48 0 81`, then save them as WebP in `frames/` |
| [twisted-pot](twisted-pot) | bambu-print-files | `python planter.py twisted-pot.stl` makes the model. Slice it in Bambu Studio for the P1S with 0.20 mm Standard, Bambu PLA Basic and no supports, take `plate_1.gcode` out of the sliced file, then `python layers.py plate_1.gcode frames 1080 1350 24 0 59` |
| [ferry-directions](ferry-directions) | design-directions | Open `compare.html` from a local server. For the same lettering put `BigShoulders`, `Newsreader`, `Newsreader-Italic`, `AlfaSlabOne-Regular` and `ZillaSlab-SemiBold` from Google Fonts in `fonts/` |
| [repair-board](repair-board) | ui-motion, filmed with video-caption-editor | Put `BricolageGrotesque` from Google Fonts in `fonts/` as `b.ttf`, run `python -m http.server` in the folder and open it. To film it: `node record.mjs story.json shots`, then `python demo.py shots board.mp4 --size 960x640 --zoom 1.35` |

The captioned clip was made with `skills/video-caption-editor/scripts/cut.py`:

```bash
python cut.py friday.mp4 out.mp4 --words words.json --frame 1080x1350 --captions TitanOne-Regular.ttf "Titan One"
```

The Python scripts need Python 3.13 and `pip install bpy scipy pillow numpy trimesh`. They use a graphics card when there is one.
