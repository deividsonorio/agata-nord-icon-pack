"""Checks the generated themes: invalid or empty SVGs and broken links."""
import os
import sys
import xml.etree.ElementTree as ET

bad, broken, total = [], [], 0
for root, dirs, files in os.walk(sys.argv[1]):
    for name in dirs + files:
        path = os.path.join(root, name)
        if os.path.islink(path):
            if not os.path.exists(path):
                broken.append(path)
        elif name.endswith(".svg"):
            total += 1
            try:
                ET.parse(path)
            except Exception:
                bad.append(path)
print(total, "SVGs;", len(bad), "invalid;", len(broken), "broken links")
print(*bad[:8], *broken[:8], sep="\n")
