# python contrast.py '#TEXT' '#BACKGROUND'   prints the WCAG contrast ratio of two colors
# python contrast.py                         checks every palette in assets/palettes.json
import json, pathlib, sys

def light(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v]
    return .2126 * r + .7152 * g + .0722 * b

def ratio(a, b):
    a, b = sorted((light(a), light(b)), reverse=True)
    return (a + .05) / (b + .05)

if len(sys.argv) == 3:
    r = ratio(*sys.argv[1:])
    print(f"{r:.2f}:1  " + ("fine for all text" if r >= 4.5 else "large text, icons and buttons only" if r >= 3 else "too low"))
else:
    rules = [("text", "bg", 4.5), ("muted", "bg", 4.5), ("on_primary", "primary", 4.5), ("on_accent", "accent", 4.5), ("primary", "bg", 3), ("accent", "bg", 3)]
    palettes, bad = json.loads((pathlib.Path(__file__).parent.parent / "assets/palettes.json").read_text()), 0
    for name, p in palettes.items():
        for a, b, need in rules:
            r = ratio(p["colors"][a], p["colors"][b])
            if r < need: bad += 1; print(f"{name}: {a} on {b} is {r:.2f}, needs {need}")
    print(f"{len(palettes)} palettes checked, {bad} problems")
    sys.exit(bool(bad))
