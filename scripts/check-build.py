"""Check the published routes and lab download after running scripts/build."""

import hashlib
import re
from pathlib import Path
from xml.etree import ElementTree


root = Path(__file__).resolve().parents[1]
baseline = root / "public"
build = root / "dist"
manuscript = Path("blog/whats-next-for-data-stewardship-2022")


def sitemap_urls(directory):
    tree = ElementTree.parse(directory / "sitemap.xml")
    return {item.text for item in tree.findall(".//{*}loc")}


published = {path.relative_to(baseline) for path in baseline.rglob("*") if path.is_file()}
published.remove(manuscript)  # Tracked as raw text but returns 404 on the live site.
missing = sorted(str(path) for path in published if not (build / path).is_file())
if missing:
    raise SystemExit("Missing published files: " + ", ".join(missing))

baseline_urls = sitemap_urls(baseline)
lab_urls = {"https://nobles.page/labs/", "https://nobles.page/labs/tpu-module-6/"}
missing_urls = (baseline_urls | lab_urls) - sitemap_urls(build)
if missing_urls:
    raise SystemExit("Missing sitemap URLs: " + ", ".join(sorted(missing_urls)))
if (build / manuscript).is_file():
    raise SystemExit("The build includes the raw, extensionless manuscript.")

lab = (build / "labs/tpu-module-6/index.html").read_text()
download = re.search(r'href="(/labs/tpu-module-6-v1\.([0-9a-f]{64})\.zip)"', lab)
if not download:
    raise SystemExit("Module 6 is missing its pinned starter and skill download.")
archive = build / download[1].lstrip("/")
if hashlib.sha256(archive.read_bytes()).hexdigest() != download[2]:
    raise SystemExit("The downloaded lab release does not match its SHA-256.")

print(
    f"Checked {len(published)} published files, {len(baseline_urls)} baseline sitemap URLs, "
    "and the Labs routes and release."
)
