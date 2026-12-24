"""Overlays the Gruvbox Plus icons (in Nord) on the themes generated from Papirus.

Gruvbox uses <category>/<size>; the themes use <size>/<category>.
"""
import collections
import os
import re

import design
import gruvbox

COLOR_CATS = ("apps", "places", "mimetypes", "devices")
MONO_CATS = ("actions", "animations", "emblems", "emotes", "panel", "status")
ALL_CATS = COLOR_CATS + MONO_CATS
NEMO = ("nemo", "system-file-manager", "org.nemo.Nemo")

# Linux Mint apps that neither source theme has yet: reuse an equivalent icon
MINT_APPS = {
    "superlight": "org.gnome.SystemMonitor",
    "clockenstein-clocks": "org.gnome.clocks",
    "clockenstein-calendar": "org.gnome.Calendar",
    "xepub": "com.github.johnfactotum.Foliate",
    "unfold": "org.gnome.FileRoller",
    "mintsysadm-users": "system-users",
    "mintsysadm-settings-user": "preferences-desktop-user",
}


def materialize(theme, rel):
    """Makes theme/rel a real folder, so nothing is written through a link into another theme.
    Existing entries remain reachable through links."""
    path = theme
    for part in rel.split("/"):
        path = os.path.join(path, part)
        if os.path.islink(path):
            target = os.path.realpath(path)
            os.remove(path)
            os.mkdir(path)
            for entry in os.listdir(target) if os.path.isdir(target) else []:
                os.symlink(os.path.relpath(os.path.join(target, entry), os.path.realpath(path)),
                           os.path.join(path, entry))
        elif not os.path.isdir(path):
            os.mkdir(path)
    return path


def put(path, text=None, link=None):
    if os.path.lexists(path):
        os.remove(path)
    if link is None:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        os.symlink(link, path)


class Source:
    """One of the themes in the Gruvbox Plus repository."""

    def __init__(self, root):
        self.root = root

    def names(self, rel):
        path = os.path.join(self.root, rel)
        return sorted(f for f in os.listdir(path) if f.endswith(".svg")) if os.path.isdir(path) else []

    def copy(self, rel, dst, convert):
        """Converts folder rel into dst, keeping aliases as links. Returns the names."""
        here = os.path.realpath(os.path.join(self.root, rel))
        reals, aliases = [], []
        for name in self.names(rel):
            target = os.path.realpath(os.path.join(here, name))
            same = os.path.dirname(target) == here and os.path.basename(target) != name
            (aliases if same else reals).append((name, os.path.basename(target)))
        done = set()
        for name, _ in reals:
            try:
                put(os.path.join(dst, name), convert(gruvbox.read(self.root, f"{rel}/{name}")))
                done.add(name)
            except OSError:  # broken link with no replacement
                pass
        for name, target in aliases:
            if target in done:
                put(os.path.join(dst, name), link=target)
                done.add(name)
        return done


def nemo_blue(svg):
    """The Gruvbox Nemo icon is a green folder; give it the folder blue."""
    for old, new in (('fill="#689d6a" style', 'fill="#4C6A91" style'),
                     ('stop-color="#689d6a"', 'stop-color="#5E81AC"'),
                     ('stop-color="#8ec07c"', 'stop-color="#8FBCBB"')):
        svg = svg.replace(old, new)
    return gruvbox.recolor(svg)


def velocitty(dark_src):
    """Mint's terminal: the theme's terminal icon with a blue prompt."""
    svg = gruvbox.recolor(gruvbox.read(dark_src.root, "apps/scalable/terminal.svg"))
    prompt = 'fill="#ECEFF4" stroke-width="3.78"'
    if prompt not in svg:
        raise ValueError("terminal.svg changed upstream: prompt not found")
    return svg.replace(prompt, 'fill="#88C0D0" stroke-width="3.78"')


def color_icons(base, dark_src):
    """Colored drawings: one in 48x48, the other sizes link to it."""
    done = {}
    for cat in COLOR_CATS:
        dst = materialize(base, f"48x48/{cat}")
        convert = {"places": gruvbox.folder, "mimetypes": gruvbox.page}.get(cat, gruvbox.recolor)
        done[cat] = dark_src.copy(f"{cat}/scalable", dst, convert)

    apps = os.path.join(base, "48x48", "apps")
    nemo = nemo_blue(gruvbox.read(dark_src.root, "apps/scalable/file-manager-alt4.svg"))
    for name in NEMO:
        put(os.path.join(apps, name + ".svg"), nemo)
        done["apps"].add(name + ".svg")

    put(os.path.join(apps, "velocitty.svg"), velocitty(dark_src))
    done["apps"].add("velocitty.svg")
    for name, target in MINT_APPS.items():
        if not os.path.exists(os.path.join(apps, target + ".svg")):
            raise ValueError(f"no icon named {target} for {name}")
        put(os.path.join(apps, name + ".svg"), link=target + ".svg")
        done["apps"].add(name + ".svg")

    # Gruvbox folder colors (folder-blue, folder-red...) become the Agata folder
    places = os.path.join(base, "48x48", "places")
    colors = os.listdir(os.path.join(dark_src.root, "..", "folders"))
    pattern = re.compile(r"(folder|user)-(" + "|".join(colors) + r")(?=[-.])(.*)")
    for name in list(done["places"]):
        m = pattern.fullmatch(name)
        if m and m[2] != "plasma" and f"{m[1]}-plasma{m[3]}" in done["places"]:
            put(os.path.join(places, name), link=f"{m[1]}-plasma{m[3]}")
    return done


def papirus_folders(base, papirus, dark_src, done):
    """Folders that only Papirus has adopt the Gruvbox shape."""
    places = os.path.join(base, "48x48", "places")
    design.SRC = papirus
    templates = {s: gruvbox.read(dark_src.root, f"places/scalable/folder-plasma{s}.svg") for s in ("", "-open")}
    for file in sorted(os.listdir(os.path.join(papirus, "48x48", "places"))):
        m = re.fullmatch(r"(folder|user)-deeporange(.*)\.svg", file)
        if not m:
            continue
        twin = f"{m[1]}-plasma{m[2]}.svg"
        if twin in done["places"]:
            put(os.path.join(places, file), link=twin)
        else:
            glyph = "".join(x for x in (design.xml(e) for e in design.load("places/" + file[:-4]))
                            if "#522413" in x).replace("#522413", "#2E3440")
            kind = "-open" if file.endswith("-open.svg") else ""
            put(os.path.join(places, file), gruvbox.composed_folder(templates[kind], glyph))


def size_links(theme, done):
    """Links every size to the 48px drawing (small ones included, so the panel does not turn
    monochrome)."""
    for size_dir in sorted(os.listdir(theme)):
        m = re.fullmatch(r"(\d+)x\d+", size_dir)
        if not m or size_dir == "48x48" or os.path.islink(os.path.join(theme, size_dir)):
            continue
        px = int(m[1])
        for cat, names in done.items():
            path = os.path.join(theme, size_dir, cat)
            if os.path.islink(path) or (not os.path.isdir(path) and px not in (16, 22, 24, 32, 64)):
                continue
            os.makedirs(path, exist_ok=True)
            for name in names:
                dst = os.path.join(path, name)
                # new names only in the usual sizes; elsewhere only replace existing ones
                if os.path.lexists(dst) or px in (16, 22, 24, 32, 64):
                    put(dst, link=f"../../48x48/{cat}/{name}")


def mono_icons(theme, src):
    """Actions, panel, status... and the symbolic icons."""
    for cat in MONO_CATS:
        for px in (16, 22, 24, 32, 48):
            if src.names(f"{cat}/{px}"):
                src.copy(f"{cat}/{px}", materialize(theme, f"{px}x{px}/{cat}"), gruvbox.recolor)
    for cat in ALL_CATS:
        if not src.names(f"{cat}/symbolic"):
            continue
        names = src.copy(f"{cat}/symbolic", materialize(theme, f"16x16/symbolic/{cat}"), gruvbox.recolor)
        for px in (22, 24, 32):
            other = f"{px}x{px}/symbolic/{cat}"
            existing = [n for n in names if os.path.lexists(os.path.join(theme, other, n))]
            if existing:
                path = materialize(theme, other)
                for name in existing:
                    put(os.path.join(path, name), link=f"../../../16x16/symbolic/{cat}/{name}")


def check_index(theme):
    """Every icon folder must be listed in index.theme, otherwise GTK ignores it."""
    path = os.path.join(theme, "index.theme")
    with open(path, encoding="utf-8") as fh:
        index = fh.read()
    listed = set(re.findall(r"(?m)^\[([^\]]+)\]$", index))
    missing = []
    for size_dir in os.listdir(theme):
        if not re.fullmatch(r"\d+x\d+", size_dir):
            continue
        for cat in os.listdir(os.path.join(theme, size_dir)):
            rel = f"{size_dir}/{cat}"
            if cat != "symbolic" and rel not in listed and os.path.isdir(os.path.join(theme, rel)):
                missing.append(rel)
    if not missing:
        return
    index = re.sub(r"(?m)^(Directories=.*?),?$", lambda m: m[1] + "," + ",".join(missing), index, count=1)
    for rel in missing:
        size, cat = rel.split("/")
        px = size.split("x")[0]
        context = "Status" if cat == "panel" else cat.capitalize()
        index += f"\n[{rel}]\nContext={context}\nSize={px}\nType=Fixed\n"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(index)


def merge(out, papirus, repo):
    stats = collections.Counter()
    src = {kind: Source(os.path.join(repo, f"Gruvbox-Plus-{kind}")) for kind in ("Dark", "Light")}
    base, dark, light = (os.path.join(out, n) for n in ("Agata-Nord", "Agata-Nord-Dark", "Agata-Nord-Light"))

    done = color_icons(base, src["Dark"])
    papirus_folders(base, papirus, src["Dark"], done)
    # folders and devices stay colored at 16px too: a light monochrome icon vanishes when a
    # light window uses the dark theme. Includes the names only Papirus has.
    for cat in ("places", "devices"):
        done[cat] = set(os.listdir(os.path.join(base, "48x48", cat)))
    for theme in (base, dark, light):
        size_links(theme, done)
    for theme, kind in ((base, "Light"), (light, "Light"), (dark, "Dark")):
        mono_icons(theme, src[kind])
    for theme in (base, dark, light):
        check_index(theme)
    for cat, names in done.items():
        stats[cat] = len(names)
    print("from Gruvbox:", dict(stats))
