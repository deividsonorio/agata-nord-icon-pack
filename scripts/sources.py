"""Downloads the source themes from their official repositories, at pinned versions.

To update, change the commit below and check the result.
"""
import os
import shutil
import tarfile
import tempfile
import urllib.request

SOURCES = {
    "papirus": ("PapirusDevelopmentTeam/papirus-icon-theme", "e37bfc3183379430e26bf46769c7e8cd715a8c10"),
    "gruvbox": ("SylEleuth/gruvbox-plus-icon-pack", "c4dbc8f5176e700bb9ace821be932b3c82802340"),
}


def fetch(name, cache):
    """Returns the repository folder, downloading it the first time."""
    repo, commit = SOURCES[name]
    target = os.path.join(cache, f"{name}-{commit[:12]}")
    if os.path.isdir(target):
        return target
    os.makedirs(cache, exist_ok=True)
    print(f"downloading {repo} ({commit[:12]})...", flush=True)
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        archive = os.path.join(tmp, "repo.tar.gz")
        urllib.request.urlretrieve(f"https://github.com/{repo}/archive/{commit}.tar.gz", archive)
        with tarfile.open(archive) as tar:
            tar.extractall(tmp, filter="data")  # rejects paths and links that leave the folder
        shutil.move(os.path.join(tmp, f"{repo.split('/')[1]}-{commit}"), target)
    return target
