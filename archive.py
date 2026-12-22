"""Export an individual reference frame for each shot, indexed by start frame."""

from mad import c, ROOT
import zipfile, io
from PIL import Image, ImageDraw


def archive():
    with zipfile.ZipFile(ROOT / "keyframes/reference.zip", "w") as z:
        for a, b in zip(c.starts, c.starts[1:]):
            f = (a + b) // 2
            im = c.picture(f)
            out = io.BytesIO()
            im.resize((960, 540)).save(out, "WEBP", quality=87)
            z.writestr(f"{a:04d}-{f:04d}.webp", out.getvalue())


if __name__ == "__main__":
    archive()
