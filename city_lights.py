"""Timed lights and their rippled reflection across the full width of the harbour."""

import numpy as np
import cv2
import wish as w
from wish import color, smooth, index

rng = np.random.default_rng(1607)
lights = []
flares = []
for direction in (-1, 1):
    # A low waterfront in the middle, towers at the outer edges.
    offset = 61
    for j, (floors, width) in enumerate(
        [
            (5, 4),
            (9, 5),
            (5, 4),
            (12, 6),
            (8, 4),
            (15, 6),
            (8, 5),
            (12, 5),
            (22, 7),
            (11, 5),
            (28, 7),
            (11, 4),
            (17, 6),
            (25, 6),
            (14, 6),
            (19, 5),
        ]
    ):
        floors += int(rng.integers(-2, 3))
        origin = 651 + direction * offset
        if offset > 665:
            break
        warm = color(rng.choice(["ffb352", "ff9749", "ffe09b", "ffb563", "ffce7a", "ffd07c"]))
        trim = color(rng.choice(["9cdcff", "ffa0ae", "ffca71", "ffe292", "72d3ff", "c8adff"]))
        delay = 10.30 + offset / 265 + rng.uniform(-0.135, 0.12)
        high = floors > 19
        for c in range(width):
            x = origin + direction * 6 * c
            height = floors - max(0, int(abs(c - (width - 1) / 2) - 0.1)) * (high or j % 4 == 1)
            for k in range(height):
                if rng.random() < 0.26:
                    continue
                y = 1279 - 9 * k
                shade = warm if rng.random() > 0.24 else trim
                power = rng.uniform(0.39, 1.24) * (0.7 if c < 2 else 1)
                glyph = rng.choice([":", ":", "-", ".", ":"])
                lights.append(
                    (
                        x,
                        y,
                        *(power * shade),
                        index[glyph, 12],
                        delay + 0.36 * k / floors + rng.uniform(-0.08, 0.24),
                    )
                )
            lights.append((x, 1279 - height * 9, *(trim * 1.54), index["-", 12], delay + 0.49))
            if floors > 11 and c in (0, width - 1):
                for k in range(1, height, 2):
                    lights.append(
                        (x, 1279 - k * 9, *(trim * 1.16), index["|", 12], delay + 0.44 * k / height)
                    )
        if high:
            xx = origin + direction * 3 * (width - 1)
            for k in range(4):
                lights.append(
                    (xx, 1279 - 9 * floors - k * 8, *(trim * 1.15), index["|", 9], delay + 0.52)
                )
            lights.append((xx, 1246 - 9 * floors, *(warm * 1.8), index["+", 15], delay + 0.62))
        for q in range(115):
            v = rng.random() ** 1.75
            x = origin + direction * rng.uniform(-3, width * 6) + rng.normal(0, 2 + v * 14)
            y = 1301 + v * (135 + floors * 6)
            a = (1 - v) ** 1.8 * rng.uniform(0.21, 1.13)
            shade = warm if rng.random() > 0.29 else trim
            flares.append(
                (
                    x,
                    y,
                    *(shade * a),
                    index[rng.choice(list("...:---~=")), rng.choice([9, 12, 15])],
                    delay + 0.28 + v * 0.55,
                )
            )
        offset += 6 * width + rng.uniform(7, 14)
for x in range(0, 1302, 5):
    lights.append(
        (
            x,
            1294 + rng.normal(0, 2),
            *(color("ffbf61") * rng.uniform(0.09, 0.46)),
            index["-", 12],
            10.15 + abs(x - 651) / 285,
        )
    )
lights = np.array(lights)
flares = np.array(flares)


def glow(canvas, t):
    if t <= 10.07:
        return
    box = canvas[914:1620]
    layer = np.zeros_like(box)
    for group, reflection in [(lights, False), (flares, True)]:
        p = group[:, :6].copy()
        a = t - group[:, 6]
        level = smooth(a / 0.43)
        if reflection:
            level *= 0.8 + 0.34 * np.sin(4 * t + 0.32 * p[:, 1] + 0.03 * p[:, 0])
            p[:, 0] += 5 * np.sin(2.6 * t + 0.3 * p[:, 1])
        else:
            level *= (1 + 0.32 * np.exp(-(((a - 0.38) / 0.23) ** 2))) * (
                0.94 + 0.06 * np.sin(2.4 * t + p[:, 0] + p[:, 1])
            )
        p[:, 1] -= 914
        p[:, 2:5] *= level[:, None]
        w.paint(layer, p)
    small = cv2.resize(layer, (326, 177), interpolation=cv2.INTER_AREA)
    aura = cv2.GaussianBlur(small, (0, 0), 1.35) * 1.02 + cv2.GaussianBlur(small, (0, 0), 6) * 1.25
    # Quieten the old skyline as the festival lights appear; retain the trunk and blossoms.
    yy, xx = np.ogrid[914:1620, 0:1302]
    v = (
        smooth((t - 10.25 - np.abs(xx - 651) / 265) / 0.72)
        * smooth((yy - 999) / 100)
        * (1 - smooth((yy - 1274) / 80))
        * smooth((abs(xx - 651) - 43) / 45)
    )
    box *= 1 - (0.46 * v * (1 - smooth((box.max(axis=2) - 38) / 136)))[:, :, None]
    box += layer + cv2.resize(aura, (1302, 706)) + 0.72 * cv2.GaussianBlur(layer, (0, 0), 1.4)
