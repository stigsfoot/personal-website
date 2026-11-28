"""Package the reviewed starter, checkpoint, and skill as one reproducible Hugo asset."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo


root = Path(__file__).resolve().parents[1]
release = root / "labs" / "tpu-module-6-v1"
asset = root / "assets" / "labs" / f"{release.name}.zip"
asset.parent.mkdir(parents=True, exist_ok=True)
with TemporaryDirectory(dir=asset.parent) as directory:
    temporary = Path(directory) / asset.name
    with ZipFile(temporary, "w") as archive:
        for name in ("SKILL.md", "checkpoint.json", "lab.py"):
            # ZipInfo fixes the timestamp at 1980-01-01, independent of the checkout.
            entry = ZipInfo(f"{release.name}/{name}")
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, (release / name).read_bytes())
    temporary.replace(asset)
