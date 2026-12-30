"""Creates the store images (docs/cover.png and docs/overview.png) from the built themes.

usage: python3 scripts/showcase.py     (run scripts/build.py first)
"""
import io
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TITLE, THEME = "AGATA NORD", "Agata-Nord"
BACKGROUND, BACKGROUND_END = "#2E3440", "#3B4252"
TEXT, MUTED, LINE = "#ECEFF4", "#AEB7C8", "#4C566A"
TITLE_GRADIENT = ("#8FBCBB", "#81A1C1", "#5E81AC")
SWATCHES = ("#8FBCBB", "#88C0D0", "#81A1C1", "#5E81AC", "#BF616A", "#D08770", "#EBCB8B", "#A3BE8C", "#B48EAD")

WIDTH = 1600
APPS = [
    "firefox google-chrome thunderbird velocitty code libreoffice-writer libreoffice-calc libreoffice-impress",
    "spotify vlc telegram steam discord gimp inkscape blender",
    "obs mintinstall mintupdate preferences-system system-file-manager org.gnome.Calculator org.gnome.Calendar",
]
PLACES = ("folder folder-documents folder-download folder-music folder-pictures folder-videos user-home "
          "user-desktop")
MORE_PLACES = "folder-git folder-games folder-docker folder-dropbox folder-templates folder-open user-trash user-trash-full"
FILES = ("text-plain application-pdf image-png application-zip audio-x-generic video-x-generic "
         "x-office-spreadsheet application-x-shellscript")
DEVICES = "computer computer-laptop drive-harddisk camera-photo printer phone input-gaming audio-headphones"


def font(style, size):
    path = subprocess.run(["fc-match", "-f", "%{file}", f"Noto Sans:style={style}"],
                          capture_output=True, text=True, check=True).stdout
    return ImageFont.truetype(path, size)


def icon(rel, size):
    path = os.path.join(PROJECT, "dist", THEME, "48x48", rel + ".svg")
    png = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), path],
                         capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")


def gradient(size, colors, vertical=False):
    """Linear gradient through any number of colors."""
    steps = Image.new("RGBA", (len(colors), 1))
    steps.putdata([tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for c in colors])
    length = size[1] if vertical else size[0]
    # stretch only the span between the first and last color centers
    strip = steps.resize((length, 1), Image.BILINEAR, box=(.5, 0, len(colors) - .5, 1))
    if vertical:
        strip = strip.transpose(Image.ROTATE_270)
    return strip.resize(size)


def canvas(height):
    return gradient((WIDTH, height), (BACKGROUND_END, BACKGROUND, BACKGROUND), vertical=True)


def title(img, y, size):
    """Theme name filled with the palette gradient, centered."""
    face = font("Bold", size)
    left, top, right, bottom = face.getbbox(TITLE)
    if right - left > WIDTH - 240:  # long names shrink to keep side margins
        face = font("Bold", size * (WIDTH - 240) // (right - left))
        left, top, right, bottom = face.getbbox(TITLE)
    mask = Image.new("L", (right - left, bottom - top))
    ImageDraw.Draw(mask).text((-left, -top), TITLE, font=face, fill=255)
    img.paste(gradient(mask.size, TITLE_GRADIENT), ((WIDTH - mask.width) // 2, y), mask)
    return y + mask.height


def text(img, y, content, size, color, style="Light"):
    ImageDraw.Draw(img).text((WIDTH / 2, y), content, font=font(style, size), fill=color, anchor="mm")


def row(img, y, names, category, size, step):
    names = names.split()
    x = (WIDTH - (len(names) - 1) * step - size) // 2
    for i, name in enumerate(names):
        img.alpha_composite(icon(f"{category}/{name}", size), (x + i * step, y))


def overview():
    img = canvas(1560)
    bottom = title(img, 80, 130)
    text(img, bottom + 50, "icon theme", 52, MUTED)
    y = 340
    for names in APPS:
        row(img, y, names, "apps", 112, 180)
        y += 170
    ImageDraw.Draw(img).line((150, y + 10, WIDTH - 150, y + 10), fill=LINE, width=2)
    y += 60
    for names, category in ((PLACES, "places"), (MORE_PLACES, "places"), (FILES, "mimetypes"), (DEVICES, "devices")):
        row(img, y, names, category, 112, 180)
        y += 160
    return img


def cover():
    img = canvas(900)
    bottom = title(img, 110, 190)
    text(img, bottom + 62, "icon theme  ·  dark & light", 46, MUTED)
    # a large folder in the middle, with applications fanning out to both sides
    base = 650
    for rel, size, center in (("places/folder", 300, 800),
                              ("apps/firefox", 176, 525), ("apps/code", 176, 1075),
                              ("apps/thunderbird", 136, 342), ("apps/spotify", 136, 1258),
                              ("apps/velocitty", 104, 195), ("apps/steam", 104, 1405)):
        img.alpha_composite(icon(rel, size), (center - size // 2, base - size // 2))
    draw = ImageDraw.Draw(img)
    x = WIDTH // 2 - len(SWATCHES) * 46 // 2
    for i, color in enumerate(SWATCHES):
        draw.ellipse((x + i * 46 + 8, 836, x + i * 46 + 38, 866), fill=color)
    return img


if __name__ == "__main__":
    os.makedirs(os.path.join(PROJECT, "docs"), exist_ok=True)
    for name, image in (("cover", cover()), ("overview", overview())):
        image.convert("RGB").save(os.path.join(PROJECT, "docs", name + ".png"), optimize=True)
        print(f"docs/{name}.png {image.width}x{image.height}")
