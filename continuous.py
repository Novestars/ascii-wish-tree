"""Full 20 and 22 second Chinese timeline and rolling code configuration."""

import cv2, numpy as np
import xhs, share_cue
import city_lights
from xhs import rc, art, convert

assert 659 * 3 + rc.panel_h <= rc.body.shape[0]


# A shared master. Only the audio tempo, fade-out and chosen end frame vary.
def pose(n):
    t = n / 30
    # The first hit coincides with the flare at the water. Preserve its full arc.
    clock = np.interp(
        t,
        [0, 0.87, 1.76, 2.63, 3.53, 4.42, 6.95, 8.7, 10.6, 11.65, 13.4, 14.8, 16.25, 20, 22],
        [0.08, 0.97, 1.58, 2.04, 2.61, 3.04, 3.75, 4.49, 5.62, 6.05, 6.86, 7.94, 9.18, 12, 14],
    )
    scene = art.still(30 * clock, light=True)
    canvas = np.empty((xhs.CROP, xhs.WIDTH, 3), np.float32)
    side = xhs.SIDE
    canvas[:, side:-side] = scene[: xhs.CROP]
    ramp = np.clip(np.arange(side, dtype="f") / 18, 0, 1)[None, :, None]
    for sign in (1, -1):
        bank = canvas[:, ::-sign] if sign == 1 else canvas
        edge = scene[: xhs.CROP, ::-sign][:, :side]
        b = xhs.back[:1200, ::-sign][:, :side]
        start = bank[:, :side][:, ::-1]
        start[:] = edge
        start[:1200] = b * ramp + edge[:1200] * (1 - ramp)
    shore = np.interp(t, [0, 13.8, 14.12, 18.18, 22], [0, 9.91, 10.15, 13.6, 17.42])
    city_lights.glow(canvas, shore)
    pixels = cv2.resize(canvas, (1080, 1344), interpolation=cv2.INTER_AREA)
    # Keep each prompt short enough to leave room to see the tree.
    share_cue.prompt(pixels, t)
    sdr = np.empty((1920, 1080, 3), np.uint8)
    sdr[:1344] = np.rint(255 * (1 - np.exp(-pixels / 193)))
    rc.code_panel(sdr, n)
    hlg = np.empty((2880, 1080), np.uint16)
    convert(pixels.ctypes.data, sdr.ctypes.data, hlg.ctypes.data)
    return sdr, hlg
