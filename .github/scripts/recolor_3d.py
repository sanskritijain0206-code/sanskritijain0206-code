"""Recolors the language donut in the 3D contribution SVG to the profile's pink palette."""
import re

PATH = "profile-3d-contrib/profile-pink.svg"
PALETTE = ["#f8c8dc", "#d68aa8", "#8f5f78", "#cdb8c3", "#b9789a", "#6b4d5e", "#e6dce2", "#4f3545"]

s = open(PATH).read()
legend = list(re.finditer(r'fill="(#[0-9a-fA-F]{6})" class="stroke-bg" stroke-width="1px"', s))
if legend:
    start = s.rfind("<g", 0, legend[0].start())
    start = s.rfind("<g", 0, start)  # enclosing pie group
    colors = []
    for m in legend:
        c = m.group(1).lower()
        if c not in colors:
            colors.append(c)
    mapping = {c: PALETTE[i % len(PALETTE)] for i, c in enumerate(colors)}
    head, tail = s[:start], s[start:]
    for old, new in mapping.items():
        tail = re.sub(re.escape(old), new, tail, flags=re.I)
    open(PATH, "w").write(head + tail)
    print("recolored", mapping)
