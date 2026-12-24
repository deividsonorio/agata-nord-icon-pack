"""Agata Nord drawings (folders, file types, devices and applications)."""
import functools
import io
import math
import re
import os
import subprocess
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops, ImageFilter, ImageOps

from nord import HEX, nord, oklab, recolor

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")

SRC = ""  # Papirus folder, set by build.py


def doc(body, defs=""):
    return (f'<svg xmlns="{SVG}" xmlns:xlink="http://www.w3.org/1999/xlink" width="48" height="48" '
            f'viewBox="0 0 48 48"><defs>{defs}</defs>{body}</svg>\n')


def grad(id_, c0, c1):
    return (f'<linearGradient id="{id_}" x1="4" y1="6" x2="44" y2="42" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></linearGradient>')


def load(rel):
    return ET.parse(os.path.join(SRC, "48x48", rel + ".svg")).getroot()


def xml(el):
    return ET.tostring(el, encoding="unicode").replace(f' xmlns="{SVG}"', "")


def style_of(el):
    d = dict(el.attrib)
    for part in el.get("style", "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            d[k.strip()] = v.strip()
    return d


# ---------------------------------------------------------------- folders
def folder(file, small=False):
    """file: icon name, e.g. folder-deeporange-music"""
    if file == "user-deeporange-desktop":
        return doc(
            '<rect fill="#2E3440" opacity=".22" x="4" y="7" width="40" height="36" rx="5"/>'
            '<rect fill="url(#front)" x="4" y="6" width="40" height="36" rx="5"/>'
            '<path fill="#2E3440" opacity=".65" d="M4 11a5 5 0 0 1 5-5h30a5 5 0 0 1 5 5v1H4z"/>'
            '<rect fill="#ECEFF4" x="13" y="33" width="22" height="6" rx="3"/>',
            grad("front", "#8FBCBB", "#5E81AC"))
    glyph = "".join(x for x in (xml(e) for e in load("places/" + file)) if "#522413" in x)
    glyph = glyph.replace("#522413", "#2E3440")
    top = 22 if file.endswith("-open") else 17
    defs = grad("front", "#8FBCBB", "#5E81AC") + grad("back", "#6E9C9E", "#4C6A91")
    if small:
        body = (
            '<path fill="url(#back)" d="M2 9a4 4 0 0 1 4-4h11c3 0 4 5 7 5h18a4 4 0 0 1 4 4v25a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4z"/>'
            '<rect fill="#ECEFF4" x="6" y="12" width="36" height="14" rx="2"/>'
            f'<rect fill="url(#front)" x="2" y="{top}" width="44" height="{43 - top}" rx="4"/>')
        if glyph:
            body += f'<g opacity=".8" transform="translate(24 30) scale(1.3) translate(-24 -28)">{glyph}</g>'
        return doc(body, defs)
    body = (
        '<path fill="#2E3440" opacity=".22" d="M4 12a5 5 0 0 1 5-5h9c3 0 4 4 7 4h14a5 5 0 0 1 5 5v22a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/>'
        '<path fill="url(#back)" d="M4 11a5 5 0 0 1 5-5h9c3 0 4 4 7 4h14a5 5 0 0 1 5 5v22a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/>'
        '<rect fill="#ECEFF4" x="7" y="13" width="34" height="14" rx="3"/>'
        f'<rect fill="url(#front)" x="4" y="{top}" width="40" height="{42 - top}" rx="5"/>'
        f'<path fill="none" stroke="#ECEFF4" stroke-opacity=".35" d="M4.5 {top + 5}a4.5 4.5 0 0 1 4.5-4.5h30a4.5 4.5 0 0 1 4.5 4.5"/>'
    )
    if glyph:
        body += f'<g opacity=".65" transform="translate(0 1.5)">{glyph}</g>'
    return doc(body, defs)


# ---------------------------------------------------------------- file types
def mimetype(path):
    """Replaces the Papirus sheet with the new one and keeps the symbol. None if it is not a page."""
    root = ET.parse(path).getroot()
    defs, shapes, _ = split(root)
    paper_color, glyph = None, []
    for e in shapes:
        box = bbox(e, defs)
        if not box:
            continue
        x0, y0, x1, y1 = box
        w, h = x1 - x0, y1 - y0
        st = style_of(e)
        if not opaque(st) and w >= 28:
            continue  # page shadow or highlight
        if paper_color is None and opaque(st) and 30 <= w <= 34 and 38 <= h <= 42:
            paper_color = color_of(st, root)
            if paper_color is None:
                return None
            continue
        if x0 >= 27 and y0 <= 6 and y1 <= 18:
            continue  # folded corner
        glyph.append(xml(e))
    if paper_color is None:
        return None
    paper = nord(paper_color)
    light = oklab(paper)[0] > .78
    if light:
        paper = "#E5E9F0"
    ink = "#4C566A" if light else "#ECEFF4"
    glyph = recolor("".join(glyph))
    for c in ("#2E3440", "#ECEFF4", "#E5E9F0"):
        glyph = glyph.replace(c, ink)
    body = (
        '<path fill="#2E3440" opacity=".22" d="M8 17C8 8 10 5 19 5h11l10 10v20c0 9-3 10-12 10h-8c-9 0-12-1-12-10z"/>'
        f'<path fill="{paper}" d="M8 16C8 7 10 4 19 4h11l10 10v20c0 9-3 10-12 10h-8c-9 0-12-1-12-10z"/>'
        '<path fill="#2E3440" opacity=".18" d="M30 5v7a3 3 0 0 0 3 3h7z"/>'
        f'<path fill="{"#AEB7C8" if light else "#ECEFF4"}" opacity="{1 if light else .55}" d="M30 4v7a3 3 0 0 0 3 3h7z"/>'
        f'<g fill="{ink}">{glyph}</g>'
    )
    if light:
        body += ('<path fill="none" stroke="#4C566A" stroke-opacity=".35" d="M8.5 16C8.5 7.5 10.5 4.5 19 4.5h10.8'
                 'l9.7 9.7V34c0 8.5-2.5 9.5-11.5 9.5h-8c-9 0-11.5-1-11.5-9.5z"/>')
    return doc(body, recolor(defs))


SHADE = 'fill="#2E3440" opacity=".25"'


# -------------------------------------------------------------- applications
def render(svg, size):
    png = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size)],
                         input=svg.encode(), capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")


DEF_TAGS = ("}defs", "}linearGradient", "}radialGradient", "}style", "}clipPath", "}mask", "}filter")


def split(root):
    """(definitions, drawn shapes, scale factor to 48)"""
    defs, shapes = [], []

    def walk(el):
        for e in el:
            if not isinstance(e.tag, str) or not e.tag.startswith("{" + SVG):
                continue  # editor metadata
            if e.tag.endswith(DEF_TAGS):
                defs.append(xml(e))
            elif e.tag.endswith(("}metadata", "}title", "}desc")):
                continue
            elif e.tag.endswith("}g") and set(e.attrib) <= {"id"}:
                walk(e)
            else:
                shapes.append(e)

    walk(root)
    vb = root.get("viewBox")
    size = float(vb.split()[2]) if vb else float(re.sub("[a-z%]", "", root.get("width", "48")))
    return "".join(defs), shapes, 48 / size


def bbox(e, defs, k=1):
    body = xml(e) if k == 1 else f'<g transform="scale({k})">{xml(e)}</g>'
    return render(doc(body, defs), 48).getchannel("A").point(lambda a: 255 if a > 5 else 0).getbbox()


def opaque(st):
    return float(st.get("opacity", 1)) * float(st.get("fill-opacity", 1)) > .9


def color_of(st, root):
    """Solid fill color; for gradients, the first stop."""
    fill = st.get("fill", "#000000")
    if re.fullmatch(HEX, fill):
        return fill
    m = re.match(r"url\(#([^)]+)\)", fill)
    seen = set()
    while m and m[1] not in seen:
        seen.add(m[1])
        g = next((e for e in root.iter() if e.get("id") == m[1]), None)
        if g is None:
            break
        for stop in g:
            c = style_of(stop).get("stop-color", "")
            if re.fullmatch(HEX, c):
                return c
        href = g.get("{http://www.w3.org/1999/xlink}href", g.get("href", ""))
        m = re.match(r"#(.+)", href)
    return None


def is_plate(e, defs, box, k):
    """A real background is large, filled and symmetric (square, circle...)."""
    body = f'<g transform="scale({k})">{xml(e)}</g>'
    a = render(doc(body, defs), 48).getchannel("A").crop(box).point(lambda v: 255 if v > 128 else 0)
    area = a.width * a.height
    if a.histogram()[255] / area <= .72:
        return False
    return all(ImageChops.difference(a, f(a)).histogram()[255] / area < .05
               for f in (ImageOps.mirror, ImageOps.flip))


LIGHT_PLATE, DARK_PLATE = "#E5E9F0", "#3B4252"


@functools.lru_cache(maxsize=None)
def lab(rgb):
    return oklab("#%02x%02x%02x" % rgb)


def pixels(img):
    # get_flattened_data only exists in recent Pillow
    return getattr(img, "get_flattened_data", None) or img.getdata


def edge_colors(svg):
    """Colors of the logo outline, which is what has to stand out from the plate."""
    img = render(svg, 96)
    for limit in (200, 60):  # the second pass is for translucent logos
        mask = img.getchannel("A").point(lambda v: 255 if v > limit else 0)
        edge = ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(5)))
        colors = [lab(px[:3]) for px, e in zip(pixels(img)(), pixels(edge)()) if e]
        if colors:
            return colors
    return []


def lost(colors, plate, near):
    """Share of the outline that blends into the plate (0 = full contrast)."""
    base = oklab(plate)
    return sum(math.dist(c, base) < near for c in colors) / max(1, len(colors))


def pick_plate(colors, preferred, near):
    """Keeps the preferred plate unless another gives much better contrast."""
    current = lost(colors, preferred, near)
    best = min((LIGHT_PLATE, DARK_PLATE), key=lambda plate: lost(colors, plate, near))
    if current > .3 and lost(colors, best, near) < current - .2:
        return best
    return preferred


SQUIRCLE = "m91 12h74c72 0 85 15 85 87v56c0 70-13 85-85 85h-74c-72 0-85-15-85-85v-56c0-72 13-87 85-87z"


def app(path):
    """Uniform plate + Papirus logo. If the icon already has a background (square,
    circle...), it is removed and its color moves to the plate."""
    root = ET.parse(path).getroot()
    defs, shapes, k = split(root)

    info = []
    for e in shapes:
        box = bbox(e, defs, k)
        st = style_of(e)
        big = bool(box) and box[2] - box[0] >= 36 and box[3] - box[1] >= 34
        info.append((e, st, opaque(st), big, box))

    bg = base = None
    for i, (e, st, solid, big, box) in enumerate(info):
        if big and solid and st.get("fill", "none") != "none":
            color = color_of(st, root)
            if color and is_plate(e, defs, box, k):
                bg, base = i, nord(color)
            break

    rest = info
    if bg is not None:
        rest = [x for i, x in enumerate(info)
                if i != bg and not (not x[2] and x[4] and x[4][2] - x[4][0] >= 36)]
        if not any(x[2] for x in rest):  # no logo left
            bg, rest = None, info
    scale = 1.0 if bg is not None else .8
    if bg is None:
        base = LIGHT_PLATE

    glyph = recolor("".join(xml(x[0]) for x in rest))
    if bg is not None:  # ensure contrast between logo and plate
        base_l = oklab(base)[0]
        ink = "#ECEFF4" if base_l < .75 else "#2E3440"
        for x in rest:
            f = x[1].get("fill", "")
            if x[2] and re.fullmatch(HEX, f) and abs(oklab(nord(f))[0] - base_l) < .13:
                glyph = glyph.replace(nord(f), ink)

    place = f"translate(24 24) scale({scale}) translate(-24 -24) scale({k})"
    # a colored plate is the app's identity: change it only if the logo vanishes into it
    base = pick_plate(edge_colors(doc(f'<g transform="{place}">{glyph}</g>', recolor(defs))), base,
                      .2 if bg is None else .13)

    # same squircle plate as the Gruvbox Plus applications
    body = (
        f'<path transform="scale(.1875)" fill="{base}" d="{SQUIRCLE}"/>'
        f'<g transform="{place}">{glyph}</g>'
        f'<path transform="scale(.1875)" fill="url(#agata-shine)" d="{SQUIRCLE}"/>'
        f'<path transform="scale(.1875)" fill="none" stroke="#ECEFF4" stroke-opacity=".2" stroke-width="4" d="{SQUIRCLE}"/>'
    )
    shine = ('<linearGradient id="agata-shine" x1="0" y1="0" x2="0" y2="1">'
             '<stop offset="0" stop-color="#ECEFF4" stop-opacity=".12"/>'
             '<stop offset=".4" stop-color="#ECEFF4" stop-opacity="0"/>'
             '<stop offset="1" stop-color="#2E3440" stop-opacity=".2"/></linearGradient>')
    return doc(body, recolor(defs) + shine)
