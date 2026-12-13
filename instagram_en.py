"""English typography pass. Keep timing, HLG grading, music and rail clearance."""

from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import instagram as ig
import wish as w
from continuous import art, rc

ig.locale = "en"


def letter(line, width, maxsize, height=98, italic=False):
    fonts = Path("/System/Library/Fonts/Supplemental")
    for size in range(maxsize, 20, -1):
        font = ImageFont.truetype(
            str(fonts / ("Georgia Italic.ttf" if italic else "Georgia.ttf")), size * 3
        )
        l, t, r, b = font.getbbox(line)
        if r - l < 3 * (width - 10):
            break
    im = Image.new("L", (width * 3, height * 3))
    ImageDraw.Draw(im).text(
        ((width * 3 - r - l) // 2, (height * 3 - b - t) // 2), line, 255, font=font
    )
    return np.asarray(im.resize((width, height), Image.Resampling.LANCZOS), dtype="f") / 255


ig.like = letter("Make a wish", 264, 43)
ig.save = letter("Save for luck", 278, 43)
ig.paper = letter("Send this to someone you love", 665, 49)
rc.SOURCE = Path(__file__).with_name("onscreen_en.txt").read_text(encoding="utf-8")
assert rc.SOURCE.isascii()
rc.body = rc.editor()


def greeting():
    obj = art.show.text
    obj.mask = np.pad(
        letter("Wishing you love, wealth & freedom", 1040, 59, 170), ((0, 0), (20, 20))
    )
    obj.halo = cv2.GaussianBlur(obj.mask, (0, 0), 5)
    obj.dim = cv2.GaussianBlur(cv2.dilate(obj.mask, np.ones((24, 24), "uint8")), (0, 0), 10)
    y, x = np.where(obj.mask[::6, ::5] > 0.35)
    rng = np.random.default_rng(2027)
    n = x.size
    obj.bits = np.c_[
        x * 5,
        y * 6 + 1418,
        rng.uniform(1.2, 2.3, (n, 1)) * w.color("ffcf83"),
        [w.index[c, 12] for c in rng.choice(list("+*x.:"), n)],
        rng.uniform(0, 1, n),
        rng.normal(0, 1, n),
    ]


greeting()
