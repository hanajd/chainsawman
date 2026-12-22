from original_cards import *


# Keep the existing visual cuts except for the selected vocal phrases.
def type_line(t, offsets):
    a = round(t * fps)
    _, m, s, p, _, num = cuts[a]
    assert len(offsets) == len(s), (s, len(s), len(offsets))
    for f in list(cuts):
        if a <= f <= round((t + offsets[-1] + 0.05) * fps) and cuts[f][2] == s:
            del cuts[f]
    for j, o in enumerate(offsets):
        put(t + o, m, s, p, j + 1, num, False)


for t in [26.45, 39, 101.37]:
    type_line(t, [0, 0.18, 0.37, 0.57, 0.78, 1.14, 1.37, 1.56, 1.92, 2.12, 2.31])
type_line(113.72, [0, 0.18, 0.37, 0.57, 0.78, 0.98, 1.15, 1.37, 1.56, 1.92, 2.12, 2.31])
type_line(51.68, [0, 0.39, 0.78, 1.17, 1.55, 1.94, 2.33, 2.72])
type_line(57.88, [0, 0.39, 0.78, 1.16, 1.37, 1.55, 1.64, 1.89, 2.29, 2.68])
type_line(132.55, [0, 0.78, 1.15, 1.91, 2.32, 2.7])
type_line(176.93, [0, 0.8, 1.19, 1.94, 2.33, 3.08])
type_line(180.82, [0, 0.39, 0.78])
for t in [63.62, 138.5, 188.27, 213.22]:
    type_line(t, [0, 0.4, 0.78, 1.17, 1.55, 2.34, 3.08, 3.45, 3.88, 4.28])
    type_line(t + 19.23, [0, 0.39, 0.73, 0.98, 1.55, 1.8, 2.0, 2.19, 2.4])
subs = []
cards = dict(cuts)


def seq(times, words):
    fs = [round(t * fps) for t in times]
    assert len(fs) == len(words) + 1
    for a, b, z in zip(fs, fs[1:], words):
        if z:
            subs.append((a, b, z))


seq(
    [26.45, 27.23, 28.01, 29.05, 30.29, 32.29, 34.97, 36.38, 38.21],
    [
        "比方说",
        "，孤独的",
        "夜过去了",
        "还算美好的",
        "早晨来临",
        "明知什么都不会改变",
        "大家却都向着什么",
        "合掌祈祷",
    ],
)
seq(
    [39, 39.78, 40.56, 41.68, 43.18, 44.82],
    ["比方说", "，就这么白白地", "让时间流逝", "那过分亲昵的", "寂静又来了"],
)
seq([45.25, 46.38, 47.95, 50.198], ["糟了！", "世界早已", "结束了"])
seq(
    [51.68, 53.23, 54.81, 57.88, 59.43, 61.058],
    ["那个孩子也好", "，这个孩子也好", "都把不安抛到脑后", "用那蹩脚的", "笑话"],
)

seq(
    [101.37, 102.15, 102.93, 103.96, 107.04, 109.7, 111.18, 112.93],
    [
        "比方说",
        "，在沙漠里",
        "花开了",
        "又结出不幸的种子",
        "反正也长不大",
        "大家都在躲着什么",
        "，纷纷移开视线",
    ],
)
seq(
    [113.72, 114.50, 115.28, 116.4, 119.75],
    ["比方说", "，轻柔的", "风吹过", "悔恨的士兵列队而来"],
)
seq([119.93, 121.13, 122.62, 124.75], ["糟了！", "这颗心早已", "千疮百孔"])
seq(
    [126.39, 129.47, 132.55, 133.7, 135.48],
    ["此刻也有某个地方", "因为种种缘由", "正一点点", "崩坏"],
)

seq([164.53, 166.04, 167.52, 170.14], ["打发时间", "用的", "话题"])
seq([170.77, 172.98, 174.82, 176.42], ["无聊的", "笑声和", "谎言"])
seq(
    [176.93, 178.12, 180.82, 182.29, 183.89, 185.01],
    ["寻找", "，不停地寻找", "因为我", "心里空空如也", "啊"],
)
for t, evil, last in [(63.62, 0, 0), (138.5, 1, 0), (188.27, 0, 1), (213.22, 1, 1)]:

    def edge(m):
        return min(
            f / fps for f, v in cards.items() if t < f / fps < t + 24 and v[1] == m
        )

    seq([t, t + 1.55, edge("one")], ["如果我", "是恶魔的话" if evil else "是神明的话"])
    seq(
        [t + 6.24, t + 7.82, t + 9.36, edge("pair") if last else t + 12.51],
        ["这样的", "世界", "，我绝不会创造"],
    )
    if evil:
        seq([t + 12.51, t + 13.9, edge("sand")], ["生命的", "沙漏"])
    else:
        seq(
            [t + 12.51, t + 13.32, t + 15.08, edge("ring")],
            ["以爱", "为名的", "护身符"],
        )
    seq([t + 17.98, t + 19.23, edge("void")], ["到头来", "里面空空如也"])
subs.sort()
groups = []
for a, b, z in subs:
    ident = cards[a][1:3]
    if not groups or cards[groups[-1][0][0]][1:3] != ident or groups[-1][-1][1] != a:
        groups.append([])
    groups[-1].append((a, b, z))
subs = []
# Each key is a Japanese glyph count on the original card. Keep words intact.
sync = {
    "たとえば孤独な夜が過ぎ": {
        1: "比",
        2: "方",
        3: "说",
        5: "　孤",
        6: "独",
        7: "的",
        8: "夜",
        9: "过",
        10: "去",
        11: "了",
    },
    "たとえば虚しく時が過ぎ": {
        1: "比",
        2: "方",
        3: "说",
        5: "　就这么",
        6: "白白",
        7: "地",
        8: "让时间",
        10: "流逝",
    },
    "たとえば砂漠で花が咲き": {
        1: "比",
        2: "方",
        3: "说",
        5: "　在",
        6: "沙漠",
        7: "里",
        8: "花",
        10: "开",
        11: "了",
    },
    "たとえばやさしく風が吹き": {
        1: "比",
        2: "方",
        3: "说",
        5: "　轻",
        6: "柔",
        8: "的",
        9: "风",
        11: "吹",
        12: "过",
    },
    "あの子もその子も": {
        1: "那",
        2: "个",
        3: "孩子",
        4: "也好",
        5: "　这",
        6: "个",
        7: "孩子",
        8: "也好",
    },
    "いけてないジョークで": {
        1: "用",
        2: "那",
        3: "蹩",
        4: "脚",
        5: "的",
        6: "笑",
        9: "话",
    },
    "壊れ始めてる": {1: "正", 2: "一点点", 3: "崩", 4: "坏"},
    "探し続けるの": {1: "寻", 2: "找", 3: "　不停", 4: "地", 5: "寻", 6: "找"},
    "わたし": {1: "因", 2: "为", 3: "我"},
    "からっぽだったんだ": {1: "里", 2: "面", 3: "空", 4: "空", 5: "如", 6: "也"},
}
for jp, cnword in [("神様", "神明"), ("悪魔", "恶魔")]:
    sync["わたしが" + jp + "だったら"] = {
        1: "如",
        2: "果",
        3: "我",
        5: "是" + cnword[0],
        6: cnword[1],
        7: "的",
        9: "话",
    }
motion = {}
for group in groups:
    first = group[0][0]
    m, jp = cards[first][1:3]
    end = next(f for f in sorted(cards) if f > first and cards[f][1:3] != (m, jp))
    expected = "".join(x[2] for x in group).replace("，", "　")
    if jp in sync:
        steps = [
            (f, sync[jp][cards[f][4]])
            for f in sorted(cards)
            if first <= f < end and cards[f][4] in sync[jp]
        ]
    else:
        steps = [(a, chunk.replace("，", "　")) for a, b, chunk in group]
    line = ""
    advances = [32 if ch == "　" else 55 for ch in expected]
    coords = [
        round(960 - sum(advances) / 2 + sum(advances[:i]) + dx / 2)
        for i, dx in enumerate(advances)
    ]
    for j, (start, new) in enumerate(steps):
        stop = steps[j + 1][0] if j + 1 < len(steps) else end
        old = len(line)
        line += new
        subs.append((start, stop, line))
        # Echo the card's hard cuts with a two-frame reverse-print insert on phrase changes.
        stamp = jp not in sync and stop - start >= 12
        if stamp and start + 2 not in cuts:
            cuts[start + 2] = cards[start]
        for f in cuts:
            if start <= f < stop:
                motion[f] = (coords, old if stamp and f < start + 2 else len(line))
    assert line == expected, (jp, line, expected)
for a, b, z in subs:
    assert a in cards, (a, z)
    assert len(set((v[1], v[2]) for f, v in cards.items() if a <= f < b)) == 1, z


def stamp(f):
    ms = round(1000 * f / fps)
    return "00:%02d:%02d,%03d" % (ms // 60000, ms // 1000 % 60, ms % 1000)


for a, b, _ in subs:
    for f in (a, b):
        if f not in cuts:
            cuts[f] = cuts[max(k for k in cuts if k < f)]
keys = sorted(cuts)
from fonts import chinese_font
cn = chinese_font(47)


def render(f, caption=True):
    t, m, s, p, k, n = cuts[f]
    z = next((z for a, b, z in subs if a <= f < b), "")
    bg, fg = p
    if m == "hey":
        im = draw(t, "blank", s, p, k, n)
        for j in range(k):
            x = 960 + (j - (k - 1) / 2) * 490
            txt(x, 486, "Hey", 254, None, 0)
            txt(x, 674, "0" + str(j + 1), 37, None, 1)
    else:
        im = draw(t, m, s, p, k, n)
    if not caption or not z:
        return im
    assert m != "hey"
    c = {
        "t": "k",
        "p": "k",
        "g": "k",
        "w": {"t": "c", "p": "r"}.get(fg, fg),
        "k": "w",
    }.get(bg, fg)
    d = ImageDraw.Draw(im)
    coords, start = motion[f]
    for i, ch in enumerate(z):
        if ch == "　":
            continue
        x = coords[i]
        if i >= start:
            d.rectangle((x - 26, 992, x + 26, 1047), col(c))
        d.text((x, 1020), ch, font=cn, anchor="mm", fill=col(bg if i >= start else c))
    return im
