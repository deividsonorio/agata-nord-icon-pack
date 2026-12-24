"""Nord palette and color conversion (in the perceptual OKLab space)."""
import math
import re

# neutrals, darkest to lightest (#7B88A1 fills the gap between nord3 and nord4)
NEUTRALS = ["#2E3440", "#3B4252", "#434C5E", "#4C566A", "#7B88A1", "#AEB7C8",
            "#D8DEE9", "#E5E9F0", "#ECEFF4"]
ACCENTS = ["#8FBCBB", "#88C0D0", "#81A1C1", "#5E81AC",
           "#BF616A", "#D08770", "#EBCB8B", "#A3BE8C", "#B48EAD"]


def oklab(hex_):
    h = hex_.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = [(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
               for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]
    l = (.4122214708 * r + .5363325363 * g + .0514459929 * b) ** (1 / 3)
    m = (.2119034982 * r + .6806995451 * g + .1073969566 * b) ** (1 / 3)
    s = (.0883024619 * r + .2817188376 * g + .6299787005 * b) ** (1 / 3)
    return (.2104542553 * l + .7936177850 * m - .0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + .4505937099 * s,
            .0259040371 * l + .7827717662 * m - .8086757660 * s)


def to_hex(L, a, b):
    l = (L + .3963377774 * a + .2158037573 * b) ** 3
    m = (L - .1055613458 * a - .0638541728 * b) ** 3
    s = (L - .0894841775 * a - 1.2914855480 * b) ** 3
    rgb = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s,
           -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s,
           -.0041960863 * l - .7034186147 * m + 1.7076147010 * s)
    out = ""
    for c in rgb:
        c = min(1, max(0, c))
        c = 12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055
        out += f"{round(c * 255):02X}"
    return "#" + out


def nord(hex_):
    """Converts any color, preserving the light/dark relationship."""
    L, a, b = oklab(hex_)
    chroma = math.hypot(a, b)
    if chroma < .045:
        stops = [(oklab(n)[0], n) for n in NEUTRALS]
        if L <= stops[0][0]:
            return stops[0][1]
        for (l0, c0), (l1, c1) in zip(stops, stops[1:]):
            if L <= l1:
                t = (L - l0) / (l1 - l0)
                x, y = oklab(c0), oklab(c1)
                return to_hex(*(x[i] + (y[i] - x[i]) * t for i in range(3)))
        return stops[-1][1]
    hue = math.atan2(b, a)

    def dist(c):
        _, ca, cb = oklab(c)
        d = abs(math.atan2(cb, ca) - hue)
        return min(d, 2 * math.pi - d)

    target = min(ACCENTS, key=dist)
    tl, ta, tb = oklab(target)
    # stay close to the target lightness without flattening the shading
    return to_hex(min(.93, max(.3, tl + (L - .65) * .6)), ta, tb)


HEX = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])")


def recolor(svg):
    # only replace colors in attributes/CSS, never url(#id) references
    return re.sub(r"((?:fill|stroke|stop-color|color)\s*[:=]\s*[\"']?\s*)(" + HEX.pattern + ")",
                  lambda m: m[1] + nord(m[2]), svg)
