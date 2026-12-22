"""Render a fresh 24 fps review bundle from a MAD recipe."""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from mad import ROOT, compose, load


def build(recipe, preview=False):
    shots = load(recipe)
    total = sum(s["frames"] for s in shots)
    if not preview and not shutil.which("ffmpeg"):
        raise RuntimeError("Install FFmpeg or request --preview")
    root = ROOT / "out"
    root.mkdir(exist_ok=True)
    dest = Path(tempfile.mkdtemp(prefix="mad-", dir=root))
    print(dest, flush=True)
    file = dest / "shots.json"
    file.write_text(json.dumps(shots, indent=2, ensure_ascii=False), encoding="utf-8")
    start = 0
    for i, shot in enumerate(shots):
        j = i % 12
        if not j:
            count = min(12, len(shots) - i)
            sheet = Image.new("RGB", (480 * min(count, 3), 300 * ((count + 2) // 3)), "#15131b")
        x, y = j % 3 * 480, j // 3 * 300
        mid = shot["frames"] // 2
        try:
            im = compose(shot, mid / max(1, shot["frames"] - 1))
        except Exception as exc:
            raise ValueError(f"Shot {i + 1}: {exc}") from exc
        sheet.paste(im.resize((480, 270), Image.Resampling.LANCZOS), (x, y))
        end = start + shot["frames"]
        ImageDraw.Draw(sheet).text((x + 12, y + 278),
            f'{i+1:02}   {start/24:.2f} - {end/24:.2f} s   {shot["mode"]}', fill="white")
        start = end
        if j == 11 or i == len(shots) - 1:
            sheet.save(dest / f"board-{i//12+1:02}.jpg", quality=94)
    if not preview:
        movie = dest / "mad.mp4"
        subprocess.run([sys.executable, str(ROOT / "mad.py"), str(file),
                        "--fps", "24", "-o", str(movie)], check=True)
        if shutil.which("ffprobe"):
            info = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                "-count_frames", "-show_entries", "stream=width,height,nb_read_frames",
                "-of", "json", str(movie)])
            stream = json.loads(info)["streams"][0]
            if (stream["width"], stream["height"], int(stream["nb_read_frames"])) != (1920, 1080, total):
                raise RuntimeError("Unexpected frame count or resolution")
            print("Verified video dimensions and decoded frame count")
    print(f"{len(shots)} shots, {total} frames, {total/24:.3f} s")
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recipe", nargs="?", type=Path, default=ROOT / "examples/afterglow.json")
    parser.add_argument("--preview", action="store_true", help="Only generate storyboard and recipe")
    args = parser.parse_args()
    build(args.recipe, args.preview)
