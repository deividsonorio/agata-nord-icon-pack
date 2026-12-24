"""Preview sheet of what GTK picks at each size.

usage: python3 preview_gtk.py <themes folder> <output.png>
"""
import io
import subprocess
import sys

import gi
from PIL import Image, ImageDraw

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk  # noqa: E402

NAMES = ["system-file-manager", "firefox", "google-chrome", "code", "mintinstall", "mintupdate",
         "preferences-system", "utilities-terminal", "thunderbird", "folder", "folder-download", "user-home",
         "user-desktop", "user-trash", "folder-blue", "text-plain", "application-pdf", "computer",
         "drive-harddisk", "edit-copy", "go-previous", "audio-volume-high", "network-wireless",
         "audio-volume-high-symbolic", "folder-symbolic"]
SIZES = [16, 22, 24, 32, 48, 96]
THEMES = [("Agata-Nord-Dark", "#303744", "#ECEFF4"), ("Agata-Nord-Light", "#ECEFF4", "#2E3440")]
sheets = []
for theme, bg, fg in THEMES:
    icons = Gtk.IconTheme.new()
    icons.set_search_path([sys.argv[1]])
    icons.set_custom_theme(theme)
    img = Image.new("RGBA", (200 + 110 * len(SIZES), 26 + 104 * len(NAMES)), bg)
    draw = ImageDraw.Draw(img)
    draw.text((6, 6), theme, fill=fg)
    for row, name in enumerate(NAMES):
        y = 26 + row * 104
        draw.text((6, y + 45), name, fill=fg)
        for col, size in enumerate(SIZES):
            x = 200 + col * 110
            info = icons.lookup_icon(name, size, 0)
            if not info:
                draw.text((x, y + 45), "missing", fill="#BF616A")
                continue
            png = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), info.get_filename()],
                                 capture_output=True, check=True).stdout
            img.alpha_composite(Image.open(io.BytesIO(png)).convert("RGBA"), (x, y + (100 - size) // 2))
    sheets.append(img)
both = Image.new("RGBA", (sum(s.width for s in sheets), sheets[0].height))
for i, sheet in enumerate(sheets):
    both.paste(sheet, (i * sheet.width, 0))
both.save(sys.argv[2])
