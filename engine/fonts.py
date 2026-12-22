import os, glob
from pathlib import Path
from PIL import ImageFont
from functools import lru_cache


@lru_cache(128)
def font(n, latin=0):
    choices = [
        os.getenv("MAD_FONT", ""),
        *glob.glob("/System/Library/Fonts/*明朝*"),
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "C:/Windows/Fonts/msmincho.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simsun.ttc",
    ]
    if latin:
        choices = [
            "/System/Library/Fonts/Supplemental/Times New Roman"
            + (" Italic" if latin == 2 else "")
            + ".ttf",
            *choices,
        ]
    for path in choices:
        if Path(path).is_file():
            return ImageFont.truetype(path, max(1, int(n)))
    raise RuntimeError(
        "Set MAD_FONT to the path of a Japanese CJK .ttf, .otf or .ttc font"
    )


def chinese_font(size):
    # Chinese translations require simplified glyphs absent in many Japanese fonts.
    choices = [
        (os.getenv("MAD_CN_FONT", ""), 0),
        ("/System/Library/Fonts/Supplemental/Songti.ttc", 6),
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", 2),
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 2),
        ("C:/Windows/Fonts/simsun.ttc", 0),
        ("C:/Windows/Fonts/msyh.ttc", 0),
    ]
    for path, index in choices:
        if Path(path).is_file():
            return ImageFont.truetype(path, size, index=index)
    return font(size)
