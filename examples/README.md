# Examples

The code behind the pictures on the front page. Claude wrote all of it with these skills. The record fair and the keyboard switch are made up.

| Example | Skill | Make it again |
|---|---|---|
| [record-fair-poster](record-fair-poster) | graphic-studio | Put `Caprasimo-Regular.ttf`, `ZillaSlab-Medium.ttf` and `ZillaSlab-SemiBold.ttf` from Google Fonts in `fonts/`. Take a 2000x2000 screenshot of `sleeve.html` and a 1000x1000 one of `label.html`. Then `python record.py sleeve.png label.png poster.png 1080 1350 48` |
| [switch-site](switch-site) | award-site-builder | Open `index.html`. To render the frames again: `python render.py frames-png 1000 1250 48 0 81`, then save them as WebP in `frames/` |
| [twisted-pot](twisted-pot) | bambu-print-files | `python planter.py twisted-pot.stl` makes the model. Slice it with Bambu Studio and the settings in `profiles/`, take `plate_1.gcode` out of the sliced file, then `python layers.py plate_1.gcode frames 1080 1350 24 0 59` |

The Python scripts need Python 3.13 and `pip install bpy scipy pillow numpy trimesh`. They use a graphics card when there is one.
