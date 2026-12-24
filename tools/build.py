"""Pack the apworld and the PopTracker pack into dist/. Needs only Python 3."""
import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def files(folder: Path) -> list[Path]:
    return [p for p in sorted(folder.rglob("*")) if p.is_file() and "__pycache__" not in p.parts]


def build_apworld() -> Path:
    source, out = ROOT / "worlds" / "xeodrifter", DIST / "xeodrifter.apworld"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path in files(source):
            relative = path.relative_to(source)
            if relative.parts[0] == "test":
                continue
            if relative.name == "archipelago.json":
                manifest = json.loads(path.read_text(encoding="utf-8"))
                manifest.update(version=7, compatible_version=7)  # apworld container format
                z.writestr("xeodrifter/archipelago.json", json.dumps(manifest, indent=2))
            else:
                z.write(path, f"xeodrifter/{relative.as_posix()}")
    return out


def build_poptracker() -> Path:
    source, out = ROOT / "poptracker", DIST / "xeodrifter-poptracker.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path in files(source):
            z.write(path, path.relative_to(source).as_posix())
    return out


if __name__ == "__main__":
    DIST.mkdir(exist_ok=True)
    print(build_apworld())
    print(build_poptracker())
    print(shutil.copy(ROOT / "Xeodrifter.yaml", DIST))
