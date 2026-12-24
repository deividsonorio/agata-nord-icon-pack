"""Preview sheet of generated icons.

usage: python3 preview.py <theme> <output.png> <background> <size> <category/name>...
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

from design import render

theme, out, bg, size, names = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5:]
cols, cell = 10, 112
img = Image.new("RGBA", (cols * cell, (len(names) + cols - 1) // cols * cell), bg)
draw = ImageDraw.Draw(img)
fg = "#ECEFF4" if bg.startswith("#3") else "#2E3440"
base = f"{size}x{size}" if size <= 24 else "48x48"
for i, name in enumerate(names):
    x, y = i % cols * cell, i // cols * cell
    path = os.path.join(theme, base, name + ".svg")
    if os.path.exists(path):
        with open(path) as fh:
            px = size if size <= 24 else 72
            img.alpha_composite(render(fh.read(), px), (x + (cell - px) // 2, y + 14))
    draw.text((x + cell / 2, y + 100), name.split("/")[1][-17:], fill=fg,
              font=ImageFont.load_default(size=11), anchor="mm")
img.save(out)
