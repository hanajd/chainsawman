"""Render matching reference frames, with and without Chinese translations."""

from mad import c, ROOT
import zipfile, io


def archive():
    glyphs = set("".join(text for _, _, text in c.subs))
    missing = bytes(c.cn.getmask(chr(0x10FFFF)))
    bad = sorted(ch for ch in glyphs if not ch.isspace() and bytes(c.cn.getmask(ch)) == missing)
    if bad:
        raise RuntimeError("Set MAD_CN_FONT to a font covering " + "".join(bad))
    folder = ROOT / "keyframes"
    with zipfile.ZipFile(folder / "reference.zip", "w") as sub, zipfile.ZipFile(
        folder / "clean.zip", "w"
    ) as clean:
        for a, b in zip(c.starts, c.starts[1:]):
            f = (a + b) // 2
            for z, draw in [(sub, c.picture), (clean, c.artwork)]:
                out = io.BytesIO()
                draw(f).resize((960, 540)).save(out, "WEBP", quality=87)
                z.writestr(f"{a:04d}-{f:04d}.webp", out.getvalue())


if __name__ == "__main__":
    archive()
