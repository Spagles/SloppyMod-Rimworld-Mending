"""The hand and electric mending stations, modelled.

Footprint 3x1, drawn at (3.5, 1.5) cells like vanilla's tailor bench, 192 px a cell. The
worktop and legs are the stuff-tinted part (red in the mask); everything on the bench keeps
its own colours. The worker stands on the south side, so tools sit within reach of it.
"""
import math

import bpy

from render3d import box, cyl, mat, prism, stuff_mat, torus

GROW = 1.55         # RimWorld draws tools larger than life; so do we


def item(fn, x, y, *args, grow=GROW):
    """Place one item and scale it up about its anchor, standing on the worktop."""
    before = set(bpy.context.scene.objects)
    fn(x, y, *args)
    bpy.context.view_layer.update()
    for obj in set(bpy.context.scene.objects) - before:
        if obj.type != 'MESH':
            continue
        obj.data.transform(obj.matrix_world)
        obj.matrix_world.identity()
        for v in obj.data.vertices:
            v.co.x = x + (v.co.x - x) * grow
            v.co.y = y + (v.co.y - y) * grow
            v.co.z = TOP + (v.co.z - TOP) * grow

TOP = 0.60          # worktop height: the footprint height (ref_height)
SLAB = 0.07


def frame():
    s = stuff_mat()
    # worktop with a slightly rounded edge, the full footprint
    box(0.0, 0.0, TOP - SLAB, 3.0, 1.0, TOP, s, bevel=0.012, name='worktop')
    # apron under the front and back edges, and the legs
    box(0.06, 0.05, TOP - SLAB - 0.08, 2.94, 0.10, TOP - SLAB, s, name='apron_f')
    box(0.06, 0.90, TOP - SLAB - 0.08, 2.94, 0.95, TOP - SLAB, s, name='apron_b')
    # a low tool shelf along the back edge: gives the worktop a second level
    box(0.04, 0.84, TOP, 2.96, 0.98, TOP + 0.05, s, bevel=0.01, name='back_shelf')
    for x in (0.08, 1.46, 2.84):
        box(x, 0.06, 0.0, x + 0.08, 0.14, TOP - SLAB, s, name='leg_f')
        box(x, 0.86, 0.0, x + 0.08, 0.94, TOP - SLAB, s, name='leg_b')


def spool_rack(x, y, colours, w=0.13):
    """A dark rail with thread spools standing in a row."""
    rail = mat('rail_dark', (52, 52, 56), 0.5)
    n = len(colours)
    box(x - 0.03, y - 0.075, TOP, x + n * w + 0.0, y + 0.075, TOP + 0.03, rail, bevel=0.01, name='spool_rail')
    wood = mat('spool_wood', (196, 160, 110), 0.6)
    for i, c in enumerate(colours):
        cx = x + w * (i + 0.4)
        cyl(cx, y, TOP + 0.03, TOP + 0.05, 0.044, wood, name='spool_base')
        cyl(cx, y, TOP + 0.05, TOP + 0.12, 0.056, mat('thread_%d' % i, c, 0.85), bevel=0.012, name='thread')
        cyl(cx, y, TOP + 0.12, TOP + 0.135, 0.03, wood, name='spool_cap')
        cyl(cx, y, TOP + 0.135, TOP + 0.14, 0.011, mat('hole', (40, 34, 28), 0.9), name='spool_hole')


def scissors(x, y, angle):
    steel = mat('blade_steel', (196, 200, 206), 0.3)
    handle = mat('handle_red', (176, 52, 44), 0.5)
    ca, sa = math.cos(angle), math.sin(angle)
    for side in (-1, 1):
        blade = box(0.0, -0.011, 0.0, 0.22, 0.011, 0.012, steel, bevel=0.003, name='blade')
        blade.rotation_euler = (0, 0, angle + side * math.radians(6))
        blade.location = (x, y, TOP)
        hu, hv = -0.06, 0.04 * side
        torus(x + hu * ca - hv * sa, y + hu * sa + hv * ca, TOP + 0.012, 0.035, 0.011, handle, 'scissor_ring')
    cyl(x, y, TOP + 0.012, TOP + 0.02, 0.009, mat('rivet', (90, 92, 96), 0.4), seg=12, name='rivet')


def fabric_bolt(x, y, colour, length=0.36):
    """A roll of cloth lying along X, with a dark core showing at the ends."""
    r = 0.06
    cyl(y, TOP + r, x, x + length, r, mat('bolt_%d_%d_%d' % colour, colour, 0.9), axis='X', name='bolt')
    cyl(y, TOP + r, x - 0.012, x + length + 0.012, 0.018, mat('bolt_core', (120, 96, 70), 0.7), axis='X', name='bolt_core')


def hammer(x, y, angle, head_col=(120, 124, 130)):
    ca, sa = math.cos(angle), math.sin(angle)
    wood = mat('handle_wood', (150, 96, 52), 0.6)
    steel = mat('hammer_head', head_col, 0.35, 0.3)
    # handle as a lying cylinder from the head outwards
    from render3d import cyl as c
    obj = c(0, 0, 0.0, 0.30, 0.016, wood, axis='X', name='hammer_handle')
    obj.location = (x, y, TOP + 0.018)
    obj.rotation_euler = (0, 0, angle)
    hx, hy = x - 0.01 * ca, y - 0.01 * sa
    head = box(-0.025, -0.075, -0.025, 0.025, 0.06, 0.025, steel, bevel=0.006, name='hammer_head')
    head.location = (hx, hy, TOP + 0.025)
    head.rotation_euler = (0, 0, angle)


def cloth_stack(x, y, colours, w=0.34, d=0.24):
    z = TOP
    for i, c in enumerate(colours):
        t = 0.028
        o = 0.012 * (i % 2)
        box(x + o, y + o, z, x + w + o, y + d + o, z + t, mat('cloth_%d' % i, c, 0.95), bevel=0.01, name='cloth')
        z += t


def leather_patch(x, y):
    leather = mat('leather', (128, 82, 48), 0.8)
    stitch = mat('stitch', (226, 214, 180), 0.8)
    pts = [(x, y), (x + 0.26, y + 0.02), (x + 0.28, y + 0.18), (x + 0.03, y + 0.2)]
    prism(pts, TOP, TOP + 0.012, leather, 'leather')
    for i in range(6):
        px = x + 0.04 + i * 0.037
        box(px, y + 0.035, TOP + 0.012, px + 0.018, y + 0.043, TOP + 0.016, stitch, name='stitch')


def pin_cushion(x, y):
    red = mat('cushion', (188, 58, 62), 0.85)
    cyl(x, y, TOP, TOP + 0.05, 0.065, red, bevel=0.02, name='cushion')
    pin = mat('pin', (226, 226, 232), 0.3)
    heads = [(0.02, 0.02, (60, 120, 200)), (-0.025, 0.01, (230, 200, 60)), (0.0, -0.03, (240, 240, 240)),
             (0.03, -0.015, (90, 180, 90))]
    for dx, dy, col in heads:
        cyl(x + dx, y + dy, TOP + 0.05, TOP + 0.075, 0.004, pin, seg=8, name='pin')
        cyl(x + dx, y + dy, TOP + 0.075, TOP + 0.085, 0.011, mat('pinhead_%d_%d' % col[:2], col, 0.4), seg=12, name='pinhead')


def tape_measure(x, y):
    yel = mat('tape_yellow', (222, 180, 50), 0.5)
    cyl(x, y, TOP, TOP + 0.05, 0.05, yel, bevel=0.01, name='tape')
    box(x + 0.04, y - 0.012, TOP, x + 0.22, y + 0.012, TOP + 0.004, mat('tape_strip', (236, 214, 120), 0.6), name='tape_strip')


def awl(x, y, angle):
    from render3d import cyl as c
    h = c(0, 0, 0.0, 0.09, 0.02, mat('awl_handle', (90, 60, 40), 0.6), axis='X', name='awl_handle')
    h.location = (x, y, TOP + 0.02)
    h.rotation_euler = (0, 0, angle)
    s = c(0, 0, 0.09, 0.17, 0.005, mat('steel', (178, 182, 188), 0.32, 0.25), axis='X', name='awl_tip')
    s.location = (x, y, TOP + 0.02)
    s.rotation_euler = (0, 0, angle)


SPOOLS = [(196, 62, 58), (64, 104, 178), (96, 150, 70), (236, 232, 222)]


def stitching_pony(x, y):
    wood = mat('pony_wood', (170, 128, 84), 0.65)
    box(x, y, TOP, x + 0.28, y + 0.30, TOP + 0.05, wood, bevel=0.008, name='pony_base')
    box(x + 0.08, y + 0.09, TOP + 0.05, x + 0.20, y + 0.21, TOP + 0.16, wood, bevel=0.01, name='pony_jaw')
    box(x + 0.135, y + 0.08, TOP + 0.10, x + 0.145, y + 0.22, TOP + 0.165, mat('pony_gap', (70, 50, 34), 0.8), name='pony_gap')


def build_manual():
    frame()
    item(spool_rack, 0.14, 0.70, SPOOLS, grow=1.3)
    item(cloth_stack, 0.12, 0.10, [(150, 128, 98), (110, 128, 150), (176, 160, 130)])
    item(pin_cushion, 0.86, 0.34)
    item(leather_patch, 1.02, 0.44)
    item(hammer, 1.22, 0.20, math.radians(8))
    item(scissors, 1.98, 0.30, math.radians(28))
    item(tape_measure, 2.02, 0.68)
    item(awl, 2.30, 0.16, math.radians(-20))
    item(stitching_pony, 2.52, 0.36, grow=1.25)


# ---------------------------------------------------------------- electric

def sewing_machine(x, y):
    """Faces the worker (south): bed along X, the arm's pillar on the right."""
    cream = mat('machine_cream', (232, 224, 204), 0.42)
    dark = mat('machine_dark', (70, 68, 72), 0.45)
    steel = mat('steel', (178, 182, 188), 0.32, 0.25)
    box(x, y, TOP, x + 0.62, y + 0.30, TOP + 0.06, cream, bevel=0.02, name='bed')
    box(x + 0.44, y + 0.07, TOP + 0.06, x + 0.60, y + 0.24, TOP + 0.30, cream, bevel=0.025, name='pillar')
    box(x + 0.06, y + 0.08, TOP + 0.22, x + 0.60, y + 0.23, TOP + 0.31, cream, bevel=0.03, name='overarm')
    box(x + 0.04, y + 0.065, TOP + 0.10, x + 0.16, y + 0.245, TOP + 0.325, cream, bevel=0.02, name='head')
    # needle bar and presser foot
    cyl(x + 0.10, y + 0.12, TOP + 0.06, TOP + 0.11, 0.008, steel, seg=10, name='needle')
    box(x + 0.07, y + 0.09, TOP + 0.06, x + 0.13, y + 0.14, TOP + 0.075, steel, name='foot')
    # hand wheel on the right end, dark accent band along the arm
    w = cyl(0, 0, 0.0, 0.05, 0.10, dark, axis='X', name='wheel')
    w.location = (x + 0.60, y + 0.155, TOP + 0.22 - 0.0)
    box(x + 0.16, y + 0.075, TOP + 0.255, x + 0.44, y + 0.085, TOP + 0.28, dark, name='band')
    # spool pin with thread on top
    cyl(x + 0.36, y + 0.18, TOP + 0.31, TOP + 0.37, 0.034, mat('thread_0', SPOOLS[0], 0.85), name='top_spool')
    # stitch plate
    box(x + 0.03, y + 0.02, TOP + 0.06, x + 0.20, y + 0.07, TOP + 0.064, steel, name='plate')


def drill(x, y):
    body = mat('drill_body', (60, 62, 66), 0.45)
    acc = mat('drill_accent', (214, 120, 40), 0.45)
    box(x, y, TOP, x + 0.09, y + 0.22, TOP + 0.08, body, bevel=0.015, name='drill_grip')
    box(x - 0.02, y + 0.16, TOP, x + 0.20, y + 0.25, TOP + 0.09, acc, bevel=0.02, name='drill_body')
    cyl(0, 0, 0.0, 0.06, 0.02, body, axis='X', name='chuck').location = (x + 0.20, y + 0.205, TOP + 0.045)
    box(x - 0.01, y - 0.03, TOP, x + 0.10, y + 0.03, TOP + 0.06, body, bevel=0.01, name='battery')


def parts_tray(x, y, cols=3, rows=2):
    tray = mat('tray', (150, 84, 50), 0.55)
    inner = mat('tray_inner', (90, 48, 30), 0.7)
    cw, ch = 0.075, 0.075
    w, h = cols * cw + 0.03, rows * ch + 0.03
    box(x, y, TOP, x + w, y + h, TOP + 0.05, tray, bevel=0.008, name='tray')
    bits = [(208, 196, 120), (180, 184, 190), (200, 120, 60), (180, 184, 190), (120, 160, 200), (200, 196, 180)]
    for r in range(rows):
        for c in range(cols):
            x0 = x + 0.02 + c * cw
            y0 = y + 0.02 + r * ch
            box(x0, y0, TOP + 0.03, x0 + cw - 0.012, y0 + ch - 0.012, TOP + 0.052, inner, name='cell')
            col = bits[(r * cols + c) % len(bits)]
            for k in range(3):
                bx = x0 + 0.01 + (k * 0.017) % 0.04
                by = y0 + 0.012 + (k * 0.023) % 0.035
                cyl(bx, by, TOP + 0.052, TOP + 0.062, 0.008, mat('bit_%d_%d_%d' % col, col, 0.4, 0.2), seg=8, name='bit')


def lamp(x, y):
    dark = mat('lamp_dark', (58, 60, 64), 0.45)
    shade = mat('lamp_shade', (88, 140, 120), 0.45)
    cyl(x, y, TOP, TOP + 0.02, 0.07, dark, name='lamp_base')
    cyl(x, y, TOP + 0.02, TOP + 0.30, 0.012, dark, seg=12, name='lamp_post')
    arm = box(-0.01, -0.012, -0.012, 0.24, 0.012, 0.012, dark, name='lamp_arm')
    arm.location = (x, y, TOP + 0.30)
    arm.rotation_euler = (0, math.radians(18), math.radians(-35))
    hx, hy = x + 0.19 * math.cos(math.radians(-35)), y + 0.19 * math.sin(math.radians(-35))
    cyl(hx, hy, TOP + 0.20, TOP + 0.27, 0.065, shade, name='lamp_shade')
    cyl(hx, hy, TOP + 0.195, TOP + 0.20, 0.05, mat('bulb', (255, 236, 180), emit=True), name='bulb')


def iron(x, y):
    body = mat('iron_body', (96, 150, 176), 0.4)
    plate = mat('steel', (178, 182, 188), 0.32, 0.25)
    pts = [(x, y), (x + 0.20, y), (x + 0.26, y + 0.06), (x + 0.20, y + 0.12), (x, y + 0.12)]
    prism(pts, TOP, TOP + 0.02, plate, 'iron_plate')
    pts2 = [(x + 0.01, y + 0.01), (x + 0.19, y + 0.01), (x + 0.24, y + 0.06), (x + 0.19, y + 0.11), (x + 0.01, y + 0.11)]
    prism(pts2, TOP + 0.02, TOP + 0.07, body, 'iron_body')
    box(x + 0.03, y + 0.045, TOP + 0.07, x + 0.17, y + 0.075, TOP + 0.12, mat('iron_handle', (40, 40, 44), 0.5), bevel=0.01, name='iron_handle')


def build_electric():
    frame()
    item(spool_rack, 0.14, 0.70, SPOOLS, grow=1.3)
    item(fabric_bolt, 0.12, 0.14, (92, 120, 150), grow=1.4)
    item(fabric_bolt, 0.16, 0.36, (176, 150, 112), grow=1.4)
    item(parts_tray, 0.95, 0.54, grow=1.4)
    item(drill, 0.86, 0.12)
    item(scissors, 1.36, 0.22, math.radians(-12))
    item(iron, 1.42, 0.50)
    item(sewing_machine, 1.95, 0.18, grow=1.4)
