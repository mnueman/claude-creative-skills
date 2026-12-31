---
name: bambu-print-files
description: "Prepares, slices and checks 3D print files for Bambu Lab printers with the Bambu Studio command line, so the file is tested before anyone prints it. Use when writing, exporting, fixing or delivering any 3D print file (STL, 3MF, gcode.3mf) for a Bambu Lab P1S or similar printer, when a 3MF won't open or slice in Bambu Studio, when running Bambu Studio headless on Linux or in CI, when a CLI slice crashes with a segfault, or when a print file won't show up in Bambu Handy. Covers project settings, filament slots, supports, brims, printer ids, preview thumbnails and design rules for FDM parts that print without supports."
license: MIT
---

# Bambu print files: configure, slice, validate, deliver

Load this before writing any file meant to be 3D printed. The rule: **never hand over a print file that has not been through Bambu Studio's own slicer in this session.** A mesh that passes trimesh checks is not a tested print file.

## Printer and defaults

Written for and used with a Bambu Lab P1S. For another printer, swap in its machine, process and filament profile names, its bed size and its printer id, and check them against the official profiles before slicing. If the user hasn't said which printer they have, ask.

- Printer: Bambu Lab P1S, stock 0.4 mm nozzle, 0.20 mm layers, 256 x 256 mm bed.
- Profiles: machine `Bambu Lab P1S 0.4 nozzle`, process `0.20mm Standard @BBL X1C`, filament `Bambu PLA Basic @BBL P1S 0.4 nozzle` unless the user names another material. Bed type `Textured PEI Plate`. P1S printer model id is `C12`.
- Ask or state the filament assumption (PLA vs PETG) in the hand-off; re-slice if it is wrong.

## What to deliver

1. **A sliced `.gcode.3mf` per plate/color.** This is the only thing the printer and the Handy app can print. An unsliced project `.3mf` cannot be printed from Handy; Handy is not a slicer and cannot import a local file from the phone.
2. One color per file. If the print has two colors on separate plates, make two separate single-filament projects (filament slot 1 in each) and slice each. Do not rely on per-object `extruder` metadata to put a second color on plate 2: Bambu Studio ignored it and sliced everything on filament 1.
3. Name files with the version and color, e.g. `thing_v3.1_green_body.gcode.3mf`.
4. In the hand-off say: which filament to load for each file, print time and grams (from `result.json`), what was checked, and what could not be checked. Tell the user to copy the files to the printer's microSD card and start them from the printer screen or Handy's printer file list.
5. Be honest that Handy itself cannot be run from here. The slicer run is the test.

## Building the project 3MF (input to the slicer)

Zip with these entries:

- `[Content_Types].xml`, `_rels/.rels` pointing at `/3D/3dmodel.model`.
- `3D/3dmodel.model`: core 3MF, unit millimeter, metadata `Application` = `BambuStudio-01.09.07.52` and `BambuStudio:3mfVersion` = `1`. One `<object>` per part with an inline mesh. Center each mesh's XY bounding box on its origin with z min = 0, and place it with the build item transform.
- Placement: plate 1 spans x 0..256, y 0..256. Plate N is offset by 307.2 mm in x (bed x 1.2). Keep every part at least 6 mm inside the bed and 5 mm from its neighbors. Simplest and most reliable: one plate per project.
- `Metadata/model_settings.config`: `<object id>` with `name` and `extruder`, then a `<plate>` with `plater_id`, `plater_name`, `locked`, and one `<model_instance>` per object (`object_id`, `instance_id` 0, `identify_id`). Leave out `<part>` elements.
- `Metadata/project_settings.config` (JSON): required, or Bambu Studio rejects the settings. Build it from the official profiles in the BambuStudio repo (`resources/profiles/BBL/{machine,process,filament}`, sparse git clone works): resolve each profile's `inherits` chain, merge parent then child, drop `inherits, type, instantiation, setting_id, from, name, compatible_printers, compatible_prints, include, description, filament_id`, then add:
  - `from: project`, `name: project_settings`, `version`, `printer_settings_id`, `print_settings_id`, `filament_settings_id` (list), `filament_ids`, `filament_colour`, `filament_type`, `curr_bed_type`, `printer_model`, `print_compatible_printers`.
  - `different_settings_to_system` and `inherits_group`: **length must be number of filaments + 2**. A wrong length makes the slicer segfault on load.
  - Overrides as strings, e.g. `enable_support: "1"`, `support_type: "tree(auto)"`, `support_on_build_plate_only`, `support_threshold_angle: "30"`, `brim_type`, `brim_width`.

## Slicing with Bambu Studio CLI (the validation)

Setup (needs the user's OK to download and run the slicer; ask once if not already given):

```bash
mkdir -p ~/bsapp && cd ~/bsapp
# get the Linux AppImage from the official releases page, github.com/bambulab/BambuStudio/releases
gh release download -R bambulab/BambuStudio -p '*fedora*.AppImage' -O bs.AppImage     # or download it by hand
chmod +x bs.AppImage && ./bs.AppImage --appimage-extract >/dev/null
apt-get update -q && apt-get install -y -q libopengl0 libosmesa6 libsoup-2.4-1 libgtk-3-0t64 libglu1-mesa libegl1 xvfb
# Ubuntu 24.04 has no webkit2gtk-4.0; the CLI never calls it, so empty stand-ins are enough
mkdir stub && echo > stub/e.c
gcc -shared -o stub/libwebkit2gtk-4.0.so.37 stub/e.c -Wl,-soname,libwebkit2gtk-4.0.so.37
gcc -shared -o stub/libjavascriptcoregtk-4.0.so.18 stub/e.c -Wl,-soname,libjavascriptcoregtk-4.0.so.18
export LD_LIBRARY_PATH=$PWD/squashfs-root/bin:$PWD/stub
```

These steps were worked out on Bambu Studio 2.4.0 on Ubuntu 24.04. File names, library names and settings can change between versions, so check the asset list first and say which version you ran. On a Mac or Windows computer with Bambu Studio installed, use the installed program's command line instead.

Slice (run in an empty output folder per project):

```bash
xvfb-run -a ~/bsapp/squashfs-root/bin/bambu-studio --debug 2 --slice 0 --outputdir . \
  --export-3mf NAME.gcode.3mf /path/to/NAME_project.3mf
```

Pass criteria, all required:

- `result.json` exists, `return_code` 0, `error_string` "Success.". A segfault or missing `result.json` is a fail: fix the project and re-slice.
- Every plate lists the intended objects and the intended filament id.
- In `plate_N.gcode`: header shows `printer_model = Bambu Lab P1S`, right nozzle, layer height, bed type; the settings you overrode actually appear (`enable_support`, `support_type`, `brim_type`).
- Count `; FEATURE:` lines: supports present when expected (`Support`, `Support interface`), and check `Brim` if you asked for one. Bambu Studio silently drops a brim where tree supports surround the part; report that if it happens.
- Parse extruding `G1` moves after the first `CHANGE_LAYER`: X and Y inside 0..256, max Z matches the part height.
- Read warnings in `Metadata/slice_info.config` and pass on anything that matters.

Noise to ignore: `Not precalculated Placeable areas requested`, `tree support default to organic support`, missing `process_full` preset, `nozzle_volume_type not found`, and the GLFW Wayland error.

## Fix-ups after slicing

The headless CLI leaves two gaps. Patch the exported `.gcode.3mf` (rewrite the zip, do not touch the gcode):

- **Printer id:** `Metadata/slice_info.config` has `printer_model_id` empty. Set it to `C12` for the P1S.
- **Preview pictures:** GLFW cannot start, so no thumbnails are written, but `_rels/.rels` already points at them. Render and add `Metadata/plate_1.png` (512 px, transparent background), `plate_1_small.png` (128 px), `plate_no_light_1.png`, `top_1.png`, `pick_1.png`, and add `thumbnail_file`, `thumbnail_no_light_file`, `top_file`, `pick_file` metadata after the plate's `gcode_file` line in `Metadata/model_settings.config`.

Then validate the final package:

- Zip integrity passes; every XML entry parses.
- md5 of `Metadata/plate_1.gcode` equals `Metadata/plate_1.gcode.md5`.
- Every target in `_rels/.rels` exists in the zip.
- Re-open it with `bambu-studio --info FILE.gcode.3mf`; exit code 0 and `manifold = yes`.

Tell the user the printer id and previews were added by hand, since that part is not Bambu-generated.

## Design rules to check before slicing

- Every part: watertight, single body, z min = 0, positive volume. Drop sliver bodies under 1 mm3 after booleans. Keep meshes in float64 (npz) between steps; STL round trips can break manifoldness.
- Every feature at least 1 mm, including walls around sockets and holes.
- No flat overhangs. Give blind holes that open on the bed a 45 degree cone roof, never a flat roof. Prefer orientations that need no supports; when supports are unavoidable, say where and why.
- A part that touches the bed on a line or point (round tires) needs a flat spot or it has almost no bed contact.
- Push fits without glue: six-sided peg in a round socket, corners squeezing 0.075 to 0.10 mm each, flats clear, plus a shoulder for the part to rest on.
- Two flat-printed halves cannot have pegs on their bed faces, so they cannot snap to each other without loose parts or glue.
- Change only what was asked, label every version, and report exactly what changed.

## If the slicer cannot be run

Do not present the file as tested. Say the slice test did not run and why, deliver the project file clearly labeled as unsliced and untested, and tell the user it must be sliced in Bambu Studio on a computer before it can print.