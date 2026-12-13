"""Two moments, one particle field. All illuminated marks are typeset ASCII."""

import ctypes as ct, numpy as np, cv2, math, random
from PIL import Image, ImageDraw, ImageFont
from math import sin, cos, pi, exp
from pathlib import Path

cv2.setNumThreads(1)
W, H = 1080, 1920
R = random.Random(2027)
U = R.uniform
C = R.choice
G = R.gauss
rng = np.random.default_rng(2027)
D = 40
abc = ".:,;+*xXoO0@%#=~^-|/\\<>!$&123456789?{}[]()"
atlas = []
index = {}
for size in (9, 12, 15, 18, 22, 24, 27, 30, 33, 36):
    font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", size, index=1 if size >= 12 else 0)
    for c in abc:
        im = Image.new("L", (D, D))
        d = ImageDraw.Draw(im)
        l, u, r, b = d.textbbox((0, 0), c, font=font)
        d.text((D // 2 - round((l + r) / 2), D // 2 - round((u + b) / 2)), c, 255, font=font)
        index[c, size] = len(atlas)
        atlas.append(np.array(im))
atlas = np.ascontiguousarray(atlas, dtype="f") / 255
ink = ct.CDLL(str(Path(__file__).with_name("ink.dylib"))).ink
ink.argtypes = [ct.c_void_p, ct.c_int, ct.c_int, ct.c_void_p, ct.c_int, ct.c_int, ct.c_void_p]
ink.restype = None


def paint(frame, points):
    p = np.ascontiguousarray(points, dtype="f")
    ink(frame.ctypes.data, W, H, atlas.ctypes.data, D, len(p), p.ctypes.data)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def color(h):
    return np.array(list(bytes.fromhex(h)), float)


def tint(h, f):
    return color(h) * f


def add(arr, x, y, col, c=".", s=12):
    arr.append((x, y, *col, index[c, s]))


gold = "ffac30"
butter = "ffe492"
rose = "ff174e"
melon = "ff6030"
blush = "ff87ad"
pink = "ff2779"
lilac = "c685ff"
aqua = "59cfff"
# Midnight, a little airglow and far harbour
y, x = np.mgrid[0:H:4, 0:W:4]
base = np.zeros((*y.shape, 3), "f") + [2.7, 3.5, 12]


def haze(x0, y0, w, h, colors):
    base[:] += np.exp(-(((x - x0) / w) ** 2) - ((y - y0) / h) ** 2)[:, :, None] * colors


haze(235, 860, 800, 620, [5, 6, 19])
haze(800, 1200, 700, 170, [12, 12, 29])
haze(110, 1280, 380, 132, [15, 5, 16])
haze(980, 1270, 300, 90, [12, 4, 12])
haze(540, 1460, 155, 330, [10, 4, 0])
haze(980, 1430, 280, 300, [3, 5, 16])
base = cv2.resize(base.astype("f"), (W, H))
fixed = []
stars = []
water = []


def sparkle(arr, x, y, col, scale):
    for j in [-1, 1]:
        for i in range(1, scale + 1):
            add(arr, x, y + j * i * 7, col * 0.52 / i, "|", 9)
            add(arr, x + j * i * 6, y, col * 0.5 / i, "-", 9)
    add(arr, x, y, col, "+", 18)


for i in range(1560):
    X = U(0, W)
    Y = U(0, 1240)
    h = C(["adc5ff", "95b6ff", "779cfe", "fff0c2", "ff925e", "ffffff"])
    if i < 26:
        sparkle(stars, X, Y, tint(h, U(0.55, 1.65)), C([1, 2, 3]))
    else:
        add(
            stars,
            X,
            Y,
            tint(h, U(0.12, 0.88)),
            C(".....:+*") if i < 400 else ".",
            C([9, 12, 12, 15]),
        )
for layer in [0, 1]:
    X = -8
    while X < 1080:
        ww = R.randint(2, 8)
        Y = 1284 - 8 * R.randint(2, 7 + int(23 * (abs(X - 540) / 540) ** 2)) * (1 - layer * 0.4)
        if 90 < X < 149 and not layer:
            Y = 1012
        if 895 < X < 950 and not layer:
            Y = 1052
        h = C(["9c97ff", "ff9d82", "92bdff", "ffc971", "8ce1ff", "e680bb"])
        for a in range(ww):
            y0 = Y + (abs(a - ww // 2) * 9 if Y < 1090 else 0)
            for b in np.arange(y0, 1288, 8):
                if R.random() < 0.6:
                    add(
                        fixed,
                        X + a * 6,
                        b,
                        tint(h, U(0.2, 0.7) * (0.65 + 0.35 * layer)),
                        C(":.-"),
                        9,
                    )
            if Y < 1090 or R.random() < 0.4:
                add(fixed, X + a * 6, y0, tint(h, 1.1), "-", 9)
        if Y < 1130:
            for b in range(6):
                add(fixed, X + ww * 3, Y - b * 7, tint(h, 1), "|", 9)
            add(fixed, X + ww * 3, Y - 42, tint(rose, 2.5), "+")
        X += ww * 6 + U(3, 10)
for i in range(600):
    X = U(0, 1080)
    Y = G(1293, 4)
    add(fixed, X, Y, tint(C([gold, blush, aqua, lilac]), U(0.16, 1.3)), C("..--"), 9)
for i in range(4800):
    v = R.random() ** 1.65
    X = U(0, W)
    Y = 1300 + v * 625
    gl = exp(-(((X - 540) / (48 + v * 180)) ** 2))
    h = (
        C([gold, butter, melon, rose])
        if R.random() < gl
        else C(["7586ed", "689fff", "974abf", "479fff", "ff7697"])
    )
    amp = (0.7 + gl * 1.9) * U(0.09, 1.0) * (1 - 0.77 * v)
    add(water, X, Y, tint(h, amp), C("....:--~="), C([9, 12, 15]))
# Low shore under the tree
for i in range(2000):
    X = G(540, 116)
    Y = 1379 + G(0, 6 + 14 * exp(-(((X - 540) / 90) ** 2)))
    add(
        fixed,
        X,
        Y,
        tint(C([gold, blush, melon, butter, "7151ac"]), U(0.07, 0.8)),
        C("...-~:+"),
        C([9, 12]),
    )
paint(base, fixed)
stars = np.array(stars)
water = np.array(water)
# main firework and its target positions. Particle data: angle, flight radius, sag, start, transient and final ink.
particles = []


def particle(X, Y, T, tc, ts, angle, rad, sag, F, fc, fs, lag=0, arc=0, drift=0):
    particles.append(
        [
            X,
            Y,
            *T,
            index[tc, ts],
            cos(angle) * rad,
            sin(angle) * rad,
            sag,
            lag,
            *F,
            index[fc, fs],
            arc,
            drift,
            U(0, 6.28),
        ]
    )


def bez(p, t):
    a, b, c, d = p
    u = 1 - t
    return (
        u * u * u * a[0] + 3 * t * u * u * b[0] + 3 * u * t * t * c[0] + t * t * t * d[0],
        u * u * u * a[1] + 3 * t * u * u * b[1] + 3 * u * t * t * c[1] + t * t * t * d[1],
    )


# Curving trunk, exposed roots and scaffold boughs
limbs = [
    ([(536, 1374), (622, 1180), (430, 1115), (559, 866)], 42, 14),
    ([(522, 1355), (545, 1210), (596, 1202), (488, 1036)], 21, 6),
    ([(558, 1360), (652, 1207), (440, 1107), (437, 960)], 14, 2),
    ([(549, 1196), (544, 1069), (405, 1118), (303, 964)], 23, 6),
    ([(543, 1138), (579, 1040), (773, 1058), (832, 835)], 22, 5),
    ([(518, 1058), (409, 911), (330, 1027), (198, 840)], 16, 3),
    ([(498, 1006), (463, 930), (554, 817), (406, 666)], 15, 4),
    ([(509, 1012), (542, 866), (707, 883), (737, 655)], 17, 5),
    ([(508, 983), (554, 839), (470, 819), (542, 626)], 12, 4),
    ([(485, 1042), (431, 1010), (311, 1097), (189, 965)], 10, 2),
    ([(612, 1055), (741, 998), (828, 1101), (918, 927)], 12, 2),
    ([(734, 992), (823, 918), (917, 975), (988, 805)], 9, 2),
    ([(378, 965), (258, 870), (352, 785), (206, 694)], 9, 2),
    ([(528, 1124), (547, 982), (667, 1008), (652, 863)], 10, 3),
]
for side in [-1, 1]:
    for j in range(6):
        limbs.append(
            (
                [
                    (540 + G(0, 13), U(1275, 1357)),
                    (540 + side * 40, 1370),
                    (540 + side * U(52, 106), U(1335, 1382)),
                    (540 + side * U(89, 225), U(1365, 1381)),
                ],
                U(5, 13),
                0.5,
            )
        )


def wood(p, w0, w1, level):
    length = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
    for strand in range(max(1, round(w0 / 3.8))):
        v = U(-1, 1)
        h = C([butter, gold, melon, gold, "ff922a", "ffcf7b"])
        light = U(0.46, 1.25)
        a = U(0, pi * 2)
        r = U(95, 382)
        for d in np.arange(U(0, 7), length, U(7, 10) if level < 2 else U(8, 12)):
            u = d / length
            X, Y = bez(p, u)
            dx, dy = bez(p, u + 0.005)
            ang = math.atan2(dy - Y, dx - X) + pi / 2
            w = w0 * (1 - u) + w1 * u
            off = w * (v + 0.13 * sin(12 * u + v * 3)) + G(0, 1.3)
            X += cos(ang) * off
            Y += sin(ang) * off
            c = C("++:x/|.{}*%#") if level < 1 else C("..:*+x/|")
            sz = C([9, 12, 12, 15])
            val = (0.72 if w0 > 12 else 1) * light * U(0.38, 1.5) * (1.12 if level < 1 else 0.9)
            particle(
                X,
                Y,
                tint(h, val),
                c,
                sz,
                a + G(0, 0.016),
                r * u,
                54 * u,
                tint(h, U(0.1, 0.53) * u),
                C("..:-+"),
                12,
                U(0, 0.1),
                U(-30, 30),
            )


for p, w, b in limbs:
    wood(p, w, b, 0)
trunk_n = len(particles)
# The original launch trail fans into the trunk from the shoreline upwards.
for point in particles:
    X, Y = point[:2]
    point[6] = (X - 540) * 0.048 + G(0, 6)
    point[7] = max(0, Y - 630)
    point[8] = 0
    point[10:13] = tint(gold, U(0.04, 0.3))
    point[14] = 0
# Cluster centres are arranged in tiers, with asymmetric gaps for sky and branch silhouettes.
crowns = [  # branch origin, blossom cloud centre, radii
    (508, 892, 520, 391, 113, 70),
    (518, 748, 634, 424, 94, 66),
    (515, 769, 404, 472, 81, 69),
    (535, 713, 546, 554, 122, 74),
    (454, 769, 295, 549, 89, 71),
    (397, 725, 366, 628, 97, 66),
    (660, 828, 742, 519, 103, 74),
    (730, 720, 832, 610, 79, 65),
    (649, 838, 676, 665, 98, 81),
    (501, 889, 480, 703, 75, 72),
    (295, 865, 196, 647, 73, 55),
    (294, 872, 255, 738, 96, 64),
    (258, 908, 132, 810, 86, 64),
    (395, 964, 366, 810, 67, 60),
    (749, 962, 790, 757, 113, 69),
    (835, 931, 918, 714, 69, 68),
    (825, 953, 928, 843, 91, 69),
    (697, 1007, 715, 882, 78, 58),
    (327, 997, 243, 905, 87, 56),
    (299, 1040, 150, 971, 80, 48),
    (843, 1001, 866, 955, 72, 45),
    (545, 1080, 599, 856, 57, 60),
]
# outer and inner corolla of a chrysanthemum-like firework
rays = []
for n, rr, dev, sag in [
    (74, 455, 29, 126),
    (54, 357, 43, 95),
    (37, 231, 29, 57),
    (27, 142, 26, 29),
]:
    for i in range(n):
        theta = (i + U(-0.31, 0.31)) * 2 * pi / n
        h = C(
            [gold, melon, butter, rose, pink, "bd69ff"]
            if rr > 300
            else [gold, gold, butter, melon, blush]
        )
        rays.append((theta, U(rr - dev, rr + dev), sag * U(0.65, 1.3), h, U(0, 0.12)))
tips = []
for x0, y0, X, Y, rx, ry in crowns:
    jx = X + G(0, 18)
    jy = Y + ry * 0.54
    wood(
        [(x0, y0), (x0 + G(0, 22), y0 - (y0 - jy) * 0.54), (jx + G(0, 29), jy + 37), (jx, jy)],
        U(4, 8),
        1,
        1,
    )
    for i in range(9):
        a = 2 * pi * (i + U(-0.4, 0.4)) / 9
        f = U(0.56, 1.04) if i else 0.19
        x1 = X + rx * f * cos(a)
        y1 = Y + ry * f * sin(a)
        wood([(jx, jy), (jx + G(0, 15), jy - 16), (x1 - 6, y1 + 24), (x1, y1)], 2, 1, 2)
        tips.append((x1, y1, rx, ry))
tips.sort(key=lambda tip: math.atan2(tip[1] - 680, tip[0] - 540) % (2 * pi))
rays.sort()
for k, (X, Y, rx, ry) in enumerate(tips):
    theta, rr, sag, h, lag = rays[int(k * len(rays) / len(tips))]
    leaf = C([rose, rose, pink, blush, melon, "fe336f", "ff687c", "fc3d60", "ff86ae"])
    for i in range(52):
        u = U(0.28, 1.03) if i < 37 else G(1, 0.042)
        dx = G(0, rx * 0.235)
        dy = G(0, ry * 0.242)
        if i < 4:
            tc, ts, hh = C("*x+o"), C([15, 18, 22]), C([butter, blush, "fff5ee"])
        elif i < 18:
            tc, ts, hh = C("xX+*o%"), C([12, 15, 15, 18]), leaf
        else:
            tc, ts, hh = C(".,+*::x"), C([9, 12, 15]), C([leaf, leaf, leaf, rose, gold])
        L = U(0.54, 1.48) * (1.17 if i < 5 else (0.74 if i < 16 else 0.59))
        # accelerate the bright comet tip, with a softly broken glitter train
        fc = C("..::+*x-") if i < 37 else C("..:+*")
        fs = C([9, 12, 15])
        bright = U(0.45, 1.58) * (0.4 + u * 0.76)
        if i == 37:
            fc = "*"
            fs = 22
            u = 1.0
            bright = 2.65
        ang = theta + G(0, 0.004 if i < 37 else 0.024)
        particle(
            X + dx,
            Y + dy,
            tint(hh, L),
            tc,
            ts,
            ang,
            rr * u,
            sag * u**1.9,
            tint(h if i != 37 else butter, bright),
            fc,
            fs,
            lag,
            (X - 540) * 0.06 + dx * 0.3,
            U(0.5, 2.6),
        )
# suspended wishes: gold cord, scarlet paper and tassels
wishes = []
for X, Y, ln in [
    (151, 847, 133),
    (258, 916, 172),
    (338, 810, 111),
    (416, 679, 123),
    (524, 517, 121),
    (608, 867, 120),
    (691, 670, 149),
    (759, 884, 188),
    (870, 748, 163),
    (952, 854, 122),
    (298, 574, 109),
    (796, 559, 107),
    (461, 885, 100),
]:
    # Enlarge the envelope around its previous centre, leaving the anchor on the branch.
    cy = Y + ln - 27
    for j in np.arange(0, cy - Y - 32, 6):
        add(wishes, X, Y + j, tint(gold, 1.1), "|", 9)
    add(wishes, X, cy - 33, tint(butter, 2.6), "*", 15)
    for j in range(6):
        row = cy + (j - 2.5) * 9.5
        for q in [-1, 1]:
            add(wishes, X + q * 7.5, row, tint("ff0721", 1.95), "#", 15)
        add(wishes, X, row, tint(C([gold, melon, butter]), 1.4), C("+x$*"), 12)
    add(wishes, X, cy + 33, tint(gold, 2), "o", 9)
    for j in range(3):
        add(wishes, X, cy + 39 + j * 6, tint("ff493a", 1.4), "|", 9)
wishes = np.array(wishes)
P = np.array(particles)


# Reserve space for readable characters in the near plane in each key pose.
def type_layer(bloom):
    lottery = np.random.default_rng(4928 + int(bloom))
    coords = P[:, 0:2].copy() if bloom else P[:, 6:8].copy() * 0.94 + [540, 630]
    if not bloom:
        coords[:, 1] += P[:, 8] * 0.95
    start = 2 if bloom else 10
    glyphs = P[:, start + 3].astype(int)
    sz = np.array([9, 12, 15, 18, 22])[glyphs // len(abc)]
    char = np.array(list(abc))[glyphs % len(abc)]
    weight = sz / 15 + lottery.random(len(P)) * 0.66 + np.minimum(P[:, start] / 650, 0.65)
    if not bloom:
        weight[:trunk_n] = -1
    prev = P[:, start : start + 3].copy()
    P[:, start : start + 3] *= 0.56
    grid = {}
    for i in np.argsort(-weight):
        if weight[i] < 0:
            continue
        x, y = coords[i]
        iswood = i < len(P) - 52 * len(tips)
        if iswood and not bloom:
            continue
        c = char[i]
        if iswood:
            s = lottery.choice([18, 22, 24])
            c = lottery.choice(list("x@%*+/:$#{}|+"))
        else:
            if c in ".,:":
                c = lottery.choice(list("*x+.:o+*")) if lottery.random() > 0.24 else c
            s = lottery.choice([22, 24, 27]) if sz[i] < 18 else lottery.choice([27, 30])
        radius = s * (0.235 if c in ".,:" else 0.359)
        a, b = int(x // 30), int(y // 30)
        if any(
            (x - xx) ** 2 + (y - yy) ** 2 < (radius + rr) ** 2
            for u in range(a - 1, a + 2)
            for v in range(b - 1, b + 2)
            for xx, yy, rr in grid.get((u, v), [])
        ):
            continue
        grid.setdefault((a, b), []).append((x, y, radius))
        P[i, start + 3] = index[c, s]
        P[i, start : start + 3] = prev[i] * max(0.83, 235 / (prev[i, 0] + 0.1))


type_layer(False)
type_layer(True)
# Far pyrotechnic fans, echoed on both banks
far = []
for cx, cy, r, ph in [
    (86, 865, 188, 0.48),
    (976, 953, 150, 0.7),
    (880, 395, 102, 0.32),
    (206, 474, 106, 0.12),
]:
    for j in range(32):
        a = 2 * pi * (j + U(-0.3, 0.3)) / 32
        radius = r * U(0.66, 1.14)
        h = C([gold, melon, pink, "ad88ff", butter])
        for d in np.arange(0.12, 1, 0.05):
            far.append(
                [
                    cx,
                    cy,
                    radius * d * cos(a),
                    radius * d * sin(a),
                    ph,
                    *tint(h, U(0.2, 1.12)),
                    index[C("..:+"), 12],
                ]
            )
far = np.array(far)
dust = []
for q in range(920):
    X = U(20, 1060)
    Y = U(380, 1358)
    add(
        dust,
        X,
        Y,
        tint(C([gold, rose, blush, melon, pink]), U(0.38, 1.45)),
        C("..*:+x"),
        C([9, 12, 12, 15]),
    )
dust = np.array(dust)
# Ascending trace which later becomes the trunk.
trace = []
for i in range(740):
    a = R.random()
    add(
        trace,
        G(540, 6 + 8 * a),
        1370 - a * 740,
        tint(C([gold, butter, melon]), U(0.36, 1.29)),
        C("..:|+*"),
        C([9, 12, 15]),
    )
trace = np.array(trace)
glints = []
for j in range(52):
    X, Y, *_ = C(tips)
    sparkle(glints, X, Y, tint(butter, U(1.4, 2.6)), C([1, 2, 3]))
glints = np.array(glints)


def moving(frame, A, k, dx=0, dy=0):
    B = A.copy()
    B[:, 0] += dx
    B[:, 1] += dy
    B[:, 2:5] *= np.asarray(k).reshape(-1, 1)
    paint(frame, B)


def render(t, scene_time=None, show=None, light=False):
    frame = base.copy()
    d = (t if scene_time is None else scene_time) - 0.97
    f = smooth((d - 1.38) / 2.66)
    moving(frame, stars, 0.76 + 0.23 * np.sin(2 * t + stars[:, 0]))
    v = water[:, 1] / 300
    moving(
        frame,
        water,
        0.77 + 0.32 * np.sin(4 * t + water[:, 1] * 0.2 + water[:, 0] * 0.043),
        v * np.sin(2.5 * t + water[:, 1] * 0.24),
    )
    if show is not None:
        show.trails(frame, t)
    elif -0.01 < d < 3.2:
        q = np.maximum(0, d - far[:, 4])
        u = 1 - np.exp(-q * 2.6)
        F = np.c_[far[:, 0] + far[:, 2] * u, far[:, 1] + far[:, 3] * u + 43 * q * q, far[:, 5:]]
        moving(frame, F, smooth(q / 0.29) * (1 - smooth((q - 0.81) / 1.24)))
    if f < 1:
        a = (1370 - trace[:, 1]) / 740
        y = 1370 - 740 * (1 - (1 - min(1, t / 0.97)) ** 1.48)
        visible = smooth((trace[:, 1] - y + 19) / 50)
        k = (
            visible
            * (0.54 + 0.7 * np.exp(-(((trace[:, 1] - y) / 122) ** 2)))
            * (1 - smooth((d - 1.23) / 1.62))
        )
        moving(frame, trace, k, (1 - a) * 5 * np.sin(7 * a + 2 * t))
        if d < 0.39:
            comet = []
            sparkle(comet, 540, y, tint(butter, 5), 6)
            moving(frame, np.array(comet), 1 - smooth(d / 0.39))
    if d > 0:
        X, Y, T, A, B, sag, lag, F = (
            P[:, 0],
            P[:, 1],
            P[:, 2:6],
            P[:, 6],
            P[:, 7],
            P[:, 8],
            P[:, 9],
            P[:, 10:14],
        )
        phase = P[:, 16]
        q = np.maximum(0, d - lag)
        # Ballistic flight decelerates, then each ray unfurls into its own spray of blossom.
        s = 1 - np.exp(-2.14 * q)
        m = smooth(
            (d - 1.32 - 0.36 * (1 - np.minimum(1, np.hypot(A, B) / 450)) - 0.06 * np.sin(phase))
            / 2.42
        )
        m[:trunk_n] = smooth((d - 1.58 + np.clip((Y[:trunk_n] - 980) / 450, 0, 1) * 0.53) / 1.55)
        bend = 4 * m * (1 - m)
        bx = 540 + A * s
        by = 630 + B * s + sag * (np.minimum(q, 2.45) * 0.733) ** 1.78
        if show is not None:
            bx, by, visible = show.bursts(t, d, bx, by, X, Y, lag, s, q)
        by[:trunk_n] = 630 + B[:trunk_n]
        bx[:trunk_n] = 540 + A[:trunk_n]
        xx = bx * (1 - m) + m * X + P[:, 14] * bend + P[:, 15] * np.sin(1.51 * t + Y * 0.013) * m
        yy = by * (1 - m) + m * Y - 46 * bend + P[:, 15] * 0.64 * np.cos(1.9 * t + X * 0.014) * m
        yy[:trunk_n] += 46 * bend[:trunk_n]
        fading = (0.89 + 0.21 * np.sin(5 * t + phase)) * (1 - 0.24 * bend)
        if show is None:
            visible = smooth(q / 0.36) * (0.27 + 0.73 * s)
        if scene_time is not None and t > 6.7:
            # A glint runs from the trunk to the outermost blossom tips.
            radius = np.hypot(X - 540, (Y - 1010) * 0.81)
            wave = np.exp(-(((radius - (t - 7.4) * 252) / 100) ** 2))
            fading *= 1 + 0.6 * wave
        k = m[:, None]
        fading[:trunk_n] *= smooth((d - 0.47) / 0.91)
        if np.min(m) < 1:
            paint(frame, np.c_[xx, yy, F[:, :3] * (1 - k) * (visible * fading)[:, None], F[:, 3]])
        if np.max(m) > 0:
            paint(frame, np.c_[xx, yy, T[:, :3] * k * fading[:, None], T[:, 3]])
        core = []
        sparkle(core, 540, 630, tint(butter, 6), 7)
        moving(frame, np.array(core), 1 - smooth((d - 1.36) / 0.6))
        if d > 2.4:
            q = t - 4.6
            moving(
                frame,
                wishes,
                smooth((d - 2.89) / 1.23),
                4 * np.sin(t * 2 + wishes[:, 0] * 0.023 + wishes[:, 1] * 0.002),
            )
            moving(
                frame,
                glints,
                smooth((d - 2.8) / 1.35) * (0.5 + 0.5 * np.sin(t * 3 + glints[:, 0] * 0.073)) ** 4,
            )
            moving(
                frame,
                dust,
                smooth((d - 2.48) / 1.52) * (0.66 + 0.34 * np.sin(dust[:, 0] + t * 4)),
                19 * np.sin(t * 1.38 + dust[:, 1] * 0.01),
                ((dust[:, 1] + q * 48) % 985 + 378) - dust[:, 1],
            )
    if show is not None:
        show.titles(frame, t)
    # energy halos in linear light, followed by a highlight roll-off
    half = cv2.resize(frame, (540, 960), interpolation=cv2.INTER_AREA)
    small = cv2.resize(half, (135, 240), interpolation=cv2.INTER_AREA)
    diff = small - cv2.resize(base, (135, 240), interpolation=cv2.INTER_AREA)
    glow = cv2.GaussianBlur(diff, (0, 0), 1.58) * 0.41 + cv2.GaussianBlur(diff, (0, 0), 6.2) * 0.46
    frame += cv2.resize(glow, (W, H))
    frame += cv2.resize(cv2.GaussianBlur(half, (0, 0), 1.45), (W, H)) * 0.41
    cv2.max(frame, 0, frame)
    if light:
        return frame
    frame = 255 * (1 - np.exp(-frame / 193))
    return np.uint8(frame)
