"""Reels and Story layouts for the same continuous-take animation."""

from continuous import art, rc, city_lights, xhs, convert
from wish import smooth
import numpy as np, cv2, math

locale = "zh"
paper = xhs.text_mask("把这场烟花，送给你惦记的人吧", 47, 2)
like = xhs.text_mask("点亮心愿", 41, 3)
save = xhs.text_mask("收藏好运", 41, 3)


def bookmark(layer, x, y, r, k):
    vertices = np.array([[-0.74, -1], [0.74, -1], [0.74, 1], [0, 0.54], [-0.74, 1]]) * r + [x, y]
    m = np.zeros((layer.shape[0] * 3, layer.shape[1] * 3), np.uint8)
    p = np.rint(vertices * 3).astype(np.int32)
    cv2.fillPoly(m, [p], int(220 * k), cv2.LINE_AA)
    cv2.polylines(m, [p], True, 255, 9, cv2.LINE_AA)
    layer += cv2.resize(m, (layer.shape[1], layer.shape[0]), interpolation=cv2.INTER_AREA)[
        :, :, None
    ] * np.array([1.83, 1.26, 0.38])


def prompt(img, t):
    if 4.04 < t < 6.69:
        roi = img[1146:1340]
        layer = np.zeros_like(roi, dtype="f")
        layout = (
            [(174, like, 158), (519, save, 164)]
            if locale == "en"
            else [(216, like, 130), (533, save, 130)]
        )
        for j, (x, txt, shift) in enumerate(layout):
            ts = t - 4.04 - j * 0.26
            if ts <= 0:
                continue
            k = xhs.envelope(ts, 0, 2.36)
            r = 21 * (1 + 0.20 * math.exp(-(((ts - 0.61) / 0.19) ** 2)))
            if j == 0:
                xhs.icon(layer, "heart", x, 96, r, smooth((ts - 0.34) / 0.44))
            else:
                bookmark(layer, x, 96, r, smooth((ts - 0.34) / 0.44))
            xhs.stamp(layer, txt, x + shift, 94, (466, 342, 240), 1)
            xhs.burn(roi, layer, 0.85 * k)
            layer.fill(0)
    if 9 < t < 13.30:
        roi = img[1146:1344]
        layer = np.zeros_like(roi, dtype="f")
        k = xhs.envelope(t, 9, 13.30, 0.4)
        xhs.stamp(layer, paper, 449, 95 + 9 * (1 - k), (493, 366, 210), 1)
        xhs.burn(roi, layer, k)


def guide(sdr, t):
    if not 9.25 < t < 13.3:
        return
    u = smooth((t - 9.25) / 0.89)
    k = xhs.envelope(t, 9.25, 13.3, 0.4)
    tile = sdr[1190:1490, 774:940]
    m = np.zeros((900, 498), np.uint8)

    def point(x, y):
        return (round((x - 774) * 3), round((y - 1190) * 3))

    def curve(v):
        return (802 + 82 * v + 23 * v * v - 5 * np.sin(np.pi * v), 1241 + 149 * smooth(v) + 24 * v)

    v = np.linspace(0, u, 80)
    for a, b in zip(v[:-1], v[1:]):
        cv2.line(
            m, point(*curve(a)), point(*curve(b)), int(100 + 155 * b), round(7 + 9 * b), cv2.LINE_AA
        )
    if u > 0.87:
        dx = smooth((u - 0.87) / 0.13)
        for xx, yy in [(-33, -29), (-40, 13)]:
            cv2.line(
                m, point(*curve(1)), point(907 + dx * xx, 1414 + dx * yy), 255, 15, cv2.LINE_AA
            )
    spark = (t - 9.25) % 1.42 / 1.42
    x, y = curve(min(spark * 1.6, u))
    x = x - 774
    y = y - 1190
    if spark < 0.66:
        for w, h in [(9, 0), (0, 13)]:
            cv2.line(
                m,
                (round(3 * (x - w)), round(3 * (y - h))),
                (round(3 * (x + w)), round(3 * (y + h))),
                255,
                6,
                cv2.LINE_AA,
            )
    a = cv2.resize(m, (166, 300), interpolation=cv2.INTER_AREA).astype("f") / 255
    a = np.clip(
        a + 0.79 * cv2.GaussianBlur(a, (0, 0), 3.4) + 0.45 * cv2.GaussianBlur(a, (0, 0), 9), 0, 1
    )
    tile[:] = np.uint8(tile + (np.array([255, 224, 151]) - tile) * (a * k)[:, :, None])


def prepare(n):
    t = n / 30
    clock = np.interp(
        t,
        [0, 0.87, 1.76, 2.63, 3.53, 4.42, 6.95, 8.7, 10.6, 11.65, 13.4, 14.8, 16.25, 20, 22],
        [0.08, 0.97, 1.58, 2.04, 2.61, 3.04, 3.75, 4.49, 5.62, 6.05, 6.86, 7.94, 9.18, 12, 14],
    )
    raw = art.still(30 * clock, light=True)
    # Original light-field geometry. Add sky above the year for mobile chrome.
    canvas = np.empty((1620, 1302, 3), np.float32)
    canvas[:, 111:-111] = raw[:1620]
    for sign in (1, -1):
        dst = canvas[:, ::-sign][:, :111][:, ::-1]
        src = raw[:1620, ::-sign][:, :111]
        dst[:] = src
        if locale == "en":
            # Never mirror the ends of a long dedication across either side of the harbour.
            water = xhs.back[1390:1620, ::-sign][:, :111]
            amount = np.clip(np.arange(230, dtype="f") / 25, 0, 1)[:, None, None]
            dst[1390:] = water * amount + src[1390:] * (1 - amount)
        ramp = np.clip(np.arange(111, dtype="f") / 18, 0, 1)[None, :, None]
        dst[:1200] = xhs.back[:1200, ::-sign][:, :111] * ramp + src[:1200] * (1 - ramp)
    shore = np.interp(t, [0, 13.8, 14.12, 18.18, 22], [0, 9.91, 10.15, 13.6, 17.42])
    city_lights.glow(canvas, shore)
    width = 986
    height = 1227
    sky = cv2.resize(canvas, (width, height), interpolation=cv2.INTER_AREA)

    def compose(reel):
        left = 1 if reel else 47
        top = 1344 - height
        scene = cv2.copyMakeBorder(sky, top, 0, left, 1080 - width - left, cv2.BORDER_REFLECT_101)
        scene[:top] = np.roll(xhs.back[:top], -203, axis=1) * (0.91 + 0.09 * np.cos(0.9 * t))
        if reel:
            scene[:, 892:] *= (1 - 0.70 * smooth(np.arange(188, dtype="f") / 102))[None, :, None]
            prompt(scene, t)
        rgb = np.empty((1920, 1080, 3), np.uint8)
        rgb[:1344] = np.rint(255 * (1 - np.exp(-scene / 193)))
        rc.code_panel(rgb, n)
        if reel:
            # Status clears the right rail, code fades near the username and caption.
            rgb[1344:1402, 649:812] = rgb[1344:1402, 891:1054].copy()
            rgb[1344:1402, 812:] = rgb[1344:1402, 700:701]
            rgb[1402:, 879:] = (
                rgb[1402:, 879:] * (1 - 0.65 * smooth(np.arange(201) / 87))[None, :, None]
            )
            rgb[1510:] = rgb[1510:] * (1 - 0.74 * smooth(np.arange(410) / 247))[:, None, None]
            guide(rgb, t)
            if 9.25 < t < 13.3:
                # Match the upper part of the preview guide in the HDR light field.
                r = rgb[1190:1344, 774:940].astype("f")
                scene[1190:1344, 774:940] = -193 * np.log(np.maximum(1 - r / 255, 0.001))
        else:
            rgb[1650:] = rgb[1650:] * (1 - 0.63 * smooth(np.arange(270) / 190))[:, None, None]
        hlg = np.empty((2880, 1080), np.uint16)
        convert(scene.ctypes.data, rgb.ctypes.data, hlg.ctypes.data)
        return rgb, hlg

    return compose(True), compose(False)
