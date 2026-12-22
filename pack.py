"""Rebuild the compact panel library from the original source images."""

import sys, json, io, zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "engine"))
from art import asset, data, files, root, Image


def build():
    index = {}
    for offset in range(0, len(data), 15):
        pack = "panels-%02d.zip" % (offset // 15)
        with zipfile.ZipFile(root / pack, "w") as z:
            for key in sorted(data)[offset : offset + 15]:
                a, m, (x, y) = asset(key)
                index[key] = dict(
                    source=data[key][0],
                    pack=pack,
                    eye=[x / a.width, y / a.height],
                    mask=bool(data[key][3]),
                )
                a.thumbnail((920, 1100), Image.Resampling.LANCZOS)
                buf = io.BytesIO()
                a.save(buf, "WEBP", quality=94)
                z.writestr(key + ".webp", buf.getvalue())
                if data[key][3]:
                    buf = io.BytesIO()
                    m.resize(a.size).save(buf, "PNG")
                    z.writestr(key + ".png", buf.getvalue())
    (root / "index.json").write_text(json.dumps(index, indent=2) + "\n")
    Image.open(files[2]).crop((550, 115, 1070, 1250)).save(
        root / "grace.webp", quality=96
    )


if __name__ == "__main__":
    assert all(f.is_file() for f in files), "Import HD originals first"
    build()
