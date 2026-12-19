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

# Claude imports one named skill directory directly at the archive root.
with ZipFile(root / "website-security-check-claude.zip", "w") as archive:
    for source in ["LICENSE"] + [v for k, v in paths.items() if k.startswith(prefix)]:
        data = (root / source).read_bytes()
        if source == "README.md":
            # Keep local usage and evidence preparation, omit installation instructions.
            text = data.decode().split("## Try it", 1)[1].split("## Claude and Claude Code", 1)[0]
            data = ("# Website Security Check\n\n## Try it" + text.replace(
                "repository root", "skill directory").replace("python3 -B -m unittest\n", "")).encode()
        archive.writestr(ZipInfo(manifest["name"] + "/" + source), data, ZIP_DEFLATED)
