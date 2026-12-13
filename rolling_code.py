"""Draw the continuously scrolling Python pane from a decorative text file."""

import io, keyword, math, tokenize
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


W, H = 1080, 1920
TOP = 1344
FPS = 30
HEADER = 58
STEP = 34
SCROLL = 3  # pixels per frame, constant motion from first to last frame
FONT = "/System/Library/Fonts/Menlo.ttc"

# Condensed on-screen code, styled like the Python that renders this film.
SOURCE = Path(__file__).with_name("onscreen_zh.txt").read_text(encoding="utf-8")


def mono(s, bold=False):
    return ImageFont.truetype(FONT, s, index=int(bold))


face = mono(26)
cn = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 26, index=0)
gutter = mono(21)
BG = (10, 14, 23)
panel_h = H - TOP - HEADER


def editor():
    lines = SOURCE.splitlines()
    body = Image.new("RGB", (W, STEP * (len(lines) + 1)), BG)
    draw = ImageDraw.Draw(body)
    colors = {tokenize.STRING: "#9ad6a7", tokenize.COMMENT: "#728598", tokenize.NUMBER: "#ecab76"}
    previous = ""
    for j, line in enumerate(lines):
        y = j * STEP
        draw.text((61, y + 26), str(j + 1), font=gutter, anchor="rs", fill="#52627a")
        if line.strip():
            for pos in range(4, len(line) - len(line.lstrip()) + 1, 4):
                x = 87 + round(face.getlength(" ") * (pos - 4))
                draw.line((x, y, x, y + STEP), fill="#1b2737")
    draw.line((75, 0, 75, body.height), fill="#1c2736")
    for tok in tokenize.generate_tokens(io.StringIO(SOURCE).readline):
        ty, txt, (line, col), (_, stop), raw = tok
        if not txt.strip():
            continue
        fill = colors.get(ty, "#c1cee1")
        if keyword.iskeyword(txt):
            fill = "#fa859b" if txt not in ("True", "False", "None") else "#c6a0fc"
        elif ty == tokenize.NAME:
            if txt[0].isupper():
                fill = "#7ad8cb"
            elif previous == "def" or raw[stop : stop + 1] == "(":
                fill = "#92bffc"
            elif raw[stop : stop + 1] == "=":
                fill = "#e7bc81"
        elif ty == tokenize.OP:
            fill = "#b5a5da" if txt not in "()[],:." else "#a3b3ca"
        previous = txt
        x = 94 + sum(face.getlength(c) if ord(c) < 128 else cn.getlength(c) for c in raw[:col])
        y = (line - 1) * STEP + 26
        for c in txt:
            font = face if ord(c) < 128 else cn
            draw.text((round(x), y), c, font=font, anchor="ls", fill=fill)
            x += font.getlength(c)
        if x >= 1060:
            raise ValueError((line, x, txt))
    return np.asarray(body)


body = editor()
assert body.shape[0] >= (FPS * 12 - 1) * SCROLL + panel_h
bar = Image.new("RGB", (W, HEADER), "#111a29")
d = ImageDraw.Draw(bar)
d.line((0, 0, W, 0), "#2b394e", 2)
d.line((0, HEADER - 1, W, HEADER - 1), "#1a2536", 1)
# Paired blue/yellow marks and tab label
d.rounded_rectangle((31, 13, 51, 30), 4, fill="#65aff1")
d.rounded_rectangle((25, 21, 40, 34), 4, fill="#65aff1")
d.rounded_rectangle((34, 29, 54, 45), 4, fill="#ffcd66")
d.rounded_rectangle((48, 24, 60, 37), 4, fill="#ffcd66")
d.ellipse((36, 16, 39, 19), fill="#13203a")
d.ellipse((46, 39, 49, 42), fill="#13203a")
d.text((79, 38), "wish_tree.py", font=mono(26), anchor="ls", fill="#d1dced")
d.text((1037, 37), "running", font=mono(22), anchor="rs", fill="#91cdb0")
bar = np.array(bar)
fade = np.minimum(1, np.arange(panel_h) / 18).astype("f")[:, None, None]


def code_panel(img, n):
    img[TOP : TOP + HEADER] = bar
    pulse = 0.79 + 0.21 * math.cos(n * 0.15)
    cv2.circle(img, (921, TOP + 29), 6, (92, round(231 * pulse), 158), -1, lineType=cv2.LINE_AA)
    offset = n * SCROLL
    lineblock = img[TOP + HEADER :]
    lineblock[:] = body[offset : offset + panel_h]
    lineblock[:18] = lineblock[:18] * fade[:18] + np.array(BG) * (1 - fade[:18])
