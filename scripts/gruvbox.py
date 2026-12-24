"""Converts Gruvbox Plus icons to the Nord palette."""
import os
import re

from nord import HEX, nord

# main Gruvbox colors -> Nord (the others go through the automatic conversion)
TABLE = {
    # neutrals
    "#1d2021": "#2E3440", "#282828": "#2E3440", "#32302f": "#353C4A", "#3c3836": "#3B4252",
    "#504945": "#434C5E", "#665c54": "#4C566A", "#7c6f64": "#616E88", "#928374": "#7B88A1",
    "#a89984": "#AEB7C8", "#bdae93": "#C2C9D6", "#d5c4a1": "#D8DEE9", "#ebdbb2": "#ECEFF4",
    "#fbf1c7": "#ECEFF4", "#f9f5d7": "#ECEFF4",
    # red, orange, yellow
    "#9d0006": "#99474F", "#cc241d": "#A8545C", "#fb4934": "#BF616A",
    "#af3a03": "#A9634F", "#d65d0e": "#BB745F", "#fe8019": "#D08770",
    "#b57614": "#C2A064", "#d79921": "#DAB775", "#fabd2f": "#EBCB8B",
    # greens
    "#79740e": "#728A5F", "#98971a": "#8CA877", "#b8bb26": "#A3BE8C",
    "#427b58": "#6B8A68", "#689d6a": "#8CA877", "#8ec07c": "#A3BE8C",
    # blues and purples
    "#076678": "#4C6A91", "#458588": "#5E81AC", "#83a598": "#81A1C1",
    "#8f3f71": "#8E6A89", "#b16286": "#A37E9D", "#d3869b": "#B48EAD",
}


def recolor(svg):
    return re.sub(r"((?:fill|stroke|stop-color|color)\s*[:=]\s*[\"']?\s*)(" + HEX.pattern + ")",
                  lambda m: m[1] + TABLE.get(m[2].lower(), nord(m[2])), svg)


GRADIENTS = "".join(
    f'<linearGradient id="agata-{name}" x1="13" y1="21" x2="243" y2="235" gradientUnits="userSpaceOnUse">'
    f'<stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
    for name, a, b in (("front", "#8FBCBB", "#5E81AC"), ("back", "#5C888C", "#405A7E")))


# Folder silhouette with the soft corners of the app squircle (256px grid)
BACK = ("M13 86c0-50 15-65 70-65h14c9 0 12 1 17 6l10 10h49c55 0 70 15 70 65v68c0 50-15 65-70 65"
        "H83c-55 0-70-15-70-65z")
FRONT = ("M13 146c0-46 15-60 70-60h24l17-15h49c55 0 70 15 70 60v24c0 50-15 65-70 65H83c-55 0-70-15-70-65z")
FRONT_OPEN = ("M13 164c0-41 15-50 70-50h24l17-15h49c55 0 70 15 70 55v1c0 65-15 81-70 81"
              "H83c-55 0-70-15-70-65z")
# same corners for the other tall shapes (pages, trash can) and for the desktop
PAGE_CLIP = "M100 15h56c48 0 60 12 60 60v106c0 48-12 60-60 60h-56c-48 0-60-12-60-60V75c0-48 12-60 60-60z"
DESKTOP = "M83 36h90c55 0 70 15 70 60v64c0 45-15 60-70 60H83c-55 0-70-15-70-60V96c0-45 15-60 70-60z"

SHINE = ('<linearGradient id="agata-gloss" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#ECEFF4" stop-opacity=".12"/>'
         '<stop offset=".45" stop-color="#ECEFF4" stop-opacity="0"/>'
         '<stop offset="1" stop-color="#2E3440" stop-opacity=".18"/></linearGradient>')


def add_defs(svg, defs):
    return re.sub(r"(<svg\b[^>]*>)", lambda m: m[1] + "<defs>" + defs + "</defs>", svg, count=1)


def layer(d, fill="url(#agata-front)"):
    return (f'<path fill="{fill}" d="{d}"/><path fill="url(#agata-gloss)" d="{d}"/>'
            f'<path fill="none" stroke="#ECEFF4" stroke-opacity=".18" stroke-width="3" d="{d}"/>')


def clip(svg, shape):
    """Clips the whole drawing to a shape with soft corners."""
    svg = re.sub(r"(<svg\b[^>]*>)",
                 lambda m: f'{m[1]}<clipPath id="agata-clip"><path d="{shape}"/></clipPath>'
                           '<g clip-path="url(#agata-clip)">', svg, count=1)
    return svg.replace("</svg>", "</g></svg>")


def page(svg):
    """File type sheets get the soft corners; other shapes are left alone."""
    if not re.search(r'd="m5[67][\d.]* 1[45][\d.]*c-9\.9393', svg):
        return recolor(svg)
    return recolor(clip(svg, PAGE_CLIP))


def desktop(svg):
    squares = "".join(f'<rect x="{x}" y="182" width="20" height="20" rx="7"/>' for x in (58, 88, 118, 148, 178))
    body = (layer(DESKTOP) +
            '<path fill="#2E3440" opacity=".35" d="M14 80c6-32 26-44 69-44h90c43 0 63 12 69 44z"/>'
            f'<g fill="#2E3440" opacity=".4">{squares}</g>')
    out = f'<svg width="256" height="256" xmlns="http://www.w3.org/2000/svg">{body}</svg>'
    return recolor(add_defs(out, GRADIENTS + SHINE))


def folder(svg):
    """Gruvbox folder with the Agata Nord gradient and a squircle silhouette."""
    if 'class="ColorScheme-Highlight"' not in svg:
        return recolor(svg)
    if re.search(r'\sd="m16\.83[34] 39\.881', svg):
        return desktop(svg)

    if re.search(r'\sd="m177\.08 15', svg):  # trash can
        svg = clip(svg, PAGE_CLIP)

    elif re.search(r'\sd="m53\.047 21', svg):
        # swap the original frame for the squircle one and keep the symbol
        front = FRONT_OPEN if re.search(r'\sd="m53 99c', svg) else FRONT
        svg = re.sub(r'<path\b[^>]*\sd="(?:m53 71c|m13\.004 196|m53\.047 21c|m53 99c)[^>]*/>', "", svg)
        paper = re.search(r'<path d="m42\.518 58\.151[^>]*/>', svg)
        frame = layer(BACK, "url(#agata-back)")
        if paper:
            svg = svg.replace(paper[0], "")
            frame += paper[0]
        frame += layer(front)
        if "</defs>" in svg:
            svg = svg.replace("</defs>", "</defs>" + frame, 1)
        else:
            svg = re.sub(r"(<svg\b[^>]*>)", lambda m: m[1] + frame, svg, count=1)

    def paint(m):
        tag = m[0].replace(' class="ColorScheme-Highlight"', "").replace(' fill="currentColor"', "")
        return tag.replace("<" + m[1], f'<{m[1]} fill="url(#agata-front)"', 1)

    svg = re.sub(r'<(path|rect|circle)\b[^>]*class="ColorScheme-Highlight"[^>]*>', paint, svg)
    return recolor(add_defs(svg, GRADIENTS + SHINE))


def composed_folder(template, glyph48):
    """Plain Gruvbox folder + Papirus symbol (48px grid)."""
    mark = f'<g transform="scale({256 / 48})" opacity=".5">{glyph48}</g>'
    return folder(template).replace("</svg>", mark + "</svg>")


def read(root, rel):
    """Reads an SVG from the theme, following aliases. An empty or missing file is an OSError."""
    path = os.path.join(root, rel)
    with open(path, encoding="utf-8", errors="replace") as fh:
        svg = fh.read()
    if not svg.strip():
        raise OSError(f"empty SVG: {path}")
    return svg
