"""Generates Agata-Nord, Agata-Nord-Dark and Agata-Nord-Light from Gruvbox Plus and,
for what it lacks, from Papirus.

usage: python3 scripts/build.py [output folder]     (default: dist/)

The source themes are downloaded from their official repositories into cache/ (see sources.py).
It also creates Agata-Nord.tar.xz next to the output folder.
"""
import collections
import os
import re
import shutil
import sys
import tarfile
from concurrent.futures import ProcessPoolExecutor

import design
import merge
import sources
from devices import DEVICES
from nord import recolor

THEMES = {"Papirus": ("Agata-Nord", "Agata Nord"),
          "Papirus-Dark": ("Agata-Nord-Dark", "Agata Nord Dark"),
          "Papirus-Light": ("Agata-Nord-Light", "Agata Nord Light")}
AUTHOR = "deividsonorio"
MODIFIED = "2026-12-24"  # date of the last change, required by GPL-3.0
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CREDITS = os.path.join(PROJECT, "credits")

NOTICE = f"""Agata Nord
==========

Copyright (C) 2026 {AUTHOR}
License: GPL-3.0 (see the LICENSE file)

MODIFICATION NOTICE
This theme is a modified version of Gruvbox Plus and the Papirus Icon Theme, changed by {AUTHOR}.
Last modified: {MODIFIED}.
- colors converted to the Nord palette
- Gruvbox Plus icons as the base, completed with Papirus icons
- folders with a new gradient
- colored icons at small sizes too

Credits
- Gruvbox Plus, Sylwia Ptasinska: https://github.com/SylEleuth/gruvbox-plus-icon-pack
- Papirus Icon Theme: https://github.com/PapirusDevelopmentTeam/papirus-icon-theme
- Nord palette, Arctic Ice Studio and Sven Greb: https://www.nordtheme.com
- Twemoji (emotes), Twitter, CC-BY 4.0: https://github.com/twitter/twemoji

Install
Extract the three folders into ~/.icons. The Dark and Light themes depend on Agata-Nord.
"""


def add_credits(out):
    with open(os.path.join(CREDITS, "AUTHORS.papirus"), encoding="utf-8") as fh:
        papirus = fh.read()
    with open(os.path.join(CREDITS, "AUTHORS.gruvbox"), encoding="utf-8") as fh:
        gruv = fh.read()
    write(os.path.join(out, "AUTHORS"),
          f"Agata Nord\n  {AUTHOR}\n\nOriginal works\n\n"
          f"== Gruvbox Plus ==\n{gruv}\n== Papirus ==\n{papirus}")
    write(os.path.join(out, "README.md"), NOTICE)
    shutil.copy(os.path.join(CREDITS, "LICENSE"), out)


def package():
    """A single .tar.xz with the three themes, preserving symbolic links."""
    def anonymous(info):  # keep the local user name out of the package
        info.uid = info.gid = 0
        info.uname = info.gname = "root"
        return info

    path = os.path.join(os.path.dirname(OUT), "Agata-Nord.tar.xz")
    with tarfile.open(path, "w:xz") as tar:
        for new, _ in THEMES.values():
            tar.add(os.path.join(OUT, new), arcname=new, filter=anonymous)
    print(f"package: {path} ({os.path.getsize(path) / 1e6:.0f} MB)")


COLOR_CATS = {"apps", "places", "mimetypes", "devices"}

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJECT, "dist"))


def setup():
    """Downloads the sources and sets the paths (worker processes receive these values)."""
    global SRC, BASE, GRUVBOX, VARIANT
    cache = os.path.join(PROJECT, "cache")
    SRC, GRUVBOX = sources.fetch("papirus", cache), sources.fetch("gruvbox", cache)
    BASE = os.path.join(SRC, "Papirus")
    design.SRC = BASE
    # Papirus folder color variants (folder-blue, folder-red...)
    colors = {m[1] for f in os.listdir(os.path.join(BASE, "48x48", "places"))
              if (m := re.fullmatch(r"folder-([a-z]+)-documents\.svg", f))}
    VARIANT = re.compile(r"(folder|user)-(" + "|".join(sorted(colors)) + r")(?=[-.])(.*)")


def init_worker(*values):
    global SRC, BASE, VARIANT
    SRC, BASE, VARIANT = values
    design.SRC = BASE


def link(target, dst):
    os.symlink(target, dst)
    return "link"


def write(dst, text):
    with open(dst, "w") as fh:
        fh.write(text)


def process(job):
    src, dst, rel = job
    folder_dir = os.path.dirname(src)
    with open(src, encoding="utf-8", errors="replace") as fh:
        svg = fh.read()
    if not svg.strip():
        print(f"warning: {rel}: empty in the source", file=sys.stderr)
    parts = rel.split("/")
    try:
        if len(parts) == 3 and parts[1] in COLOR_CATS:
            size, cat, file = parts
            name, px = file[:-4], int(size.split("x")[0])
            if cat == "places":
                if (m := VARIANT.fullmatch(file)) and m[2] != "deeporange":
                    other = f"{m[1]}-deeporange{m[3]}"
                    if os.path.exists(os.path.join(folder_dir, other)):
                        return link(other, dst)
                if "-deeporange" in name and ("#eb6637" in svg or "#e95420" in svg):
                    if os.path.exists(os.path.join(BASE, "48x48", cat, file)):
                        if px <= 24:
                            write(dst, design.folder(name, small=True))
                            return "folder"
                        if size != "48x48":
                            return link(f"../../48x48/{cat}/{file}", dst)
                        write(dst, design.folder(name))
                        return "folder"
            elif 'class="ColorScheme' not in svg:
                if size != "48x48" and os.path.exists(os.path.join(BASE, "48x48", cat, file)):
                    return link(f"../../48x48/{cat}/{file}", dst)
                if cat == "devices" and name in DEVICES:
                    write(dst, design.doc(DEVICES[name], design.grad("g", "#8FBCBB", "#5E81AC")))
                    return "device"
                if cat == "apps":
                    out = design.app(src)
                    design.ET.fromstring(out)
                    write(dst, out)
                    return "application"
                if cat == "mimetypes" and (out := design.mimetype(src)):
                    design.ET.fromstring(out)
                    write(dst, out)
                    return "file type"
    except Exception as err:  # one unusual SVG must not stop the whole build
        print(f"warning: {rel}: {type(err).__name__}: {err}", file=sys.stderr)
    write(dst, recolor(svg))
    return "recolored"


def rename(target):
    return "/".join(THEMES[p][0] if p in THEMES else p for p in target.split("/"))


def main():
    setup()
    jobs, stats = [], collections.Counter()
    for theme, (new, title) in THEMES.items():
        root, out = os.path.join(SRC, theme), os.path.join(OUT, new)
        if os.path.isdir(out):
            shutil.rmtree(out)
        for path, dirs, files in os.walk(root):
            rel_dir = os.path.relpath(path, root)
            os.makedirs(os.path.join(out, rel_dir), exist_ok=True)
            for name in dirs + files:
                src = os.path.join(path, name)
                rel = os.path.normpath(os.path.join(rel_dir, name))
                dst = os.path.join(out, rel)
                if os.path.islink(src):
                    stats[link(rename(os.readlink(src)), dst)] += 1
                elif name.endswith(".svg") and name in files:
                    jobs.append((src, dst, rel))
        with open(os.path.join(root, "index.theme")) as fh:
            index = fh.read()
        index = re.sub(r"(?m)^Name(\[[^]]*\])?=.*\n", "", index)
        index = re.sub(r"(?m)^Comment(\[[^]]*\])?=.*$",
                       f"Name={title}\nComment=Nord palette icons, derived from Gruvbox Plus and Papirus (GPL-3.0)",
                       index, count=1)
        write(os.path.join(out, "index.theme"), index)

    with ProcessPoolExecutor(initializer=init_worker, initargs=(SRC, BASE, VARIANT)) as pool:
        for kind in pool.map(process, jobs, chunksize=20):
            stats[kind] += 1
    print(dict(stats))
    merge.merge(OUT, BASE, GRUVBOX)
    for new, _ in THEMES.values():
        add_credits(os.path.join(OUT, new))
    package()


if __name__ == "__main__":
    main()
