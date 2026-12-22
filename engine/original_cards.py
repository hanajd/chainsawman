from PIL import ImageOps, Image, ImageFont, ImageDraw, ImageChops
import numpy as np, glob, subprocess, functools, sys, math
from pathlib import Path

W, H = 1920, 1080
fps = 24000 / 1001
pal = dict(
    zip(
        "kwtrpgbsc",
        [
            "17151a",
            "fbf6f2",
            "a99e89",
            "b82231",
            "e86972",
            "e8a12e",
            "486578",
            "66c6ce",
            "702334",
        ],
    )
)


def col(a):
    return "#" + pal[a]


from fonts import font


def txt(x, y, s, n, c=None, l=0):
    f = font(n, l)
    a, b, u, v = f.getbbox(s)
    dr.text((round(x - (a + u) / 2), round(y - (b + v) / 2)), s, col(c or ink), font=f)


def kan(a):
    return "一" <= a <= "龥"


def row(s, x, y, n, g, v=False, num=0, limit=999, c=None):
    for j, a in enumerate(s[:limit]):
        off = (j - (len(s) - 1) / 2) * g
        X = x + (0 if v else off)
        Y = y + (off if v else 0)
        txt(X, Y, a, n, c)
        if num and kan(a):
            txt(
                X + (n * 0.85 if v else 0),
                Y + (0 if v else n * 0.8),
                f"{num:02}",
                max(20, n * 0.285),
                c,
                1,
            )
            num += 1
    return num


rom = dict(
    zip(
        "世界終夜朝神悪愛命砂空花種穴心壊虚嘘時風手目守孤独不安名無私光",
        "sekai kai owari yoru asa kami aku ai inochi suna karappo hana tane ana kokoro koware utsuro uso toki kaze te me mamori ko doku fu an na mu watashi hikari".split(),
    )
)


def draw(t, mode, s, p, k, num):
    global dr, ink
    bg, ink = p
    im = Image.new("RGB", (W, H), col(bg))
    dr = ImageDraw.Draw(im)
    if mode in "hv":
        v = mode == "v"
        lines = s.split("/")
        L = max(map(len, lines))
        g = min(188 if not v else 150, (890 if v else 1650) / max(1, L - 0.2))
        n = int(g * (0.76 if v else 0.64))
        if len(lines) > 2:
            n = min(n, 76)
            g = min(g, n * 1.55)
        for j, line in enumerate(lines):
            shift = (j - (len(lines) - 1) / 2) * n * 2.18
            num = row(
                line,
                960 - shift if v else 960,
                540 if v else 520 + shift,
                n,
                g,
                v,
                num,
                999 if k < 0 else max(0, k),
            )
            k = k - len(line) if k < 0 else max(0, k - len(line))
    elif mode == "one":
        txt(960, 465, s, k or 375)
        txt(960, 780, rom.get(s, s) + ".", 45, None, 2)
        txt(960, 851, "(%02d:%02d)" % (t // 60, t % 60), 31, None, 1)
    elif mode == "big":
        txt(960, 540, s, k or 560)
    elif mode == "brand":
        txt(960, 540, "C H A T M O N C H Y", 77, None, 1)
    elif mode == "title":
        row("世界が終わる夜に", 960, 509, 81, 104, True)
        row("第八曲", 1150, 335, 38, 60, True)
        row("一夜篇", 770, 588, 38, 60, True)
        if k:
            txt(
                960,
                1000,
                "作詞　福岡晃子　　　作曲　橋本絵莉子　　　演奏　チャットモンチー",
                30,
            )
    elif mode == "moon":
        x = 960
        y = 540
        r = 315
        dr.ellipse((x - r, y - r, x + r, y + r), col(ink))
        q = int(k * 640)
        dr.ellipse((x - r + q, y - r, x + r + q, y + r), col(bg))
        mask = Image.new("L", (W, H))
        ImageDraw.Draw(mask).text((x, y), s, 255, font=font(161), anchor="mm")
        im.paste(ImageOps.invert(im), mask=mask)
    elif mode == "pair":
        a, b = s
        mid = int(960 + k)
        dr.rectangle((mid, 0, W, H), col(ink))
        txt(mid / 2, 540, a, 330)
        txt((mid + W) / 2, 540, b, 330, bg)
    elif mode == "hey":
        for i in range(k):
            txt(960 + (i - (k - 1) / 2) * 575, 540, "Hey", 276, None, 2)
    elif mode == "ring":
        for i in range(int(k)):
            ang = math.pi * i / 8 - math.pi / 2
            txt(960 + 383 * math.cos(ang), 540 + 383 * math.sin(ang), s[i % len(s)], 68)
        txt(960, 540, s[0], 226)
    elif mode == "sand":
        for i in [-1, 1]:
            dr.line(
                [
                    (650, 540 + i * 400),
                    (1270, 540 + i * 400),
                    (960, 540),
                    (650, 540 + i * 400),
                ],
                col(ink),
                3,
            )
        for i in range(45):
            r = int((math.sqrt(8 * i + 1) - 1) / 2)
            x = (i - r * (r + 1) / 2 - r / 2) * 56
            a = min(1, max(0, (k * 56 - i) / 11))
            txt(
                960 + x * abs(2 * a - 1),
                540 + (-94 - r * 34) * (1 - a) + (98 + r * 33) * a,
                "砂",
                29,
            )
    elif mode == "void":
        for i in range(4):
            x = 960 + (i - 1.5) * 269
            if i < k:
                dr.rectangle((x - 91, 449, x + 91, 631), outline=col(ink), width=3)
            else:
                txt(x, 540, "からっぽ"[i], 185)
    elif mode == "grid":
        for i in range(9):
            for j in range(17):
                if abs(i - 4) + abs(j - 8) >= k:
                    txt(
                        960 + (j - 8) * 110,
                        540 + (i - 4) * 116,
                        s[(i + j) % len(s)],
                        75,
                    )
    elif mode == "line":
        dr.rectangle((0, 540 - k, W, 540 + k), col(ink))
        if k > 80:
            txt(960, 540, s, 125, bg)
    elif mode == "end":
        txt(960, 540, "終", 80)
    return im


cuts = {}
number = 1
d = np.load(Path(__file__).with_name("d.npy"), allow_pickle=False)


def put(t, m="blank", s="", p="kw", k=0, num=0, snap=True):
    if snap and t > 0.1:
        j = round(t * 200)
        a = max(0, j - 13)
        b = j + 13
        t = (
            a
            + np.argmax(
                d[a:b] * np.exp(-(((np.arange(a, min(b, len(d))) - j) / 11) ** 2))
            )
        ) * 0.005 + 0.018
    cuts[round(t * fps)] = (t, m, s, p, k, num)


def lyric(t, s, p="tw", v=False, parts=[]):
    global number
    for u, j in [(t, -1 if not parts else parts[0])] + (parts[1:] if parts else []):
        put(u, "v" if v else "h", s, p, j, number, False)
    number += sum(map(kan, s))


def anim(t, e, m, s, p, vals):
    for u, k in zip(np.linspace(t, e, len(vals), endpoint=False), vals):
        put(u, m, s, p, k, snap=False)


def burst(t, e, s, colors=("rw", "cw", "kw", "bw")):
    for j, a in enumerate(s):
        put(t + (e - t) * j / len(s), "one", a, colors[j % len(colors)])


put(0)
put(0.31, "big", "夜", "kw", 83)
put(0.69, "big", "夜", "kw", 192)
put(1.08, "big", "夜", "kw", 495)
anim(1.48, 3.05, "moon", "夜", "kr", np.linspace(0.08, 1, 18))
put(3.05, "brand", "", "rw")
put(4.58, "h", "世界が終わる夜に", "tw", -1)
put(6.18, "v", "世界が/終わる/夜に", "wt", -1)
anim(7.72, 10.83, "ring", "世界が終わる夜に", "bw", range(1, 17))
put(10.83, "pair", "夜朝", "kw")
put(12.39, "pair", "神悪", "rw")
put(13.95, "pair", "愛命", "wp")
put(15.11, "h", "たとえば孤独な夜が過ぎ/わりと良い朝が来る", "pw", -1)
put(15.9, "v", "たとえば/砂漠で/花が咲き", "wp", -1)
burst(16.67, 19.0, "夜朝花神悪終")
put(19, "brand", "", "rw")
put(19.42, "title", "", "gw")
put(23.65, "title", "", "kw")
anim(25.03, 26.45, "line", "夜", "kw", [2, 8, 32, 91, 210, 465, 540])
lyric(26.45, "たとえば孤独な夜が過ぎ", "tw", False, [4, (27.32, 7), (28.12, 11)])
lyric(29.05, "わりと良い/朝が来る", "wb", True, [5, (30.29, 9)])
lyric(32.29, "どうせ変わりやしないのに", "bw")
lyric(34.97, "みんな何かに/手を合わせてる", "wt", True, [6, (36.38, 13)])
put(38.45, "one", "手", "tw")
lyric(39, "たとえば虚しく時が過ぎ", "tw")
lyric(41.68, "馴れ馴れしい/静寂が来る", "wb", True, [6, (43.18, 11)])
put(44.82)
lyric(45.25, "しまった！", "rw")
lyric(46.38, "もう世界は", "wr")
lyric(47.95, "終わっていた", "kw", True)
burst(50.18, 51.69, "世界終夜")
lyric(51.68, "あの子もその子も", "pw", False, [4, (53.22, 8)])
lyric(54.81, "不安ぶっ/飛ばしてさ", "wp", True)
lyric(57.88, "いけてないジョークで", "kw", False, [3, (58.81, 5), (59.51, 10)])


def hey(t):
    for j in range(3):
        put(t + 0.78 * j, "hey", "", ["rw", "wr", "rw"][j], j + 1)


hey(61.03)


def chorus(t, evil=False, last=False):
    a, b = ("悪魔", "命") if evil else ("神様", "愛")
    p, q = ("kw", "wr") if evil else ("rw", "wc")
    lyric(
        t,
        "わたしが" + a + "だったら",
        p,
        last and False,
        [4, (t + 1.55, 6), (t + 3.08, 10)],
    )
    put(t + 4.7, "one", a[0], q)
    if last:
        burst(t + 5.49, t + 6.24, a[0] + b + "世")
    lyric(
        t + 6.24,
        "こんな世界は/作らなかった" if not last else "こんな世界は作らなかった",
        q,
        not last,
        [3, (t + 7.82, 6), (t + 9.36, 12)],
    )
    if last:
        put(t + 11.7, "pair", a[0] + b, p)
    if evil:
        lyric(t + 12.51, "命の砂時計は", "bw", False, [2, (t + 13.9, 6)])
        anim(
            t + 15.45,
            t + 17.98,
            "sand",
            "",
            "kw" if last else "bw",
            np.linspace(0, 1, 30),
        )
    else:
        lyric(
            t + 12.51,
            "愛という名のお守りは",
            "gw" if not last else "rw",
            False,
            [1, (t + 13.32, 6), (t + 15.08, 10)],
        )
        anim(t + 16.3, t + 17.98, "ring", "愛という名のお守りは", q, range(2, 17, 2))
    lyric(t + 17.98, "結局", p)
    lyric(t + 19.23, "からっぽだったんだ", q, False, [4, (t + 20.82, 9)])
    anim(t + 22.14, t + 24.62, "void", "", p, [0, 1, 2, 3, 4])


chorus(63.62)
anim(88.28, 91.46, "moon", "夜", "bk", np.linspace(1, 0, 28))
put(91.46, "one", "夜", "wb")
put(93.02, "one", "朝", "bw")
anim(94.58, 97.68, "ring", "夜朝", "wt", range(16, 0, -1))
burst(97.68, 100.8, "夜朝時風砂花種空", ("tw", "wt", "bw", "wb"))
put(100.8)
lyric(101.37, "たとえば砂漠で花が咲き", "gw", False, [4, (102.25, 7), (103.03, 11)])
lyric(103.96, "また不幸の/種がなる", "wt", True)
lyric(107.04, "どうせ育ちゃしないから", "tw")
lyric(109.7, "みんな何かに/目をそらしてる", "wb", True, [6, (111.18, 13)])
put(113.02, "one", "目", "bw")
lyric(113.72, "たとえばやさしく風が吹き", "bw")
lyric(116.4, "後悔の/兵隊が来る", "wb", True)
lyric(119.93, "しまった！", "pw")
lyric(121.13, "もう心は", "wp")
lyric(122.62, "穴だらけだ", "kw", True)
anim(124.75, 126.36, "grid", "穴", "kw", range(0, 14))
lyric(126.39, "今もどこかが", "rw")
lyric(129.47, "いろんな/理由で", "wr", True)
lyric(132.55, "壊れ始めてる", "kw")
anim(135.48, 135.85, "grid", "壊", "kr", range(0, 14, 2))
hey(135.86)
chorus(138.5, True)
burst(163.15, 164.55, "命砂空")
lyric(164.53, "暇つぶしできる話題を", "bw", False, [4, (166.04, 7), (167.52, 10)])
lyric(170.77, "くだらない/笑い声と/嘘を", "wb", True, [5, (172.98, 9), (174.82, 11)])
lyric(176.93, "探し続けるの", "bw")
lyric(180.82, "わたし", "kw")
lyric(182.29, "からっぽだから", "kw", False, [4, (183.89, 7)])
anim(185.01, 187.35, "void", "", "kw", [0, 1, 2, 3, 4])
burst(187.35, 188.26, "空虚私")
chorus(188.27, False, True)
chorus(213.22, True, True)
anim(237.86, 241.02, "grid", "空", "kr", range(13, -1, -1))
for i, (s, p) in enumerate(
    zip(
        [
            "たとえば孤独な夜が過ぎ",
            "わりと良い朝が来る",
            "どうせ変わりやしないのに",
            "みんな何かに手を合わせてる",
        ],
        ["tw", "bw", "pw", "rw"],
    )
):
    put(
        241.02 + i * 1.56,
        "h",
        "/".join(
            [
                "たとえば孤独な夜が過ぎ",
                "わりと良い朝が来る",
                "どうせ変わりやしないのに",
                "みんな何かに手を合わせてる",
            ][: i + 1]
        ),
        p,
        -1,
        1,
    )
put(247.26, "v", "わたしが/神様だったら/こんな世界は/作らなかった", "wr", -1)
put(248.81, "h", "愛という名のお守りは", "rw", -1)
put(250.38, "v", "わたしが/悪魔だったら/こんな世界は/作らなかった", "wb", -1)
put(251.95, "h", "命の砂時計は", "bw", -1)
burst(253.49, 256.63, "夜朝神悪愛命空終")
anim(256.63, 259.75, "moon", "朝", "wg", np.linspace(1, 0, 32))
put(259.75, "h", "わりと良い朝が来る", "wt", -1)
put(262.11, "brand", "", "rw")
put(264.06, "title", "", "wk", 1)
put(273.63, "end", "", "wk")
anim(277, 281, "line", "", "wk", np.linspace(1, 540, 36).astype(int).tolist())
put(281)
