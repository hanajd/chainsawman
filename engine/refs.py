from pathlib import Path
import csv
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
root = ROOT / "assets"
with (root / "sources.csv").open(encoding="utf-8-sig") as stream:
    files = [root / "originals" / r[4] for r in list(csv.reader(stream))[1:]]
