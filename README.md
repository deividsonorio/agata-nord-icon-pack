# Agata Nord

An icon theme in the [Nord](https://www.nordtheme.com) palette, based on
[Gruvbox Plus](https://github.com/SylEleuth/gruvbox-plus-icon-pack) and completed with
[Papirus](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme).

![Icon preview](docs/preview.png)

| Theme | Use it with |
|---|---|
| `Agata-Nord-Dark` | dark themes |
| `Agata-Nord-Light` | light themes |
| `Agata-Nord` | base theme; the other two depend on it |

## Install

Download `Agata-Nord.tar.xz` from the **Releases** page of this repository and extract it
from a terminal:

```bash
mkdir -p ~/.icons
tar -xJf Agata-Nord.tar.xz -C ~/.icons
```

Keep the three themes together. The package contains a large number of symbolic links, and
some graphical archive managers freeze while extracting it.

Then pick the theme in your system settings. On Cinnamon you can also run:

```bash
gsettings set org.cinnamon.desktop.interface icon-theme Agata-Nord-Dark
```

Only tested on Cinnamon.

## Build from source

This repository does not store the generated icons, only the scripts that create them.

Requirements: Python 3.12 or newer, Pillow, `rsvg-convert`, an internet connection and about
3 GB of free space. On Ubuntu, Mint and derivatives:

```bash
sudo apt install python3 python3-pil librsvg2-bin
```

```bash
python3 scripts/build.py
```

The script downloads Gruvbox Plus and Papirus from their official repositories into `cache/`,
generates the three themes in `dist/` and creates `Agata-Nord.tar.xz`. Nothing installed on
your system is used.

The source versions are pinned, so the output is reproducible. To update them, change the
commits in `scripts/sources.py`.

To check the result:

```bash
python3 scripts/check.py dist                                  # invalid SVGs and broken links
python3 scripts/preview_gtk.py "$PWD/dist" preview-gtk.png     # requires python3-gi
```

## Where to change things

| File | Contents |
|---|---|
| `scripts/gruvbox.py` | Gruvbox → Nord color table and folder gradient |
| `scripts/merge.py` | Gruvbox/Papirus priority, small sizes, Nemo |
| `scripts/design.py`, `scripts/devices.py` | icons that Gruvbox does not provide |
| `scripts/nord.py` | automatic color conversion |
| `scripts/build.py` | build, credits and package |

When releasing a new version, update `MODIFIED` in `scripts/build.py`: GPL-3.0 requires
modified versions to state the date of the changes.

## Credits and license

Copyright (C) 2026 deividsonorio. Distributed under the [GPL-3.0](LICENSE).

This is a modified work of:

- **Gruvbox Plus** by Sylwia Ptasinska, and the projects it builds upon
  ([list](credits/AUTHORS.gruvbox))
- **Papirus Icon Theme** by the Papirus Development Team ([list](credits/AUTHORS.papirus))

It also uses the **Nord** palette by Arctic Ice Studio and Sven Greb. The emotes are derived
from **Twemoji** (CC-BY 4.0).

Application logos are trademarks of their respective owners.
