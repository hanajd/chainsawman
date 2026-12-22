"""Compose panels, animate normalized keyframes, and export a still or a silent cut."""

import json, sys, subprocess, argparse
from pathlib import Path
from math import cos, pi

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "engine"))
import cast as c
from PIL import Image, ImageOps, ImageDraw, ImageColor


def value(k, t):
    if isinstance(k, (float, int)):
        return k
    if not k or any(b[0] <= a[0] for a, b in zip(k, k[1:])):
        raise ValueError("Keyframe times must increase")
    if t <= k[0][0]:
        return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b:
            return x + (y - x) * (0.5 - 0.5 * cos(pi * (t - a) / (b - a)))
    return k[-1][1]


def compose(s, t):
    mode = s["mode"]
    keys = s.get("assets", [])
    fg = s.get("ink", c.INK)
    paper = s.get("paper", c.P)
    im = Image.new("RGB", (1920, 1080), paper)
    if "ink" not in s and mode in ("panel", "card", "split", "door") and ImageColor.getcolor(paper, "L") < 128:
        fg = c.P
    if mode == "original":
        start, end = s["range"]
        if not 0 <= start < end <= 6332:
            raise ValueError("Invalid production frame range")
        im = (c.picture if s.get("captions", True) else c.artwork)(
            start + round(t * (end - start - 1))
        ).copy()
    elif mode == "split":
        x = int(1920 * value(s.get("split", 0.5), t))
        if not 10 < x < 1910:
            raise ValueError("Split must stay inside frame")
        c.fill(im, keys[0], (0, 0, x - 3, 1080), s.get("ink", c.INK), c.PEACH)
        c.fill(im, keys[1], (x + 3, 0, 1917 - x, 1080), fg, paper)
    elif mode == "panel":
        c.fill(
            im,
            keys[0],
            (0, 0, 1920, 1080),
            fg,
            paper,
            max(1, value(s.get("zoom", 1), t)),
        )
    elif mode == "kaleido":
        im = c.mosaic(keys[0], t)
    elif mode == "light":
        c.windowlight(im, keys[0], 0, 1920, 1080, t, 935 if s.get("day", True) else 0)
    elif mode == "dissolve":
        c.disperse(im, keys[0], 960, t, s.get("tone", c.RED))
    elif mode == "door":
        w = round(960 * (1 - value(s.get("close", [[0, 0], [0.24, 0], [0.92, 1]]), t)))
        if not 0 <= w <= 960:
            raise ValueError("close must be in [0,1]")
        if w:
            im.paste(
                c.framed(keys[0], 1920, 864, fg, paper).crop(
                    (960 - w, 0, 960 + w, 864)
                ),
                (960 - w, 0),
            )
            ImageDraw.Draw(im).polygon(
                [(960 - w, 864), (960 + w, 864), (810 + w, 1080), (810 - w, 1080)], c.Y
            )
        else:
            c.box(im, (957, 0, 963, 1080), c.RED)
    elif mode == "figure":
        c.inkprint(im, keys[0], 960, 1080, 1040, fg, s.get("tone", c.ICE))
    elif mode != "card":
        raise ValueError("Unknown mode " + mode)
    for fx in s.get("effects", []):
        if not fx["start"] <= t <= fx["end"]:
            continue
        u = (t - fx["start"]) / (fx["end"] - fx["start"])
        name = fx["name"]
        if name == "break":
            c.shatter(im, im.copy(), u, fx.get("seed", 2001))
        elif name == "invert":
            im = ImageOps.invert(im)
        elif name == "sand":
            c.sand(im, fx.get("x", 960), fx.get("y", 540), round(u * 130))
        elif name == "text":
            size = round(value(fx.get("size", 164), u))
            x, y = (round(value(fx.get(k, v), u)) for k, v in [("x", 960), ("y", 540)])
            if fx.get("vertical"):
                c.rail(im, x, y, fx["text"], size, fx.get("color", fg))
            else:
                c.txt(im, x, y, fx["text"], size, fx.get("color", fg))
        else:
            raise ValueError("Unknown effect " + name)
    return im


def load(path):
    shots = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(shots, list) or not shots:
        raise ValueError("Expected non-empty shot list")
    for s in shots:
        if "card" in s:
            raise ValueError("Use the web studio for card layouts or replace card with text effects")
        if type(s["frames"]) != int or s["frames"] < 1:
            raise ValueError("frames must be positive integer")
        for k in s.get("assets", []):
            if k not in c.data:
                raise ValueError("Unknown panel " + k)
        for fx in s.get("effects", []):
            fx.setdefault("start", 0)
            fx.setdefault("end", 1)
            if not 0 <= fx["start"] < fx["end"] <= 1:
                raise ValueError("Effect interval outside [0,1]")
    return shots


def frames(shots, only=None):
    for s in shots:
        n = s["frames"]
        if only is None or only < n:
            for i in range(n) if only is None else [only]:
                yield compose(s, i / max(n - 1, 1))
            if only is not None:
                return
        elif only is not None:
            only -= n
    if only is not None:
        raise ValueError("Frame past end of sequence")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument("-o", type=Path, required=True)
    p.add_argument("--frame", type=int)
    p.add_argument("--fps", default="24000/1001")
    a = p.parse_args()
    shots = load(a.file)
    a.o.parent.mkdir(parents=True, exist_ok=True)
    if a.frame is not None:
        if a.frame < 0 or a.o.suffix.lower() not in (".png", ".jpg", ".webp"):
            p.error("Specify a nonnegative frame and an image path")
        next(frames(shots, a.frame)).save(a.o, quality=96)
        return
    if a.o.suffix.lower() != ".mp4":
        p.error("Video output must be .mp4")
    with subprocess.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-s",
            "1920x1080",
            "-pix_fmt",
            "rgb24",
            "-r",
            a.fps,
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "16",
            "-preset",
            "veryfast",
            "-movflags",
            "+faststart",
            str(a.o),
        ],
        stdin=subprocess.PIPE,
    ) as proc:
        for im in frames(shots):
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("ffmpeg failed")


if __name__ == "__main__":
    main()
