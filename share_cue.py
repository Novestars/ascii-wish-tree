"""Warm hand-drawn directional cue, kept separate from the native share control."""

import numpy as np, cv2
import xhs
from wish import smooth

msg = xhs.text_mask("把这场烟花，送给你惦记的人吧", 51, 2)


def prompt(scene, t):
    if 4.04 < t < 6.52:
        # Retain heart/star motion without competing with the main share invitation.
        u = 2.18 + (t - 4.04) * 2.77 / 2.48
        roi = scene[1150:1336]
        clean = roi.copy()
        xhs.cue(scene, u)
        roi[:] = 0.72 * roi + 0.28 * clean
    if not (9.00 < t < 13.30):
        return
    k = xhs.envelope(t, 9, 13.30, 0.45)
    panel = scene[:276]
    layer = np.zeros_like(panel)
    xhs.stamp(layer, msg, 467, 183 + round(9 * (1 - k)), (492, 372, 213), 1)
    # A sweeping tail, a small flash and an open arrowhead.
    u = smooth((t - 9.36) / 0.88)
    if u > 0:
        h, w = panel.shape[:2]
        mask = np.zeros((h * 3, 260 * 3), np.uint8)

        def xy(x, y):
            return (round(3 * (x - 820)), round(3 * y))

        def curve(s):
            return (842 + 159 * s - 38 * s * s, 190 + 12 * s - 102 * s * s)

        typ = np.linspace(0, u, 56)
        for a, b in zip(typ[:-1], typ[1:]):
            cv2.line(
                mask,
                xy(*curve(a)),
                xy(*curve(b)),
                round(94 + 159 * b),
                round(5 + 9 * b),
                cv2.LINE_AA,
            )
        if u > 0.84:
            g = smooth((u - 0.84) / 0.16)
            x, y = curve(1)
            for dx, dy in [(-42, 17), (11, 41)]:
                cv2.line(mask, xy(x, y), xy(x + dx * g, y + dy * g), 255, 14, cv2.LINE_AA)
        pulse = 0.5 + 0.5 * np.cos(2 * np.pi * (t - 10.25) / 1.55)
        shape = cv2.resize(mask, (260, h), interpolation=cv2.INTER_AREA).astype("f") / 255
        layer[:, 820:] += shape[:, :, None] * np.array([556, 350, 125]) * (0.91 + 0.13 * pulse)
        for z in [u, (t - 9.35) / 1.56 % 1]:
            x, y = curve(z)
            if z == u and z > 0.97:
                x += 10 + 7 * pulse
                y -= 16 + 10 * pulse
            r = round(6 + 5 * pulse)
            for dx, dy in [(r, 0), (0, r + 3)]:
                cv2.line(
                    layer,
                    (round(x - dx), round(y - dy)),
                    (round(x + dx), round(y + dy)),
                    (580, 461, 255),
                    2,
                )
    xhs.burn(panel, layer, k)
