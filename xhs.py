"""Native light pass for HLG and SDR. Soft social prompts appear before the dedication."""

import rolling_code as rc
import ensemble as art
import cv2, numpy as np, math, ctypes as ct
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from wish import smooth

W, H = 1080, 1920
T = rc.TOP

WIDTH = 1302
SIDE = 111
CROP = 1620
back = art.still(0, light=True)
prefix = "XHS_2027_City"


def envelope(t, start, end, fade=0.36):
    return smooth((t - start) / fade) * smooth((end - t) / fade)


def text_mask(msg, size, gap):
    fn = ImageFont.truetype("/System/Library/Fonts/Supplemental/Songti.ttc", size * 3, index=1)
    widths = [size + gap if c != "，" else size * 0.62 for c in msg]
    image = Image.new("L", (int(sum(widths) + 10) * 3, 3 * 98))
    d = ImageDraw.Draw(image)
    x = 5
    for c, a in zip(msg, widths):
        d.text((3 * x, 147), c, font=fn, fill=255, anchor="lm")
        x += a
    return np.array(image.resize((image.width // 3, 98), Image.Resampling.LANCZOS), dtype="f") / 255


wish = text_mask("点亮心愿", 46, 5)
luck = text_mask("收藏好运", 46, 5)
share = text_mask("把这场烟花，送给你惦记的人吧", 45, 2)


def stamp(img, mask, x, y, col, amount):
    h, b = mask.shape
    x = int(x - b / 2)
    y = int(y - h / 2)
    roi = img[y : y + h, x : x + b]
    roi += mask[:, :, None] * np.array(col, dtype="f") * amount


def icon(layer, kind, x, y, r, fill):
    pts = []
    if kind == "heart":
        for a in np.linspace(0, 2 * np.pi, 112):
            pts.append(
                (
                    x + r * np.sin(a) ** 3,
                    y
                    - r
                    * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))
                    / 16
                    - 3,
                )
            )
    else:
        for i in range(10):
            a = np.pi * i / 5
            size = r * (1 if i % 2 == 0 else 0.495)
            pts.append((x + size * np.sin(a), y - size * np.cos(a)))
    pts = np.round(3 * np.array(pts)).astype(np.int32)
    area = np.zeros((layer.shape[0] * 3, layer.shape[1] * 3), dtype=np.uint8)
    cv2.fillPoly(area, [pts], int(fill * 215), lineType=cv2.LINE_AA)
    cv2.polylines(area, [pts], True, 255, 9, cv2.LINE_AA)
    a = (
        cv2.resize(area, (layer.shape[1], layer.shape[0]), interpolation=cv2.INTER_AREA).astype("f")
        / 255
    )
    layer += a[:, :, None] * ([460, 94, 148] if kind == "heart" else [465, 292, 68])


def burn(base, layer, amount):
    cover = cv2.GaussianBlur(
        cv2.dilate(np.clip(layer[:, :, 0] / 120, 0, 1), np.ones((13, 13), np.uint8)), (0, 0), 5
    )
    base *= 1 - 0.86 * amount * cover[:, :, None]
    base += amount * (
        layer
        + 0.32 * cv2.GaussianBlur(layer, (0, 0), 5)
        + 0.18 * cv2.GaussianBlur(layer, (0, 0), 11)
    )


def cue(scene, t):
    # Position symbolic heart and star in open water, not over the app's controls.
    if 2.18 < t < 4.95:
        y = 91 + int(13 * (1 - smooth((t - 2.18) / 0.55)))
        roi = scene[1150:1336]
        layer = np.zeros_like(roi)
        for j, (name, x, mask) in enumerate([("heart", 239, wish), ("star", 586, luck)]):
            start = 2.18 + j * 0.25
            k = envelope(t, start, 4.74 + j * 0.21)
            f = smooth((t - start - 0.41) / 0.38)
            pulse = math.exp(-(((t - start - 0.52) / 0.16) ** 2))
            if k > 0:
                icon(layer, name, x, y, 22 * (1 + pulse * 0.23), f)
                stamp(layer, mask, x + 142, y - 2, (408, 310, 202), 1)
                burn(roi, layer, k)
                layer.fill(0)
    if 5.08 < t < 7.07:
        amount = envelope(t, 5.08, 7.07, 0.39)
        roi = scene[:260]
        layer = np.zeros_like(roi)
        stamp(layer, share, 505, 159 + 12 * (1 - amount), (438, 337, 217), 1)
        # A short glimmer arcs toward the share corner. Never stamps a fake app button.
        u = smooth((t - 5.35) / 1.24)
        for a in np.linspace(max(0, u - 0.61), u, 27):
            pos = (int(848 + 121 * a), int(165 - 65 * a * a + 8 * np.sin(a * 3.14)))
            strength = (1 - (u - a) / 0.64) * min(1, 5 * u)
            cv2.circle(layer, pos, 1, tuple(v * strength for v in (384, 231, 81)), -1, cv2.LINE_AA)
        b = math.sin(u * np.pi)
        for k in (0, 1):
            x = int(848 + 121 * u)
            y = int(165 - 65 * u * u + 8 * math.sin(u * 3.14))
            r = int((8 + 7 * b) * (1 if k else 0.72))
            cv2.line(
                layer,
                (x - r * k, y - r * (1 - k)),
                (x + r * k, y + r * (1 - k)),
                (484, 335, 171),
                2,
            )
        burn(roi, layer, amount)


convert = ct.CDLL(str(Path(__file__).with_name("xhs_light.dylib"))).hlg
convert.argtypes = [ct.c_void_p] * 3
convert.restype = None
