"""Harbour at midnight — four answering voices from the same character field."""

import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import wish as w
from wish import paint, smooth, index, tint, color, P


class Harbour:
    def __init__(self):
        rng = np.random.default_rng(186)
        self.banks = []
        # start and end of flight, launch x, burst centre, spread, palettes
        wings = [
            (0.62, 1.58, 398, 209, 754, 189, "ff175f", "ff7289"),
            (0.90, 2.04, 658, 871, 733, 188, "21cfff", "9eefff"),
            (1.33, 2.61, 129, 293, 386, 177, "ad4dff", "ff88f9"),
            (1.78, 3.04, 952, 773, 375, 177, "ff6123", "ffbe55"),
        ]
        n = len(P)
        X, Y = P[:, 0:2].T
        petal = np.arange(n) >= n - len(w.tips) * 52
        # Keep the central flower intact. Side lights become the nearest petal clusters.
        group = np.zeros(n, int)
        lobe = np.where(X < 540, np.where(Y < 643, 3, 1), np.where(Y < 622, 4, 2))
        chance = np.clip((abs(X - 540) - 60) / 467, 0.14, 0.71)
        chosen = petal & (rng.random(n) < chance)
        chosen |= petal & (Y < 530) & (abs(X - 540) > 108) & (rng.random(n) < 0.48)
        group[chosen] = lobe[chosen]
        self.group = group
        # Distribute the remaining central streamers evenly around their original axis.
        for j in range(len(w.tips)):
            start = n - (len(w.tips) - j) * 52
            sl = slice(start, start + 52)
            x1, y1 = P[sl, 6:8].copy().T
            a = 2 * np.pi * j / len(w.tips) - np.arctan2(y1[0], x1[0])
            P[sl, 6] = x1 * np.cos(a) - y1 * np.sin(a)
            P[sl, 7] = y1 * np.cos(a) + x1 * np.sin(a)
        # Secondary crown clusters leave the sides sparse, so add longer inner rays.
        stretch = np.clip(1.45 - np.hypot(P[petal, 6], P[petal, 7]) / 925, 1, 1.28)
        P[petal, 6:8] *= stretch[:, None]
        warm = P[petal, 10:13].copy()
        warm[:, 1] = np.maximum(warm[:, 1], 0.53 * warm[:, 0])
        warm[:, 2] *= 0.71
        P[petal, 10:13] = warm
        for order, (t0, hit, x0, x, y, rad, col, pale) in enumerate(wings, 1):
            ids = np.flatnonzero(group == order)
            ids = ids[
                np.argsort(
                    np.arctan2(Y[ids] - np.median(Y[ids]), X[ids] - np.median(X[ids])) % (2 * np.pi)
                )
            ]
            N = len(ids)
            spokes = [45, 46, 40, 42][order - 1]
            ang = (np.arange(spokes) + rng.uniform(-0.21, 0.21, spokes)) * np.pi * 2 / spokes
            r = rad * rng.uniform(0.84, 1.1, spokes)
            r[::3] *= 0.70
            ray = np.floor(np.arange(N) * spokes / N).astype(int)
            u = rng.uniform(0.15, 1, N)
            head = np.r_[True, ray[1:] != ray[:-1]]
            u[head] = 1
            a = ang[ray] + rng.normal(0, 0.009, N)
            length = r[ray] * u
            dx = length * np.cos(a)
            dy = length * np.sin(a)
            accent = rng.random(N)
            pal = np.where((accent < 0.28)[:, None], color(pale), color(col))
            pal[head] = color(pale) * 1.85
            P[ids, 10:13] = pal * (rng.uniform(0.5, 1.4, N) * (0.58 + 0.57 * u))[:, None]
            P[ids, 13] = [
                index[c, z]
                for c, z in zip(rng.choice(list("..*+x:"), N), rng.choice([9, 12, 15], N))
            ]
            P[ids[head], 13] = [
                index[c, sz]
                for c, sz in zip(
                    rng.choice(list("*+xo*"), head.sum()), rng.choice([18, 22, 24], head.sum())
                )
            ]
            # Retain a hint of each short-lived colour on its branch.
            P[ids, 2:5] = 0.89 * P[ids, 2:5] + 0.11 * pal
            dur = hit - t0
            part = rng.uniform(0, 1, 355)
            trail = np.c_[
                part,
                rng.normal(0, 1, 355),
                rng.normal(0, 1, 355),
                np.where((rng.random(355) < 0.24)[:, None], color("fff1c7"), color(col))
                * rng.uniform(0.4, 1.52, (355, 1)),
                [
                    index[c, sz]
                    for c, sz in zip(
                        rng.choice(list("...:+x*"), 355), rng.choice([9, 12, 15, 18], 355)
                    )
                ],
            ]
            ref = np.c_[
                rng.normal(x0, 49, 300),
                rng.uniform(1398, 1690, 300),
                rng.uniform(0.25, 1, (300, 1)) * color(col),
                [index[c, 12] for c in rng.choice(list("..-:~"), 300)],
            ]
            self.banks.append((ids, t0, hit, x0, x, y, dx, dy, u, col, pale, trail, ref))
        self.text = Greeting(rng)

    def path(self, x0, x, y, f):
        return x0 + (x - x0) * f + (x0 - x) * 0.21 * np.sin(f * np.pi), 1369 - (1369 - y) * (
            1.63 * f - 0.63 * f * f
        )

    def trails(self, frame, t):
        for ids, t0, hit, x0, x, y, dx, dy, u, col, pale, tail, ref in self.banks:
            if t < t0:
                continue
            a = (t - t0) / (hit - t0)
            if a < 1.65:
                p, noise1, noise2 = tail[:, :3].T
                xx, yy = self.path(x0, x, y, p)
                age = (a - p) * (hit - t0)
                life = smooth((age + 0.02) / 0.04) * (1 - smooth(age / 0.69))
                width = 3 + np.maximum(age, 0) * 13
                paint(
                    frame,
                    np.c_[
                        xx + noise1 * width,
                        yy + noise2 * width + 64 * age**2,
                        tail[:, 3:6] * life[:, None],
                        tail[:, 6],
                    ],
                )
            if t < hit + 0.35:
                xx, yy = self.path(x0, x, y, min(a, 1))
                tip = []
                w.sparkle(tip, xx, yy, tint(pale, 4.3), 3)
                w.moving(frame, np.array(tip), smooth(a / 0.10) * (1 - smooth((t - hit) / 0.35)))
            if t < hit + 1.82:
                w.moving(
                    frame,
                    ref,
                    smooth(a / 0.18)
                    * (0.67 + 0.35 * np.sin(7 * t + ref[:, 0]))
                    * (1 - smooth((t - hit) / 1.82)),
                    6 * np.sin(t * 2 + ref[:, 1]),
                )

    def bursts(self, t, d, bx, by, X, Y, lag, s, q):
        vis = smooth(q / 0.36) * (0.27 + 0.73 * s)
        bx = 540 + (bx - 540) * 0.89
        by = 630 + (by - 630) * 0.84
        for ids, t0, hit, x0, x, y, dx, dy, u, col, pale, tail, ref in self.banks:
            z = np.maximum(0, t - hit - lag[ids] * 0.65)
            e = 1 - np.exp(-3.18 * z)
            bx[ids] = x + dx * e
            by[ids] = y + dy * e + u * 35 * np.minimum(z, 1.92) ** 1.45
            vis[ids] = smooth(z / 0.20) * (0.3 + 0.7 * e) * (1 - 0.12 * smooth((z - 1.05) / 1.45))
        return bx, by, vis

    def titles(self, frame, t):
        self.text.draw(frame, t)


class Greeting:
    def __init__(self, rng):
        self.year = []
        font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 164, index=1)
        for i, ch in enumerate("2027"):
            m = Image.new("L", (118, 160))
            d = ImageDraw.Draw(m)
            l, a, r, b = d.textbbox((0, 0), ch, font=font)
            d.text((59 - (l + r) // 2, 80 - (a + b) // 2), ch, 255, font=font)
            if ch == "0":
                d.rounded_rectangle([19, 19, 99, 141], radius=38, fill=255)
                d.rounded_rectangle([41, 39, 77, 121], radius=17, fill=0)
            mask = cv2.GaussianBlur(np.asarray(m).astype(float) / 255, (5, 5), 1.2)
            for y in range(5, 160, 10):
                for x in range(3, 118, 8):
                    k = mask[y, x]
                    if k < 0.23:
                        continue
                    c = rng.choice(list("**+x+o"))
                    self.year.append(
                        (
                            540 + (i - 1.5) * 115 + x - 59,
                            188 + y - 80,
                            *tint(
                                rng.choice(["ffcf70", "ffe19d", "ffb35c", "fff3d6"]),
                                rng.uniform(1.25, 2.3) * (0.52 + 0.48 * k),
                            ),
                            index[c, 15],
                            rng.random(),
                            rng.normal(0, 1),
                        )
                    )
        self.year = np.array(self.year)
        for side in [-1, 1]:
            arr = []
            w.sparkle(arr, 540 + side * 283, 189, tint("ffdd96", 2.6), 3)
            for j in range(6):
                w.add(
                    arr, 540 + side * (322 + 12 * j), 189, tint("ffce8f", 1.4 - 0.18 * j), ".", 12
                )
            self.year = np.r_[self.year, np.c_[arr, np.ones(len(arr)) * 0.65, np.zeros(len(arr))]]
        # Chinese strokes stay continuous in the final pose. Their sparks are all ASCII.
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Songti.ttc", 71, index=1)
        im = Image.new("L", (1080, 170))
        d = ImageDraw.Draw(im)
        line = "愿你有钱，有爱，有自由"
        widths = [43 if c == "，" else 79 for c in line]
        left = (1080 - sum(widths)) // 2
        for c, width in zip(line, widths):
            d.text((left, 29), c, fill=255, font=font, stroke_width=0)
            left += width
        self.mask = np.asarray(im, dtype="f") / 255
        self.halo = cv2.GaussianBlur(self.mask, (0, 0), 6)
        self.dim = cv2.GaussianBlur(cv2.dilate(self.mask, np.ones((25, 25), "uint8")), (0, 0), 10)
        y, x = np.where(self.mask[::6, ::5] > 0.38)
        n = len(x)
        self.bits = np.c_[
            x * 5,
            y * 6 + 1418,
            rng.uniform(1.2, 2.3, (n, 1)) * color("ffcf83"),
            [index[c, 12] for c in rng.choice(list("+*x.:"), n)],
            rng.uniform(0, 1, n),
            rng.normal(0, 1, n),
        ]

    def draw(self, frame, t):
        if t < 6.86:
            return
        bits = self.year
        p = smooth((t - 6.86 - bits[:, 6] * 0.29 - (bits[:, 0] - 300) * 0.00049) / 0.81)
        w.moving(
            frame,
            bits[:, :6],
            smooth(p / 0.57) * (0.95 + 0.17 * np.sin(bits[:, 6] * 48 + 4 * t)),
            bits[:, 7] * 85 * (1 - p),
            (1 - p) * (205 + bits[:, 6] * 165),
        )
        if t < 7.64:
            return
        part = frame[1418:1588]
        a = smooth((t - 7.70 - np.arange(1080) * 0.00072) / 0.68)
        part *= 1 - (0.87 * self.dim * smooth((t - 7.64) / 0.53))[:, :, None]
        b = self.bits
        m = smooth((t - 7.64 - b[:, 0] * 0.00072 - b[:, 6] * 0.14) / 0.58)
        w.moving(
            frame,
            b[:, :6],
            smooth(m / 0.58) * (1 - smooth((m - 0.76) / 0.24)),
            b[:, 7] * (1 - m) * 39,
            -(1 - m) * 87 * b[:, 6],
        )
        part += ((self.mask * 2.35 + 0.42 * self.halo) * a)[:, :, None] * color("ffda91")


show = Harbour()


def still(n, light=False):
    t = n / 30
    scene = np.interp(t, [0, 1.8, 2.25, 3.6, 4.98, 6.7, 12], [0, 1.8, 2.12, 2.55, 3.68, 5.1, 10.4])
    return w.render(t, scene_time=scene, show=show, light=light)
