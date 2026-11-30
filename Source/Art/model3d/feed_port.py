"""The mending feed port: a 1x1 intake tray, drawn at 1x1, 192 px a cell, not rotatable."""
from render3d import box, cyl, mat

REF = 0.10      # rim top: the footprint height


def build():
    frame = mat('port_frame', (96, 98, 104), 0.5)
    rim = mat('port_rim', (128, 130, 136), 0.45)
    well = mat('port_well', (46, 48, 52), 0.7)
    slat = mat('port_slat', (150, 152, 156), 0.4)
    teal = mat('port_teal', (76, 116, 122), 0.45)
    # low housing, a raised rim round a dark well, and grate bars across the well
    box(0.06, 0.06, 0.0, 0.94, 0.94, 0.012, frame, bevel=0.005, name='port_base')
    t = 0.10
    for (a, b, c, d) in ((0.08, 0.08, 0.92, 0.08 + t), (0.08, 0.92 - t, 0.92, 0.92),
                         (0.08, 0.08, 0.08 + t, 0.92), (0.92 - t, 0.08, 0.92, 0.92)):
        box(a, b, 0.0, c, d, REF, rim, bevel=0.015, name='port_rim')
    box(0.17, 0.17, 0.0, 0.83, 0.83, 0.03, well, name='port_well')
    for i in range(4):
        y = 0.26 + i * 0.15
        box(0.20, y, 0.03, 0.80, y + 0.05, 0.06, slat, bevel=0.01, name='port_slat')
    # corner bolts and a teal tag so it reads as part of the repair centre's kit
    for x, y in ((0.13, 0.13), (0.87, 0.13), (0.13, 0.87), (0.87, 0.87)):
        cyl(x, y, REF, REF + 0.012, 0.022, slat, seg=16, name='bolt')
    box(0.40, 0.84, REF, 0.60, 0.90, REF + 0.01, teal, name='tag')
