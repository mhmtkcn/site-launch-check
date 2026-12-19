"""Build the distribution from an explicit list of public files."""
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parent.parent
manifest = json.loads((root / "packaging/plugin.json").read_text())
prefix = "skills/" + manifest["name"] + "/"
paths = {"plugin.json": "packaging/plugin.json", "icon.svg": "packaging/icon.svg",
         "LICENSE": "LICENSE"}
for name in ("SKILL.md", "README.md", "CHECKLIST.md", "scripts/check.py", "example.headers"):
    paths[prefix + name] = name
with ZipFile(root / "website-security-check.zip", "w") as archive:
    for dest, source in paths.items():
        archive.writestr(ZipInfo(dest), (root / source).read_bytes(), ZIP_DEFLATED)
