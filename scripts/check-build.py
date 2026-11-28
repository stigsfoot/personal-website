"""Check published paths against the last tracked site after running scripts/build."""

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
missing_urls = baseline_urls - sitemap_urls(build)
if missing_urls:
    raise SystemExit("Missing sitemap URLs: " + ", ".join(sorted(missing_urls)))
if (build / manuscript).is_file():
    raise SystemExit("The build includes the raw, extensionless manuscript.")

print(f"Checked {len(published)} published files and {len(baseline_urls)} baseline sitemap URLs.")
