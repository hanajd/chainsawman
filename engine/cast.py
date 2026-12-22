from cards import *
from art import asset, data
import bisect, random
from PIL import ImageFilter
from math import sin, cos, pi

K = "#18151c"
WHT = "#fff7ea"
B = "#365775"
R = "#af1230"
G = "#d89d43"
T = "#9a8674"
D = "#572033"
L = "#a9c4c9"
palettes = {
    "b": (B, WHT, K),
    "r": (R, WHT, K),
    "g": (G, WHT, D),
    "i": (K, WHT, R),
    "p": (WHT, K, B),
    "n": (K, R, WHT),
    "c": (L, K, WHT),
    "d": (D, WHT, R),
}


def txt(im, x, y, t, size, c, latin=0):
    f = font(size, latin)
    a, b, u, v = f.getbbox(t)
    ImageDraw.Draw(im).text(
        (round(x - (a + u) / 2), round(y - (b + v) / 2)), t, c, font=f
    )


def box(im, b, c):
    ImageDraw.Draw(im).rectangle(b, c)


def tint(im, a, b):
    return ImageOps.colorize(im, a, b, blackpoint=19, whitepoint=239)


@functools.lru_cache(20)
def framed(key, w, h, lo, hi, z=1.0, dx=0):
    im, ma, (x, y) = asset(key)
    scale = max(w / im.width, h / im.height) * z
    u = min(max(0, x - w * 0.5 / scale + dx * im.width), im.width - w / scale)
    v = min(max(0, y - h * 0.45 / scale), im.height - h / scale)
    return tint(
        im.resize(
            (w, h),
            Image.Resampling.BICUBIC,
            box=(
                max(0, u),
                max(0, v),
                min(im.width, u + w / scale),
                min(im.height, v + h / scale),
            ),
        ),
        lo,
        hi,
    )


def fill(im, key, rect, lo=K, hi=WHT, z=1, dx=0):
    x, y, w, h = rect
    im.paste(framed(key, w, h, lo, hi, z, dx), (x, y))


@functools.lru_cache(18)
def cut(key, h, lo, hi):
    a, m, _ = asset(key)
    sz = round(h * a.width / a.height), h
    return tint(a.resize(sz, Image.Resampling.BICUBIC), lo, hi), m.resize(
        sz, Image.Resampling.BICUBIC
    )


def figure(im, key, x, h, base, shade, off=13):
    a, m = cut(key, h, K, WHT)
    X = int(x - a.width / 2)
    Y = int(base - h)
    im.paste(shade, (X + off, Y + off, X + a.width + off, base + off), m)
    im.paste(a, (X, Y), m)


def reg(im, x, y, num, c):
    d = ImageDraw.Draw(im)
    d.line((x - 13, y, x + 13, y), c, 2)
    d.line((x, y - 13, x, y + 13), c, 2)
    txt(im, x + 58, y, "%03d" % num, 25, c, 1)


def lyric(im, a, cx, cy, space, fg, vertical=False):
    t, m, s, p, k, n = cuts[a]
    lines = s.split("/")
    v = vertical or m == "v"
    if v and len(lines) == 1 and len(s) > 7:
        lines = [s[: (len(s) + 1) // 2], s[(len(s) + 1) // 2 :]]
    limit = len(s) if k < 0 else k
    pitch = (
        min(137, 790 / max(map(len, lines)))
        if v
        else min(128, (space - 86) / max(map(len, lines)))
    )
    fs = int(pitch * (0.76 if v else 0.80))
    for j, line in enumerate(lines):
        shift = (j - (len(lines) - 1) / 2) * min(167, pitch * 1.48)
        for i, ch in enumerate(line):
            if limit <= 0:
                return
            off = (i - (len(line) - 1) / 2) * pitch
            x = cx + (-shift if v else off)
            y = cy + (off if v else shift)
            if v and ch == "ー":
                d = ImageDraw.Draw(im)
                d.line(
                    (x - 3, y - 0.37 * fs, x + 1, y + 0.35 * fs), fg, max(3, fs // 17)
                )
            else:
                txt(im, x, y, ch, fs, fg)
            if n and kan(ch):
                txt(
                    im,
                    x + (fs * 0.71 if v else 0),
                    y + (0 if v else fs * 0.81),
                    f"{n:02}",
                    max(16, int(fs * 0.24)),
                    fg,
                    1,
                )
                n += 1
            limit -= 1


def ticks(im, x, y, w, c, p):
    d = ImageDraw.Draw(im)
    for j in range(0, 51):
        d.line((x + w * j / 50, y, x + w * j / 50, y + (14 if not j % 5 else 6)), c, 2)
    d.rectangle((x + w * p - 4, y - 5, x + w * p + 4, y + 19), c)


# Frame-locked animation cues. Portrait, negative space, split gutters and iris cuts alternate.
shots = {}


def add(f, mode, key, p="p", side=0, tag="", z=1.0):
    shots[f] = (mode, key, p, side, tag, z)


def orig(f):
    add(f, "o", "")


def full(f, key, p="i", tag="", z=1):
    add(f, "f", key, p, 0, tag, z)


def solo(f, key, p, side, tag):
    add(f, "s", key, p, side, tag)


def duo(f, pair, p="i", tag=""):
    add(f, "2", pair, p, 0, tag)


def portrait(f, key, p, side=0, tag=""):
    add(f, "m", key, p, side, tag)


def strip(f, key, p, side=0):
    add(f, "h", key, p, side)


def wings(f, key, p):
    add(f, "w", key, p)


def poster(f, key, p, side, tag):
    add(f, "a", key, p, side, tag)


def triple(f, key, p, tag=""):
    add(f, "3", key, p, 0, tag)


orig(0)
full(17, "yeye", "n")
orig(27)
full(47, "close", "i", "夜")
full(61, "stare", "r")
orig(73)
strip(110, "sleep", "i")
wings(148, "wall crane", "p")
orig(185)
duo(213, "aeye yeye", "i")
duo(232, "prayer bark", "i")
duo(260, "direct face", "n", "夜朝")
duo(298, "mirror hair", "b", "神魔")
full(335, "pair", "i")
orig(363)
for f, k, p, ch in [
    (400, "sword", "r", "夜"),
    (409, "face", "b", "朝"),
    (428, "prayer", "b", "神"),
    (437, "rush", "n", "魔"),
]:
    solo(f, k, p, 0, ch)
orig(419)
orig(447)
wings(465, "stairs street", "p")
orig(535)
full(600, "chair", "n")
full(615, "yeye", "r")
orig(629)
strip(634, "noise", "i")
strip(661, "sleep", "i")
portrait(697, "crane", "p", 1)
poster(726, "window", "b", 1, "朝")
strip(774, "sky", "b", 1)
wings(838, "desk look", "p")
orig(922)
portrait(935, "awake", "d", 1)
portrait(999, "room", "i", 0)
orig(1076)
strip(1112, "cry", "n")
wings(1150, "stumble crush", "i")
full(1204, "wire", "p")
full(1213, "eye", "n")
full(1222, "aeye", "i")
full(1231, "yeye", "r")
strip(1239, "together", "b")
wings(1314, "left right", "c")
portrait(1388, "shh", "r", 1)
orig(1464)
portrait(1525, "gaze", "i", 1)
poster(1563, "mirror", "b", 1, "朝")
solo(1638, "face", "b", 1, "神")
portrait(1675, "desk", "p")
portrait(1713, "stairs", "p")
poster(1750, "shot", "b", 0, "朝")
strip(1825, "cat", "g", 1)
orig(1916)
strip(1956, "happy", "p")
poster(1986, "alone", "g", 1, "愛")
full(2056, "room", "i")
full(2092, "sleep", "n")
orig(2117)
full(2156, "sight", "n")
solo(2193, "back", "r", 0, "夜")
solo(2231, "ribbon", "b", 1, "朝")
orig(2268)
triple(2293, "prayer close bark", "i")
full(2343, "yeye", "r")
full(2352, "aeye", "b")
orig(2361)
portrait(2430, "happy", "g", 1)
wings(2493, "desk stumble", "p")
strip(2566, "cry", "b")
portrait(2630, "look", "p", 0)
portrait(2667, "aeye", "i", 0)
full(2710, "aeye", "n", "目")
strip(2727, "roof", "b", 1)
portrait(2791, "fall2", "i", 1)
portrait(2835, "brink2", "r", 1)
orig(2875)
strip(2904, "sight", "r")
portrait(2940, "doubt", "i")
orig(2991)
strip(3030, "dawn", "r")
wings(3104, "doubt rush", "n")
strip(3178, "sword", "i")
orig(3248)
portrait(3321, "yeye", "i", 0)
poster(3358, "slant", "r", 0, "夜")
solo(3434, "sword", "r", 0, "悪魔")
portrait(3470, "flash", "i", 1)
portrait(3508, "war", "r", 1)
poster(3545, "blast", "i", 1, "魔")
strip(3621, "devil", "r")
orig(3691)
strip(3752, "close", "n")
portrait(3782, "back", "i", 1)
full(3852, "stare", "r")
full(3870, "rush", "n")
full(3890, "sight", "i")
orig(3912)
strip(3945, "aqua", "b", 1)
strip(4017, "together", "p", 1)
wings(4094, "right left", "p")
wings(4147, "happy stare", "r")
wings(4191, "aeye yeye", "i")
portrait(4242, "street", "b", 1)
poster(4281, "turn", "c", 1, "私")
strip(4335, "pair", "i")
portrait(4371, "mind", "i", 1)
full(4436, "eclipse", "i")
orig(4492)
portrait(4514, "hard", "b", 1)
poster(4551, "tears", "b", 1, "神")
solo(4627, "cry", "b", 1, "神")
full(4646, "face", "p")
orig(4652)
strip(4664, "sleep", "b")
strip(4728, "sky", "b", 0)
duo(4795, "face happy", "b", "神愛")
poster(4814, "laugh2", "g", 0, "愛")
orig(4905)
strip(4945, "cat", "p")
strip(4975, "sleep", "d", 1)
full(5045, "wire", "b")
full(5070, "dawn", "i")
full(5091, "bark", "n")
portrait(5112, "sight", "i", 0)
poster(5149, "slant", "d", 0, "魔")
solo(5226, "rush", "r", 0, "悪魔")
full(5244, "yeye", "n")
orig(5250)
portrait(5262, "stare", "r")
portrait(5325, "war", "i")
duo(5394, "sword stare", "r", "悪命")
poster(5412, "seat", "r", 1, "命")
orig(5483)
strip(5543, "devil", "n")
strip(5573, "close", "i", 1)
triple(5643, "sword rush close", "r")
duo(5703, "aeye yeye", "i")
full(5741, "pair", "p")
strip(5779, "sleep", "i")
wings(5817, "back face", "b")
orig(5854)
wings(5929, "gaze happy", "b")
strip(5966, "cat", "g")
wings(6004, "sword rush", "r")
strip(6041, "sight", "i")
for f, key, p, t in [
    (6078, "stare", "r", "夜"),
    (6087, "face", "b", "朝"),
    (6097, "prayer", "b", "神"),
    (6107, "sword", "r", "魔"),
    (6116, "happy", "g", "愛"),
    (6126, "rush", "i", "命"),
]:
    solo(f, key, p, 0, t)
orig(6135)
duo(6153, "left right", "i")
full(6189, "pair", "p")
strip(6228, "together", "p")
orig(6285)
starts = sorted(shots) + [6332]


def track(f):
    i = bisect.bisect_right(starts, f) - 1
    return starts[i], starts[i + 1]


def legacy(f):
    a = keys[bisect.bisect_right(keys, f) - 1]
    t, m, s, colors, k, n = cuts[a]
    st, end = track(f)
    mode, key, p, side, tag, z = shots[st]
    if mode == "o":
        return render(a, False)
    elapsed = f - st
    u = elapsed / (end - st)
    amt = 1 - (1 - u) ** 3
    bg, fg, ac = palettes[p]
    dark = D if p == "g" else K if p not in "bp" else "#102336"
    light = R if p == "n" else WHT
    im = Image.new("RGB", (1920, 1080), bg)
    d = ImageDraw.Draw(im)
    h = 1080
    if p == "n":
        fg = WHT
    if mode == "a":
        raise ValueError(st)
    elif mode == "m":
        w = (
            953
            if key not in ["mind", "stairs", "street", "look", "desk", "brink", "back"]
            else 936
        )
        x = (1920 - w) * side
        cx = (1920 - w) / 2 + w * (1 - side)
        if key in ["doubt", "happy"]:
            w = 960
            x = 960 * side
            cx = 1440 - 960 * side
        fill(im, key, (x, 0, w, h), dark, light, 1)
        edge = x if side else w
        box(im, (edge - 7, 0, edge + 7, h), ac)
        lyric(im, a, (480 if side else 1440), 475, 872, fg, len(s) > 7 or st in (4242,))

    elif mode == "h":
        wide = key in ["aqua", "cat", "sky", "sleep", "noise", "roof", "together"]
        sh = 593 if wide else 614
        y = h - sh if side else 0
        if wide:
            fill(im, key, (0, y, 1920, sh), dark, light, 1, 0)
        else:
            w = 1400
            x = round((1920 - w) * (0.21 if st % 2 else 0.79))
            fill(im, key, (x, y, w, sh), dark, light, 1.02)
            for l, r in [(0, x - 10), (x + w + 10, 1920)]:
                if r - l < 1:
                    continue
                fill(im, key, (l, y, r - l, sh), ac, bg, 1.65, -0.13 if l else 0.18)
        edge = y if side else sh
        box(im, (0, edge - 4, 1920, edge + 4), ac)
        lyric(im, a, 960, (h - sh) * 0.46 + (0 if side else sh), 1780, fg)
    elif mode == "w":
        wide = len(s.split("/")) >= 3
        w = 635 if wide else 705
        for j, name in enumerate(key.split()):
            x = (1920 - w) * j
            fill(im, name, (x, 0, w, h), dark, light, 1)
            edge = x if j else w
            box(im, (edge - 4, 0, edge + 4, h), ac)
        if m == "title":
            im.paste(render(a).crop((w + 5, 0, 1915 - w, h)), (w + 5, 0))
        else:
            lyric(im, a, 960, 530, 1920 - 2 * w, fg, True)
    elif mode == "s":
        w = 1210
        x = (1920 - w) * side
        cx = 1565 - side * 1210
        fill(im, key, (x, 0, w, h), dark, light, 1)
        txt(im, cx, 495, tag, 351 if len(tag) == 1 else 282, fg)
        txt(
            im,
            cx,
            784,
            {
                "神": "A S A",
                "夜": "Y O R U",
                "朝": "A S A",
                "悪魔": "Y O R U",
                "魔": "Y O R U",
            }.get(tag, ""),
            38,
            fg,
            1,
        )

    elif mode == "2":
        for j, name in enumerate(key.split()):
            x = j * 966
            day = name in ("prayer", "face", "happy", "mirror", "right", "aeye")
            fill(im, name, (x, 0, 954, h), dark, WHT if day else "#ffdbc8", 1)
            if tag:
                xx = 150 if not j else (1097 if st == 298 else 1769)
                box(im, (xx - 99, 814, xx + 99, 1024), B if day else R)
                txt(im, xx, 919, tag[j], 143, WHT)
    elif mode == "3":
        for j, name in enumerate(key.split()):
            fill(
                im, name, (j * 644, 0, 632, h), dark, light if j != 1 else "#eca89b", 1
            )
            if elapsed < j * 3:
                box(im, (j * 644, 0, j * 644 + 632, h), bg)
    elif mode == "f":
        if key in ["pair", "eclipse", "chair", "room"]:
            w = 1370 if key == "pair" else 846
            fill(im, key, ((1920 - w) // 2, 0, w, h), dark, light, 1)
            for x in (231, 1688):
                d.line((x, 127, x, h - 127), fg, 1)
        else:
            fill(
                im,
                key,
                (0, 0, 1920, h),
                dark,
                light,
                1 + 0.12 * amt if st in (1204, 1213) else 1,
            )
        if st == 1213 and elapsed < 7:
            for j in range(5):
                y = int((0.17 + j * 0.132) * h)
                dx = round((1 - elapsed / 8) * (85 - 13 * j) * (-1) ** j)
                band = im.crop((0, y, 1920, y + 21 + j * 4))
                im.paste(ImageChops.offset(band, dx, 0), (0, y))
        if tag:
            box(im, (853, 430, 1067, 650), bg)
            txt(im, 960, 540, tag, 158, fg)
    return im


from scipy import ndimage as nd
from math import sqrt

P = "#f7ecda"
INK = "#161421"
RED = "#c41c35"
Y = "#f4be55"
SEA = "#294c61"
PEACH = "#fb9c87"
ICE = "#b6d6ce"


def cap(x):
    return max(0, min(1, x))


def circ(d, x, y, r, c):
    d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def poly(d, points, c):
    d.polygon(points, fill=c)


def rail(im, x, y, s, n, c):
    for i, ch in enumerate(s):
        txt(im, x, y + i * n, ch, n * 0.78, c)


@functools.lru_cache(34)
def clean(key, height):
    a, m, _ = asset(key)
    size = (round(a.width * height / a.height), height)
    # Locate the exterior connected to paper, trim photographic debris and print the contour in ink.
    v = np.asarray(a.resize(size))
    region = np.asarray(m.resize(size)) > 150
    # Production mattes traced in the coordinate space of a 884px figure.
    limits = {
        "window": [
            (41, 101),
            (50, 111),
            (71, 137),
            (80, 143),
            (78, 166),
            (86, 184),
            (100, 212),
            (109, 215),
            (123, 210),
            (142, 240),
            (115, 268),
            (93, 309),
            (55, 369),
            (51, 434),
            (64, 519),
            (63, 885),
            (308, 885),
            (290, 662),
            (263, 605),
            (285, 489),
            (287, 444),
            (276, 354),
            (266, 227),
            (237, 196),
            (218, 181),
            (231, 158),
            (225, 91),
            (211, 37),
            (178, 23),
            (104, 16),
            (48, 61),
        ],
        "alone": [
            (89, 146),
            (94, 112),
            (126, 71),
            (152, 62),
            (190, 56),
            (231, 67),
            (252, 92),
            (274, 137),
            (290, 145),
            (307, 134),
            (313, 106),
            (324, 112),
            (333, 101),
            (352, 122),
            (382, 132),
            (404, 165),
            (413, 225),
            (407, 260),
            (437, 294),
            (429, 337),
            (525, 470),
            (525, 884),
            (0, 884),
            (0, 470),
            (102, 313),
            (124, 278),
            (117, 249),
            (98, 191),
        ],
        "mirror": [
            (0, 884),
            (0, 827),
            (141, 768),
            (202, 743),
            (213, 564),
            (152, 346),
            (149, 230),
            (210, 111),
            (357, 36),
            (508, 54),
            (635, 125),
            (674, 293),
            (641, 480),
            (614, 562),
            (626, 681),
            (654, 747),
            (790, 806),
            (820, 884),
        ],
        "tears": [
            (0, 884),
            (271, 600),
            (239, 465),
            (222, 420),
            (191, 319),
            (210, 140),
            (336, 14),
            (627, 15),
            (702, 111),
            (731, 197),
            (721, 397),
            (676, 509),
            (949, 670),
            (949, 884),
        ],
    }
    if key in limits:
        lm = Image.new("L", size)
        ImageDraw.Draw(lm).polygon(
            [
                (round(x * height / 884), round(y * height / 884))
                for x, y in limits[key]
            ],
            255,
        )
        region = region & (np.asarray(lm) > 0)
    core = nd.minimum_filter(region, size=9, mode="constant")
    edge = nd.distance_transform_edt(np.pad(region, 1))[1:-1, 1:-1]
    luma = nd.gaussian_filter(v, 1)
    # Preserve hands, socks and jawlines even where very pale shading meets paper.
    yy, xx = np.indices(v.shape)
    scalp = yy < height * {
        "mirror": 0.41,
        "shot": 0.28,
        "turn": 0.24,
        "window": 0.11,
        "tears": 0.19,
        "slant": 0.24,
        "laugh2": 0.19,
        "alone": 0.11,
    }.get(key, 0)
    allowed = edge < np.where(scalp, min(33, height * 0.04), 2.2)
    outer = nd.binary_propagation(~region, mask=(~region) | ((luma > 101) & allowed))
    keep = nd.binary_fill_holes((~outer) & region)
    dist = nd.distance_transform_edt(np.pad(keep, 1))[1:-1, 1:-1]
    ink = np.minimum(v, np.clip((dist - 1.2) * 85, 0, 255)).astype("uint8")
    bounds = {
        "mirror": (350, 31),
        "shot": (197, 13),
        "slant": (170, 24),
        "window": (114, 31),
        "turn": (197, 21),
        "tears": (265, 24),
        "laugh2": (180, 19),
        "alone": (89, 14),
    }
    if key in bounds:
        end, width = bounds[key]
        ink[(yy < end * height / 884) & (dist < width * height / 884)] = 0
    yy = yy * (884 / height)
    xx = xx * (884 / height)
    if key == "mirror":
        ink[((xx < 180) | (xx > 645)) & (yy < 442) & (dist < 24)] = 0
    if key == "slant":
        ink[((xx > 681) & (yy < 253)) | ((xx < 331) & (yy < 313))] = 0
    if key == "turn":
        ink[(xx > 353) & (yy < 280)] = 0
    return Image.fromarray(ink), Image.fromarray(np.uint8(keep) * 255).filter(
        ImageFilter.GaussianBlur(0.67)
    )


def inkprint(im, key, x, baseline, ht, lo, hi, style="ink", progress=0):
    a, m = clean(key, ht)
    x = round(x - m.width / 2)
    y = baseline - ht
    if style == "black":
        im.paste(lo, (x, y, x + m.width, baseline), m)
        return
    layer = tint(a, lo, hi)
    if style == "mark":
        g = ImageDraw.Draw(layer)
        for cx, cy, rad in [(545, 227, 14), (631, 258, 11)]:
            for j in range(3):
                rr = round((rad + 6) * (1 - progress) + j * 4 + 2)
                g.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=RED, width=2)
    im.paste(layer, (x, y), m)


def smallcard(im, a, side, fg, vert=True):
    lyric(im, a, 1532 if not side else 388, 487, 712, fg, vert)


def replace(a, b, kind, names, tag="", side=0):
    for f in list(shots):
        if a <= f < b:
            del shots[f]
    add(a, kind, names, "i", side, tag)


# Sequences are keyed to the actual phrase boundaries, not normalized song time.
replace(35, 73, "lens", "eye close", "夜")
replace(185, 260, "lens", "aeye yeye", "夜")
replace(335, 363, "letter", "pair", "愛命")
replace(600, 634, "lens", "chair yeye", "夜")
replace(634, 697, "doorway", "mind sleep", "孤独")
replace(697, 774, "day", "window", "朝", 1)
replace(774, 838, "loop", "sky", "同")
replace(838, 922, "fold", "palm book", "手")
replace(935, 999, "shutter", "awake", "時", 1)
replace(999, 1076, "doorway", "room", "静寂")
replace(1150, 1204, "break", "corridor", "終")
replace(1239, 1314, "echo", "face stare", "子")
replace(1314, 1388, "twins", "right left", "不安")
replace(1388, 1464, "mouth", "shh happy", "笑")
for f, b, key, tag, side in [
    (1525, 1638, "mirror", "神", 1),
    (3321, 3434, "slant", "魔", 0),
    (4514, 4627, "tears", "神", 1),
    (5112, 5226, "slant", "魔", 0),
]:
    replace(f, b, "idol", key, tag, side)
replace(1675, 1825, "city", "shot wall", "界")
replace(1825, 1916, "memory", "cat book cathead", "愛")
replace(1956, 2056, "vacancy", "alone", "空", 1)
replace(2056, 2117, "empty", "emptyroom", "空")
replace(2117, 2193, "kaleido", "sight", "夜")
replace(2268, 2343, "kaleido", "pair", "朝")
replace(2430, 2493, "bloom", "happy", "花", 1)
replace(2493, 2566, "bloom", "stumble", "種", 1)
replace(2566, 2630, "bloom", "kneel", "枯", 1)
replace(2630, 2710, "twins", "look silence aeye yeye", "目")
replace(2727, 2791, "air", "turn", "風")
replace(2791, 2875, "army", "blast", "悔")
replace(2904, 2940, "fold", "aeye sight", "心")
replace(2940, 2991, "holes", "doubt", "穴")
replace(3030, 3104, "shutter", "wire", "今", 1)
replace(3104, 3178, "loop", "crowd", "壊")
replace(3178, 3248, "break", "roof", "壊")
replace(3470, 3621, "city", "blast war", "界", 1)
replace(3621, 3752, "sandglass", "rush", "命")
replace(3752, 3852, "vacancy", "seat", "空", 0)
replace(3852, 3912, "empty", "shadow", "空")
replace(3945, 4094, "loop", "aqua", "時")
replace(4094, 4242, "mouth", "happy lips close", "嘘")
replace(4242, 4335, "search", "street walk shadow", "探", 1)
replace(4335, 4371, "twins", "right left", "私")
replace(4371, 4436, "holes", "mind", "空")
replace(4436, 4492, "empty", "eclipse", "空")
replace(4664, 4795, "break", "sky", "界")
replace(4814, 4905, "amulet", "hold happy hug", "愛")
replace(4945, 5045, "vacancy", "laugh2", "空", 1)
replace(5045, 5112, "kaleido", "cry", "空")
replace(5262, 5394, "break", "chains", "界")
replace(5412, 5543, "sandglass", "direct", "命")
replace(5543, 5643, "vacancy", "slant", "空", 0)
replace(5643, 5703, "kaleido", "sword", "空")
replace(5779, 5817, "shutter", "sleep", "夜", 1)
replace(5966, 6004, "fold", "cathead book", "愛")
replace(6041, 6078, "fold", "sight eye", "命")
replace(6153, 6228, "lens", "left pair", "朝")
replace(6228, 6285, "day", "window", "朝", 1)

# Each recurrence of the lyric develops a different scene.
for start, materials in {
    17: "iris",
    35: "eye pillow",
    148: "wall crane",
    185: "repose close",
    260: "intent decide",
    298: "date hair",
    400: "strike",
    409: "profile",
    428: "schoolfront",
    437: "roar",
    600: "chair devil",
    634: "mind dream",
    838: "palm book",
    1112: "glance",
    1204: "falling",
    1213: "flying",
    1239: "face stare",
    1314: "watch scar",
    1388: "shh quarrel",
    1525: "mirror gaze",
    1638: "bedside",
    1825: "cat book cathead",
    2268: "date",
    2193: "motion",
    2343: "alarm",
    2352: "answer",
    2430: "schoolyard",
    2710: "aeye",
    2791: "ruins aftermath back",
    2904: "glance sight",
    3030: "wire",
    3321: "slant devil",
    3434: "stand",
    3470: "blast war",
    3945: "aqua",
    4094: "say lips confess",
    4242: "corr walk ashamed",
    4335: "lower oppose",
    4371: "collar",
    4514: "grace",
    4627: "grace",
    4646: "listen",
    4664: "skyline",
    4795: "prayer happy",
    4814: "hold catch hug",
    4945: "laugh2",
    5045: "grip",
    5112: "blast challenge",
    5226: "rush",
    5244: "sight",
    5394: "nightface roar",
    5543: "slant",
    5643: "chains",
    5741: "vow",
    5779: "sleep",
    5817: "back school",
    5929: "uniform hesitate",
    5966: "clasp happy",
    6004: "grasp brink2",
    6041: "iris alarm",
    6078: "intent",
    6087: "decide",
    6097: "mirror",
    6107: "sword",
    6116: "hug",
    6126: "direct",
}.items():
    mode, _, p0, sd, tag, z = shots[start]
    shots[start] = mode, materials, p0, sd, tag, z

for start, mat in {
    35: "eye nightface",
    260: "direct face",
    437: "warface",
    634: "distant sleep",
    1239: "face nightface",
    1388: "shh lips",
    1638: "date",
    2268: "schoolfront",
    3434: "warrior",
    3752: "window",
    4094: "say lips lower",
    4335: "profile challenge",
    4371: "reluctant",
    5226: "direct",
    5394: "challenge sight",
    6078: "reveal",
    6087: "quiet",
    6126: "iris",
}.items():
    mode, _, palette, sd, tag, z = shots[start]
    shots[start] = (mode, mat, palette, sd, tag, z)
starts = sorted(shots) + [6332]


@functools.lru_cache(4)
def tri(w, h):
    yy, xx = np.indices((h, w), dtype="float32")
    xx -= w / 2
    yy -= h / 2
    # Reflect an oblique lattice into one equilateral triangle.
    size = 146
    a = xx / size - yy / (size * sqrt(3))
    b = 2 * yy / (size * sqrt(3))
    k = np.floor(a)
    l = np.floor(b)
    a -= k
    b -= l
    flip = a + b > 1
    u = np.where(flip, 1 - a, a)
    v = np.where(flip, 1 - b, b)
    n = ((k - l) % 3).astype(int)
    off = np.where(flip, -1, 1)
    weights = [
        (1 - u - v) * (n == i) + u * ((n + off) % 3 == i) + v * ((n - off) % 3 == i)
        for i in range(3)
    ]
    return weights[1] + weights[2] * 0.5, weights[2] * 0.866


def mosaic(key, u):
    w, h = 960, 540
    x, y = tri(w, h)
    v = np.asarray(framed(key, 500, 500, K, PEACH if key != "pair" else ICE))
    ang = u * 1.8
    sc = 235 + 80 * sin(u * 5)
    xx = ((x - 0.5) * cos(ang) - (y - 0.32) * sin(ang)) * sc + 253
    yy = ((x - 0.5) * sin(ang) + (y - 0.32) * cos(ang)) * sc + 227
    return Image.fromarray(
        v[yy.clip(0, 499).astype(int), xx.clip(0, 499).astype(int)]
    ).resize((1920, 1080))


def windowlight(im, k, x, w, h, u, st):
    day = st in (935, 1638, 4627)
    dark = framed(k, w, h, INK, "#788697" if day else "#944052")
    bright = framed(k, w, h, INK, "#ffe4b4" if day else "#ffb094")
    v = cap((u - 0.10) / 0.68)
    v = 0.5 - 0.5 * cos(pi * v)
    if not day:
        v = 1 - v
    mask = Image.new("L", (w // 3, h // 3))
    draw = ImageDraw.Draw(mask)
    for j in range(-3, 6):
        pos = int((j * 344 + v * 365) / 3)
        for r in range(-1, 4):
            y = int((r * 415 + v * 82) / 3)

            def pt(a, b):
                return (pos + a - 0.32 * (y + b), y + b + 0.08 * (pos + a))

            poly(draw, [pt(0, 0), pt(100, 0), pt(100, 126), pt(0, 126)], 255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2)).resize((w, h))
    im.paste(Image.composite(bright, dark, mask), (x, 0))


@functools.lru_cache(5)
def burn(k):
    a, m = clean(k, 801)
    w, h = m.size
    gen = np.random.default_rng(73)
    field = np.zeros((h, w), np.float32)
    for scale, amp in [(113, 0.36), (36, 0.23), (9, 0.17), (2, 0.08)]:
        field += amp * np.asarray(
            Image.fromarray(
                gen.random((h // scale, w // scale), dtype="float32")
            ).resize((w, h), Image.Resampling.BICUBIC)
        )
    yy, xx = np.indices((h, w))
    field += 0.38 * (1 - yy / h) + 0.16 * xx / w - 0.13 * np.asarray(a) / 255
    field = (field - field.min()) / (field.max() - field.min())
    return field, np.asarray(m), a


def disperse(im, k, x, u, color):
    field, m, a = burn(k)
    pos = (x - a.width // 2, 105)
    t = cap((u - 0.16) / 0.69)
    live = Image.fromarray(np.where(field >= t, m, 0).astype("uint8"))
    if t < 1:
        im.paste(tint(a, INK, color), pos, live)
    if 0 < t < 1:
        im.paste(
            Y,
            (pos[0], 105, pos[0] + a.width, 906),
            Image.fromarray(np.where(abs(field - t) < 0.014, m, 0).astype("uint8")),
        )
        d = ImageDraw.Draw(im)
        rd = random.Random(17)
        for _ in range(1400):
            xx = rd.randrange(a.width)
            yy = rd.randrange(801)
            wind = rd.uniform(-0.6, 1)
            l = rd.randrange(2, 9)
            v = (t - field[yy, xx]) * 4
            if m[yy, xx] > 120 and 0 < v < 1:
                X = pos[0] + xx + int(v * wind * 191)
                Y0 = 105 + yy - int(212 * v * v)
                if abs(X - x) < 447 and Y0 > 65:
                    d.rectangle((X, Y0, X + l * (1 - v), Y0 + l * 0.7), fill=color)


def shatter(im, img, t, st):
    rng = random.Random(st)
    w, h = img.size
    bg = Image.new("RGB", (w, h), RED if st > 1200 else SEA)
    d = ImageDraw.Draw(bg)
    for j in range(5):
        for i in range(9):
            l = i * 214
            y = j * 134
            lag = 0.38 * (abs(i - 4) / 4) + rng.random() * 0.22
            v = cap((t - lag) / 0.64)
            vx = rng.uniform(-110, 110)
            vy = rng.uniform(-190, 65)
            spin = rng.uniform(-62, 62)
            if v > 0.98:
                continue
            part = img.crop((l, y, l + 214, y + 134))
            if v == 0:
                bg.paste(part, (l, y))
                continue
            if v > 0.71 and (i + j) % 3 == 1:
                part = ImageOps.invert(part)
            part = part.convert("RGBA").rotate(
                spin * v * v, Image.Resampling.BICUBIC, expand=True
            )
            bg.paste(
                part,
                (
                    int(l + 107 - part.width / 2 + vx * v),
                    int(y + 67 - part.height / 2 + vy * v + 630 * v * v),
                ),
                part,
            )
    im.paste(bg, (0, 0))


@functools.lru_cache(2)
def grain(n):
    m = Image.new("L", (44, 44))
    txt(m, 22, 22, "砂", n, 255)
    return m


from physics import simulate

traces = simulate()


def sand(im, cx, cy, e):
    for j, (x, y) in enumerate(traces[e]):
        l = round(cx + x) - 22
        t = round(cy + y) - 22
        moving = e and abs(traces[e - 1, j, 1] - y) > 20
        im.paste("#ff3e49", (l, t, l + 44, t + 44), grain(23 if moving else 27))


def portrait_intro(e):
    im = Image.new("RGB", (1920, 1080), INK)
    d = ImageDraw.Draw(im)
    circ(d, 1000, 510, 456, RED)
    for i in range(3):
        r = 475 + i * 11
        d.arc(
            (1000 - r, 510 - r, 1000 + r, 510 + r),
            178 + e * 3 + i * 40,
            349 + e * 3 + i * 40,
            PEACH,
            2,
        )
    inkprint(im, "slant", 926, 1284, 1250, INK, P)
    return im


def caption_spec(f):
    a = keys[bisect.bisect_right(keys, f) - 1]
    st, en = track(f)
    typ, kk, p, side, tag, z = shots[st]
    line = next((s for b, c, s in subs if b <= a < c), "")
    if not line:
        return None
    cx = 960
    available = 1360
    if (
        typ
        in (
            "day",
            "shutter",
            "mouth",
            "idol",
            "city",
            "vacancy",
            "bloom",
            "air",
            "army",
            "holes",
            "search",
        )
        or st == 999
    ):
        cx = 388 if side or st == 1388 else 1532
        available = 670
    if st in (634, 999):
        cx = 1532
    if typ == "twins":
        available = 442
    if typ == "sandglass":
        cx = 1454
        available = 580
    if st in (3104, 1150):
        cx = 1640
        available = 472
    coords, new = motion[a]
    width = 2 * (960 - coords[0]) + 55
    scale = min(1, available / (width + 12))
    if st == 2630:
        return (
            a,
            line,
            [960 + (i - 3.5) * 49 for i in range(8)]
            + [960]
            + [960 + (i - 2.5) * 49 for i in range(6)],
            new,
            42,
            cx,
        )
    return (
        a,
        line,
        [round(cx + (x - 960) * scale) for x in coords],
        new,
        round(45 * scale),
        cx,
    )


@functools.lru_cache(32)
def cnfont(n):
    return cn.font_variant(size=n)


def picture(f):
    im = artwork(f)
    spec = caption_spec(f)
    if not spec:
        return im
    a, line, xs, new, n, cx = spec
    # Place the translation directly on the lyric field. The full phrase sets its advance.
    y = 1004
    d = ImageDraw.Draw(im)
    sample = im.getpixel((cx, y))
    light = sum(sample) > 436
    fg = INK if light else P
    mark = RED if light else Y
    r = n // 2 + 4
    for i, ch in enumerate(line):
        if ch == "　":
            continue
        x = xs[i]
        if track(f)[0] == 2630:
            y = 957 if i < 8 else 1014
        if i >= new:
            d.rectangle((x - r, y - r, x + r, y + r), mark)
        d.text(
            (x, y),
            ch,
            font=cnfont(n),
            anchor="mm",
            fill=(P if light else INK) if i >= new else fg,
        )
    if track(f)[0] == 2630:
        return im
    for x, sign in [(xs[0] - r - 12, -1), (xs[len(line) - 1] + r + 12, 1)]:
        d.line((x, y, x + sign * min(24, n), y), mark, 3)
    return im


@functools.lru_cache(2)
def icon(scale):
    from refs import files, root

    if files[2].exists():
        src = Image.open(files[2]).convert("RGB")
    else:
        src = Image.new("RGB", (1304, 2048))
        src.paste(Image.open(root / "grace.webp"), (550, 115))
    # Trace the cover's key light, collar, ribbon and outside contour at print resolution.
    path = [
        (274, 584),
        (285, 494),
        (276, 456),
        (277, 441),
        (292, 422),
        (301, 421),
        (291, 419),
        (306, 397),
        (304, 401),
        (295, 398),
        (303, 383),
        (322, 363),
        (326, 356),
        (338, 327),
        (344, 319),
        (354, 313),
        (364, 308),
        (355, 284),
        (350, 279),
        (340, 281),
        (330, 280),
        (324, 275),
        (321, 266),
        (322, 261),
        (318, 256),
        (319, 252),
        (316, 249),
        (318, 245),
        (314, 234),
        (308, 226),
        (305, 209),
        (308, 202),
        (306, 181),
        (300, 184),
        (298, 171),
        (295, 166),
        (295, 181),
        (301, 207),
        (296, 199),
        (291, 180),
        (290, 159),
        (292, 140),
        (297, 121),
        (303, 109),
        (311, 99),
        (329, 84),
        (338, 75),
        (352, 69),
        (369, 65),
        (391, 64),
        (410, 67),
        (426, 72),
        (448, 85),
        (463, 98),
        (473, 113),
        (477, 129),
        (479, 142),
        (478, 166),
        (473, 193),
        (466, 215),
        (460, 226),
        (445, 245),
        (454, 248),
        (463, 255),
        (468, 269),
        (469, 292),
        (478, 310),
        (484, 331),
        (489, 357),
        (495, 381),
        (496, 404),
        (490, 448),
        (484, 483),
        (477, 510),
        (469, 523),
        (468, 542),
        (472, 581),
        (472, 597),
        (450, 608),
        (375, 606),
        (300, 591),
    ]
    m = Image.new("L", src.size)
    ImageDraw.Draw(m).polygon(
        [(round(x * src.width / 611), round(y * src.height / 960)) for x, y in path],
        255,
    )
    rect = (550, 115, 1070, 1250)
    size = (round(520 * scale), round(1135 * scale))
    m = m.filter(ImageFilter.MinFilter(5))
    # Retain the original cover rim light. Work on the native pixel grid after
    # the garment matte's erosion, never applying it to the profile.
    region = (606, 303, 773, 624)
    patch = m.crop(region)

    def curve(points):
        result = [points[0]]
        for c1, c2, end in zip(points[1::3], points[2::3], points[3::3]):
            start = result[-1]
            for v in np.linspace(0, 1, 90)[1:]:
                result.append(
                    tuple(
                        (1 - v) ** 3 * a
                        + 3 * v * (1 - v) ** 2 * b
                        + 3 * v * v * (1 - v) * c
                        + v**3 * d
                        for a, b, c, d in zip(start, c1, c2, end)
                    )
                )
        return result

    contour = curve(
        [
            (618, 303),
            (616, 344),
            (613, 394),
            (643, 448),
            (642, 438),
            (616, 384),
            (640, 319),
            (635, 350),
            (633, 381),
            (651, 387),
            (647, 387),
            (644, 385),
            (641, 384),
            (646, 393),
            (649, 390),
            (654, 394),
            (651, 395),
            (647, 394),
            (645, 392),
            (646, 396),
            (649, 397),
            (654, 399),
            (653, 407),
            (654, 419),
            (656, 427),
            (651, 425),
            (649, 425),
            (646, 424),
            (649, 427),
            (652, 428),
            (656, 429),
            (655, 433),
            (653, 435),
            (653, 439),
            (650, 451),
            (650, 469),
            (655, 485),
            (661, 511),
            (679, 540),
            (685, 565),
            (690, 581),
            (691, 600),
            (717, 600),
            (729, 601),
            (742, 597),
            (753, 594),
            (754, 606),
            (761, 616),
            (766, 624),
        ]
    )
    factor = 6
    hi = Image.new("L", (patch.width * factor, patch.height * factor))
    ImageDraw.Draw(hi).polygon(
        [
            ((x - region[0]) * factor, (y - region[1]) * factor)
            for x, y in contour + [(780, 624), (780, 303)]
        ],
        255,
    )
    corrected = hi.resize(patch.size, Image.Resampling.LANCZOS)
    ramp = Image.new("L", patch.size, 255)
    for row in range(18):
        for j in (row, patch.height - 1 - row):
            ImageDraw.Draw(ramp).line((0, j, patch.width, j), round(255 * row / 18))
    patch.paste(corrected, (0, 0), ramp)
    m.paste(patch, region)
    m = m.crop(rect).resize(size, Image.Resampling.LANCZOS)

    m = m.filter(ImageFilter.GaussianBlur(0.7))
    a = src.crop(rect).resize(size, Image.Resampling.LANCZOS)
    return (
        ImageOps.colorize(
            a.convert("L"),
            "#08132a",
            "#fff4d3",
            mid="#425780",
            blackpoint=17,
            whitepoint=202,
            midpoint=69,
        ),
        m,
    )


def divine(im, f, a):
    d = ImageDraw.Draw(im)
    t = f - 4551
    night = "#101e39"
    gold = "#efbf66"
    ivory = "#fff2cc"
    d.rectangle((0, 0, 1919, 1079), night)
    cx, cy = 1372, 394
    if t >= 76:
        fg, m = icon(2.55)
        im.paste(fg, (106, -360), m)
        box(im, (1209, 0, 1920, 1080), P)
        txt(im, 1564, 482, "神", 381, INK)
        txt(im, 1564, 777, "A S A", 40, INK, 1)
        return
    q = cap(t / 18)
    r = round(345 - 46 * (1 - q) ** 2)
    for j in range(144):
        ang = j * pi / 72
        length = (147 if j % 12 == 0 else 78 if j % 3 == 0 else 36) + 10 * cos(
            j * pi / 6 + t * 0.085
        )
        if t < 12 and j % 12 > t:
            continue
        d.line(
            (
                cx + (r + 24) * cos(ang),
                cy + (r + 24) * sin(ang),
                cx + (r + length) * cos(ang),
                cy + (r + length) * sin(ang),
            ),
            gold if j % 3 == 0 else "#88795c",
            3 if j % 12 == 0 else 1,
        )
    circ(d, cx, cy, r, gold)
    for rr in [r - 15, r + 11, r + 19, r + 85]:
        d.ellipse(
            (cx - rr, cy - rr, cx + rr, cy + rr),
            outline=ivory if rr < r else gold,
            width=2,
        )
    for j in range(12):
        ang = pi * j / 6
        r0 = r + 85
        X = cx + r0 * cos(ang)
        Z = cy + r0 * sin(ang)
        poly(d, [(X, Z - 10), (X - 5, Z), (X, Z + 10), (X + 5, Z)], ivory)
    if t >= 19:
        txt(im, 901, 515, "神", 553, ivory)
    fg, m = icon(1.23)
    im.paste(fg, (1062, 97), m)
    for i in range(32):
        X = 722 + (i * 317) % 1123
        Z = 1050 - (i * 157 + t * (i % 3 + 1) * 0.62) % 1030
        if 1080 < X < 1685:
            continue
        rr = 2.5 + 2 * sin(t * 0.11 + i)
        circ(d, X, Z, rr, gold)
    smallcard(im, a, 1, ivory)


def artwork(f):
    a = keys[bisect.bisect_right(keys, f) - 1]
    st, en = track(f)
    typ, kk, p, side, tag, z = shots[st]
    if st == 2710:
        im = framed("aeye", 1920, 1080, K, R).copy()
        for xx, yy in [(447, 460), (1340, 526)]:
            box(im, (xx - 173, yy - 171, xx + 173, yy + 171), INK)
            txt(im, xx, yy, "目", 271, P)
        return im
    if 4514 <= f < 4551:
        im = Image.new("RGB", (1920, 1080), P)
        fg, m = icon(3.3)
        panel = Image.new("RGB", (1160, 1080), "#efbf66")
        panel.paste(fg, (-133, -557), m)
        if f >= 4542:
            panel = ImageOps.colorize(panel.convert("L"), INK, "#f5e1ae")
        im.paste(panel, (760, 0))
        smallcard(im, a, 1, INK)
        return im
    if 4551 <= f < 4646:
        im = Image.new("RGB", (1920, 1080))
        divine(im, f, a)
        return im
    if st == 17:
        return portrait_intro(f - st)
    if len(typ) == 1:
        result = legacy(f)
        if st in (1638, 3434, 4627, 5226):
            dt = (f - st) / (en - st)
            windowlight(result, kk, 710 if side else 0, 1210, 1080, dt, st)
        if st in (298, 4795, 5394):
            # Register the paired identities on successive beats.
            for index in range(2):
                delay = f - st - index * 5
                xx = 150 if not index else (1097 if st == 298 else 1769)
                if delay < 0:
                    result.paste(
                        framed(kk.split()[index], 954, 1080, "#2d3042", "#817887"),
                        (966 * index, 0),
                    )
                elif delay < 14:
                    dr = ImageDraw.Draw(result)
                    for j in range(3):
                        radius = 121 + delay * 7 + j * 9
                        dr.arc(
                            (xx - radius, 919 - radius, xx + radius, 919 + radius),
                            185 + delay * 10 + j * 30,
                            317 + delay * 10 + j * 30,
                            RED if index else B,
                            3,
                        )
        return result
    e = f - st
    u = e / (en - st)
    q = cap(u * 1.2)
    phase = pi * 2 * u
    names = kk.split()
    k = names[0]
    h = 1080
    im = Image.new("RGB", (1920, 1080), INK)
    d = ImageDraw.Draw(im)
    x = 1360 if side else 560

    def frame(key, w, h, light=P, dark=INK, z=1):
        return framed(key, w, h, dark, light, z)

    def blank(c):
        box(im, (0, 0, 1919, 1079), c)

    def line(c=P):
        smallcard(im, a, side, c)

    def label(t, c=P):
        txt(im, 960, 538, t, 74, c)

    if typ == "lens":
        key = names[int(u >= 0.50)]

        if 0.39 <= u < 0.50:
            blank(RED)
            txt(im, 960, 540, tag, 558, P)
        elif key == "pair":
            blank(P)
            im.paste(frame(key, 1190, 1080), (365, 0))
        else:
            im.paste(frame(key, 1920, 1080, PEACH if u >= 0.5 else P))
            if e < 4:
                im.paste(ImageOps.invert(im))
    elif typ == "echo":
        blank(P)
        for j, name in enumerate(names):
            xx = j * 960
            if (j == 0 and f < 1276) or (j == 1 and f >= 1276) or f >= 1295:
                fill(im, name, (xx, 0, 960, 688), INK, P if not j else PEACH)
            else:
                box(im, (xx, 0, xx + 959, 687), SEA if j == 0 else RED)
                txt(im, xx + 480, 344, "朝夜"[j], 415, P)
        lyric(im, a, 960, 830, 1760, INK)
    elif typ == "amulet":
        blank("#efca88")
        idx = 0 if f < 4833 else 1 if f < 4876 else 2
        if idx == 1:
            fill(im, names[1], (448, 0, 1024, 694), INK, P)
            for xx in (222, 1698):
                for yy in (115, 347, 578):
                    txt(im, xx, yy, "愛", 178, INK)
        else:
            for j in range(3):
                fill(
                    im,
                    names[idx],
                    (640 * j, 0, 640, 694),
                    INK if j == 1 else D,
                    P if j == 1 else "#e99375",
                    1 if j == 1 else 1.65,
                )
        lyric(im, a, 960, 831, 1760, INK)
    elif typ == "letter":
        blank(RED)
        mask = Image.new("L", im.size)
        txt(mask, 480, 540, "愛", 944, 255)
        txt(mask, 1440, 540, "命", 944, 255)
        im.paste(frame(k, 1920, 1080), mask=mask)
        if u > 0.54:
            im.paste(frame(k, 1920, 1080).crop((0, 380, 1920, 636)), (0, 380))
        elif u > 0.21:
            for j in range(5):
                theta = phase * 0.20 + j * 0.1
                r = 315 + 25 * j
                d.arc(
                    (960 - r, 540 - r, 960 + r, 540 + r),
                    int(theta * 90),
                    int(theta * 90 + 110),
                    P,
                    3,
                )
    elif typ == "doorway":
        # A fixed panel behind an aperture, with a shadow cast towards the viewer.
        if st == 634 and f >= 672:
            fill(im, "sleep", (0, 248, 1034, 488), INK, ICE)
            box(im, (0, 742, 1034, 752), RED)
        else:
            cx = 522
            top = 82
            bt = 750
            if st == 634:
                t = cap((e - 5) / 33)
                w = round(312 - 232 * t * t * (3 - 2 * t))
                panel = frame(k, 624, 668, P)
            else:
                t = cap((e - 6) / 63)
                w = round(416 * (1 - t) ** 1.6)
                panel = frame(k, 832, 668, P)
            if w:
                hw = panel.width // 2 if st == 634 else round(416 - 126 * t)
                im.paste(panel.crop((hw - w, 0, hw + w, 668)), (cx - w, top))
                foot = cx - 426
                poly(
                    d,
                    [
                        (cx - w, bt),
                        (cx + w, bt),
                        (foot + 1.32 * w, h),
                        (foot - 1.32 * w, h),
                    ],
                    "#c4a072",
                )
                if w > 7:
                    r = min(43, round(w * 0.43))
                    poly(
                        d,
                        [
                            (cx - r, bt),
                            (cx + r, bt),
                            (foot + 1.25 * r, h),
                            (foot - 1.25 * r, h),
                        ],
                        INK,
                    )
        line()
    elif typ == "day":
        blank("#e9e1cf")
        cx = 1305
        cy = 831 - 85 * int(6 * q)
        circ(d, cx, cy, 302, Y)
        d.line((701, 810, 1920, 810), K, 3)
        for i in range(8):
            xx = 710 + i * 168
            floor = 750 - (i * 101) % 200
            box(im, (xx, floor, xx + 156, 966), SEA)
            for j in range(6):
                for r in range(6):
                    if (r * 19 + j + i) % 4 == 0:
                        box(
                            im,
                            (
                                xx + 13 + 22 * j,
                                floor + 17 + 32 * r,
                                xx + 24 + 22 * j,
                                floor + 31 + 32 * r,
                            ),
                            P,
                        )
        inkprint(im, "window", 1350, h, 854, K, "#d3bba1")
        # Slanted morning light crosses only the building and figure.
        layer = im.crop((700, 0, 1920, h))
        shadow = Image.new("L", layer.size)
        dx = int(392 * (1 - cos(pi * cap((u - 0.12) / 0.70))) / 2)
        g = ImageDraw.Draw(shadow)
        for offset in (84, 573, 1062):
            X = offset + dx
            poly(g, [(X, 0), (X + 49, 0), (X - 374, h), (X - 423, h)], 58)
        im.paste(SEA, (700, 0, 1920, h), shadow.filter(ImageFilter.GaussianBlur(5)))
        for i in range(2):
            xx = 812 + 854 * i
            box(im, (xx, 0, xx + 22, h), INK)
        if u > 0.50:
            for i in range(6):
                xx = 910 + i * 114 + 145 * u
                yy = 320 - i * 28 + 32 * sin(i)
                v = 15 * cos(phase * 3 + i)
                d.line((xx - 23, yy - v, xx, yy, xx + 23, yy - v), INK, 5)
        line(SEA)
    elif typ == "shutter":
        windowlight(im, k, 814, 1106, h, u, st)
        line()
    elif typ == "loop":
        count = 1 if u < 0.29 else 2 if u < 0.52 else 4 if u < 0.76 else 6
        if st == 3945:
            count = [1, 2, 3, 4, 3, 1][min(5, int(u * 6))]
        if st == 774 and u > 0.82:
            count = 1
        w = 1920 // count
        ht = 660 // count
        for i in range(count**2):
            xx = i % count * w
            yy = i // count * ht
            special = i == int(u * count**2)
            im.paste(
                frame(k, w - 4, ht - 4, PEACH if special and count > 1 else ICE),
                (xx, yy),
            )
        if st == 3104:
            pic = im.crop((0, 0, 1920, 660))
            blank(INK)
            im.paste(pic.resize((1392, 483)), (0, 245))
            lyric(im, a, 1655, 475, 440, P)
        else:
            lyric(im, a, 960, 800, 1740, P)
    elif typ == "fold":
        split = round(655 + 580 * cap((u - 0.26) * 2.3)) if st == 838 else 960
        for i, name in enumerate(names):
            img = frame(name, 1920, 628, P if not i else PEACH)
            mask = Image.new("L", img.size)
            poly(
                ImageDraw.Draw(mask),
                [(0, 0), (split + 200, 0), (split - 200, 628), (0, 628)],
                255,
            )
            im.paste(img, (0, 0), mask if not i else ImageOps.invert(mask))
        d.line((split + 200, 0, split - 200, 628), RED, 9)
        if cuts[a][1] == "v":
            # Keep the entire vertical phrase out of the diagonal.
            scene = im.crop((0, 0, 1920, 628))
            blank(P)
            im.paste(scene.resize((1420, 466)), (0, 251))
            lyric(im, a, 1660, 471, 500, INK)
        else:
            lyric(im, a, 960, 792, 1740, P)
    elif typ == "twins":
        blank(P)
        if st == 2630:
            # Refuse the gaze at the second vocal onset.
            chosen = names[2:] if f < 2667 else names[:2]
        else:
            chosen = names
        for i, key in enumerate(chosen):
            xx = 1220 * i
            img = frame(key, 700, h, ICE if i else PEACH)
            if st == 2630 and f >= 2667:
                img = ImageOps.mirror(img)
            im.paste(img, (xx, 0))
            if st == 2630:
                width = round(376 * max(0, 1 - abs(u - 0.5) * 5.4))
                if width:
                    for y in (0, h - width):
                        box(im, (xx, y, xx + 699, y + width), INK)
                if u > 0.79:
                    cy = 562 if not i else 319
                    hh = round(23 + 116 * cap((u - 0.79) * 8))
                    box(im, (xx, cy - hh, xx + 699, cy + hh), RED)
        lyric(im, a, 957, 480, 519, INK, True)
    elif typ == "mouth":
        if st == 1388:
            blank(RED)
            fill(im, "shh", (730, 0, 1190, h), INK, P)
            if e >= 34:
                fill(im, "lips", (797, 601, 1123, 284), INK, Y)
                box(im, (797, 885, 1919, 990), INK)
                for i in range(min(7, 1 + (e - 34) // 4)):
                    txt(im, 881 + 157 * i, 937, "笑", 63, P)
            lyric(im, a, 381, 479, 732, WHT, True)
        else:
            blank(P)
            name = names[0 if f < 4147 else 1 if f < 4191 else 2]
            fill(im, name, (0, 0, 1170, h), INK, P if f < 4191 else PEACH)
            if f >= 4191:
                for j in range(3):
                    yy = 670 + j * 90
                    box(im, (0, yy, 1170, yy + 85), INK)
                    if f >= 4191 + j * 7:
                        txt(im, 560, yy + 44, "嘘" * (j * 4 + 1), 57, RED)
            lyric(im, a, 1547, 478, 730, INK, True)
    elif typ == "idol":
        god = tag == "神"
        last = st >= 4500
        bg, fg, accent = (P, INK, Y) if god else (RED, P, INK)
        blank(bg)
        xx = 1330 if side else 560
        cutin = st + 37 if st != 1525 else 1563
        if f < cutin:
            key = names[1]
            paper = ICE if god else PEACH
            fill(
                im,
                key,
                (xx - 542, 0, 1084, h),
                INK if e >= 6 else RED,
                paper,
                1.64 if 14 <= e < 22 else 1,
            )
        else:
            v = (f - cutin) / (en - cutin)

            for j in range(16):
                ang = j * pi / 8 + v * (1 if god else -1)
                ri = 238 + int(105 * sin(pi * v))
                drawx = xx + ri * cos(ang)
                drawy = 457 + ri * sin(ang)
                if god:
                    length = 130 + 86 * cos(ang * 4 + v * 5)
                    d.line(
                        (
                            drawx,
                            drawy,
                            drawx + length * cos(ang),
                            drawy + length * sin(ang),
                        ),
                        accent,
                        width=17 if j % 2 else 4,
                    )
                else:
                    aa = ang + 0.12 + v * 0.16
                    poly(
                        d,
                        [
                            (drawx, drawy),
                            (xx + 565 * cos(ang), 457 + 565 * sin(ang)),
                            (xx + 478 * cos(aa), 457 + 478 * sin(aa)),
                        ],
                        accent,
                    )
            circ(d, xx, 457, 326, accent if god else D)
            if last:
                for j in range(1, 5):
                    rad = round(145 + ((j * 82 + v * 202) % 330))
                    d.ellipse(
                        (xx - rad, 457 - rad, xx + rad, 457 + rad), outline=fg, width=3
                    )
            if v > 0.24:
                txt(im, xx + (-210 if side else 210), 477, tag, 820, fg)
            style = "black" if v < 0.085 else "mark" if k == "slant" else "ink"
            inkprint(
                im,
                k,
                xx,
                h,
                884,
                INK,
                Y if god and last else "#ffe3af" if god else PEACH,
                style,
                v,
            )
        line(fg)
    elif typ == "city":
        blank(P if not side else RED)
        ink = SEA if not side else "#eb8673"
        start = 780 * side
        d.rectangle((start, 0, start + 1140, h), ink)
        if u < 0.5:
            key = names[1]
            fill(im, key, (start, 0, 1140, h), INK, ICE if not side else PEACH)
            for i in range(6):
                b0 = int(start + i * 190)
                length = h if u > 0.064 * i else 0
                if length:
                    box(im, (b0, 0, b0 + 7, length), RED if not side else P)
        else:
            for i in range(13):
                left = start + i * 88
                top = h - int(int(u > 0.51 + i % 4 * 0.065) * (400 + 170 * sin(i * 14)))
                box(im, (left, top, left + 83, h), INK if not side else RED)
                for j in range(7):
                    if (j + i) % 3:
                        box(
                            im,
                            (
                                left + 32,
                                top + 20 + j * 42,
                                left + 46,
                                top + 38 + j * 42,
                            ),
                            Y,
                        )
            inkprint(im, k, x, h, 914, INK, P if not side else PEACH)
        line(INK if not side else P)
    elif typ == "memory":
        first = st == 1825
        # The same picture box returns emptied in the next line.
        blank("#e6bb74")
        box(im, (258, 34, 1662, 716), INK)
        key = names[0 if u < 0.4 else 1 if u < 0.67 else 2]
        w = 1380 if key == "cat" else 760
        im.paste(frame(key, w, 660, P), (960 - w // 2, 45))
        if u >= 0.67:
            for i in range(5):
                r = 90 + 46 * i
                d.arc(
                    (960 - r, 376 - r, 960 + r, 376 + r),
                    int(-100 + 330 * u) + i * 18,
                    int(-99 + 330 * u) + i * 18 + int(665 * (u - 0.67)),
                    RED,
                    3,
                )
        lyric(im, a, 960, 833, 1742, INK)
    elif typ == "vacancy":
        blank(P if side else INK)
        fg = INK if side else P
        box(im, (x - 450, 60, x + 450, 906), SEA if side else RED)
        disperse(im, k, x, u, P if side else PEACH)
        if u > 0.92:
            txt(im, x, 483, "空", 92, P)
        line(fg)
    elif typ == "empty":
        blank(P)
        if u < 0.55:
            fill(im, k, (535, 0, 850, h), INK, ICE)
        elif u < 0.68:
            blank(RED)
            txt(im, 960, 509, "空", 660, P)
        else:
            txt(im, 960, 509, "空", 76, INK)
    elif typ == "kaleido":
        if u < 0.78:
            im = mosaic(k, u if st in (2117, 5045) else 1 - u)
            d = ImageDraw.Draw(im)
            if u > 0.59:
                im = Image.blend(
                    im, Image.new("RGB", im.size, P), 0.84 * cap((u - 0.59) / 0.19)
                )
                d = ImageDraw.Draw(im)
            circ(d, 960, 540, 102, INK)
            txt(im, 960, 540, tag, 106, P)
        else:
            blank(RED if u < 0.87 else P)
            txt(im, 960, 540, tag, 106 if u < 0.87 else 741, P if u < 0.87 else INK)
    elif typ == "bloom":
        blank("#edd2a3")
        x = 1346
        if st == 2430:
            fill(im, k, (987, 0, 730, h), D, "#f7ca93")
        else:
            fill(im, k, (940, 0, 852, h), INK, ICE)
        v = cap((u - 0.38) * 1.9) if st == 2430 else 1 - u if st == 2493 else 0
        for j in range(9):
            cx = 902 + 105 * j
            cy = 934 - (j * 97) % 180
            rad = (15 + (j * 11) % 39) * v
            if st == 2430 and (u < 0.29 or j in (3, 4, 5)):
                continue
            dy = 0 if st == 2430 else int(u * 330)
            d.line((cx, h, cx - 23, cy + dy), D, 3)
            for a0 in range(5):
                ang = a0 * 2 * pi / 5 + u
                circ(
                    d,
                    cx - 23 + rad * cos(ang),
                    cy + dy + rad * sin(ang),
                    rad * 0.77,
                    RED,
                )
            circ(d, cx - 23, cy + dy, 6, INK)
        if st != 2430:
            for j in range(48):
                xx = 910 + j * 19
                yy = int((j * 73 + u * 790) % 961)
                circ(d, xx, yy, 4 + (j % 5), D)
        line(INK)
    elif typ == "air":
        blank(ICE)
        circ(d, 482, 419, 326, P)
        for j in range(9):
            yy = 130 + 82 * j
            d.line(
                [
                    (i, yy + round(31 * sin(i * 0.008 - phase + j * 0.4)))
                    for i in range(0, 1141, 10)
                ],
                SEA,
                2,
            )
        inkprint(im, k, 550, h, 882, INK, "#f2d4bd")
        for j in range(10):
            xx = int((100 + j * 169 + 800 * u) % 1120)
            yy = 60 + round(j * 71 + 41 * sin(phase + j))
            dy = 13 * sin(phase * 3 + j)
            d.line((xx - 20, yy - dy, xx, yy, xx + 20, yy - dy), INK, 4)
        line(INK)
    elif typ == "army":
        # A single figure remains still while the shadows advance in time.
        blank("#211720")
        if e < 31:
            fill(im, "ruins", (0, 275, 1192, 421), INK, "#d6c5af")
            box(im, (0, 699, 1192, 704), RED)
        elif e < 64:
            fill(im, "aftermath", (0, 0, 1192, h), INK, "#dcab95")
            mask = Image.new("L", (1192, h))
            md = ImageDraw.Draw(mask)
            for j, b in enumerate((31, 40, 49, 58)):
                if e >= b:
                    xx = 1150 - 315 * j
                    poly(
                        md, [(xx, 0), (xx + 165, 0), (xx - 296, h), (xx - 461, h)], 205
                    )
            im.paste(frame("aftermath", 1192, h, "#5f2935", "#100d17"), (0, 0), mask)
        else:
            fill(im, "back", (0, 0, 1192, h), INK, PEACH)
            if e < 68:
                im.paste(frame("back", 1192, h, RED, INK), (0, 0))
        line()
    elif typ == "holes":
        w = 1096
        fill(im, k, (0, 0, w, h), INK, ICE)
        rand = random.Random(14)
        for j in range(int(32 * u)):
            cx = rand.randrange(1100)
            cy = rand.randrange(960)
            size = rand.randint(35, 155) * cap((u - j / 32) * 7)
            circ(d, cx, cy, size, RED)
            circ(d, cx, cy, max(0, size - 6), INK)
        line()
    elif typ == "break":
        v = cap((u - 0.16) * 1.35)
        w = 1920
        ht = 668
        img = frame(k, w, ht, PEACH if st >= 3178 else ICE)
        rand = random.Random(42)
        box(im, (0, 0, 1919, ht), RED)
        im.paste(img, (0, 0))
        if st == 1150:
            for j in range(16):
                x0 = j * 120
                offset = round(v * v * ht * rand.uniform(-1, 1))
                box(im, (x0, 0, x0 + 119, ht - 1), RED)
                im.paste(img.crop((x0, 0, x0 + 120, ht)), (x0, offset))
        elif u > 0.20:
            shatter(im, img, cap((u - 0.20) / 0.7), st)
        box(im, (0, ht, 1920, 1080), INK)
        if cuts[a][1] == "v":
            tmp = im.crop((0, 0, w, ht))
            blank(INK)
            im.paste(tmp.resize((1330, 463)), (0, 236))
            lyric(im, a, 1625, 475, 500, P)
        else:
            lyric(im, a, 960, 819, 1788, P)
    elif typ == "sandglass":
        fill(im, k, (0, 0, 816, h), INK, PEACH if st == 3621 else ICE)
        cx = 1454
        cy = 478
        for sign in (-1, 1):
            y = cy + sign * 370
            d.line((cx - 334, y, cx + 334, y), P, 7)
            for m in (-1, 1):
                d.line((cx + m * 320, y, cx + 26 * m, cy), P, 3)
        sand(im, cx, cy, e)
        if e < (70 if st == 3621 else 71):
            lyric(im, a, 948, 480, 250, P, True)
        else:
            txt(im, 948, 490, "命", 178, P)
    elif typ == "search":
        key = names[min(2, int(u * 3))]
        fill(im, key, (802, 0, 1118, h), INK, SEA)
        mask = Image.new("L", (1118, h))
        circ(
            ImageDraw.Draw(mask),
            [395, 697, 545][int(3 * u)],
            [405, 538, 448][int(3 * u)],
            300,
            255,
        )
        im.paste(frame(key, 1118, h), (802, 0), mask)
        line()
    else:
        raise ValueError(st)
    return im
