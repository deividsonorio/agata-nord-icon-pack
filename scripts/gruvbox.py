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
    for name, a, b in (("front", "#8FBCBB", "#5E81AC"), ("back", "#6E9C9E", "#4C6A91")))


def folder(svg):
    """Gruvbox folder with the Agata Nord gradient instead of the flat color."""
    if 'class="ColorScheme-Highlight"' not in svg:
        return recolor(svg)

    def paint(m):
        tag = m[0].replace(' class="ColorScheme-Highlight"', "").replace(' fill="currentColor"', "")
        part = "back" if re.search(r'\sd="m53\.047 21', tag) else "front"
        return tag.replace("<" + m[1], f'<{m[1]} fill="url(#agata-{part})"', 1)

    svg = re.sub(r'<(path|rect|circle)\b[^>]*class="ColorScheme-Highlight"[^>]*>', paint, svg)
    svg = re.sub(r"(<svg\b[^>]*>)", lambda m: m[1] + "<defs>" + GRADIENTS + "</defs>", svg, count=1)
    return recolor(svg)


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
