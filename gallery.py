"""Generate a contact sheet, shot map, and representative frames."""

import sys, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "engine"))
import cast as c
from PIL import Image, ImageDraw


def gallery():
    names = sorted(c.data)
    im = Image.new("RGB", (1280, ((len(names) + 7) // 8) * 170), "#18151c")
    for i, name in enumerate(names):
        a, m, _ = c.asset(name)
        a = a.copy()
        a.thumbnail((154, 141))
        x = i % 8 * 160
        y = i // 8 * 170
        im.paste(a, (x + (160 - a.width) // 2, y))
        ImageDraw.Draw(im).text(
            (x + 80, y + 153), name, fill="white", font=c.font(18, 1), anchor="mm"
        )
    im.save(ROOT / "assets/gallery.jpg", quality=86)
    shots = {
        f: dict(
            effect=s[0],
            assets=s[1].split(),
            palette=s[2],
            side=s[3],
            text=s[4],
            zoom=s[5],
        )
        for f, s in c.shots.items()
    }
    (ROOT / "keyframes/timeline.json").write_text(
        json.dumps(shots, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    for name, frames in [
        ("duet", [167, 286, 654, 1030, 1189, 1430, 2710, 3660, 4588]),
        ("light", [19, 340, 964, 1536, 1670, 3333, 3695, 4610, 6210]),
    ]:
        sheet = Image.new("RGB", (1440, 810))
        for i, f in enumerate(frames):
            frame = c.picture(f)
            sheet.paste(frame.resize((480, 270)), (i % 3 * 480, i // 3 * 270))
        sheet.save(ROOT / f"keyframes/{name}.jpg", quality=92)


if __name__ == "__main__":
    gallery()
