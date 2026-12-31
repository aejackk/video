"""Five sets for the Undercover "Arts and Crafts" heart jeans video: a Tokyo primary school art room, the
fall 2005 Paris show (from the runway photos), Undercover's workroom, a 1970s New York hotel room and a
second-hand clothes shop in Tokyo."""
import math
import random

import bpy

import props as P
from common import box, capsule, cone, cylinder, plane, sphere, toon, torus
from gat_sets import _face, _kit, _point, _shell
from look import area_light, lights
from sets import _glass_mat, _seg, _spot, person

HP = math.pi / 2
PINK, PALE, HOT = "#F0659C", "#F3C9D3", "#E8447F"


def _img(n):
    return P._logo_img(f"ac-{n}") or P._logo_img(f"cdg-{n}") or P._logo_img(f"ar-{n}") or P._logo_img(f"gb-{n}") or P._logo_img(f"rm-{n}") or P._logo_img(f"va-{n}") or P._logo_img(f"dk-{n}") or P._logo_img(f"bs-{n}")


def _pic(coll, name, img, w, h, loc, rot=(HP, 0, 0), emission=0.0, rough=0.8):
    """A flat print (drawing, poster, sign) with the picture mapped once across it."""
    key = f"acpic_{img}_{emission}"
    m = bpy.data.materials.get(key)
    if m is None:
        path = _img(img)
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Roughness"].default_value = rough
        if path:
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(path, check_existing=True)
            m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
            if emission:
                m.node_tree.links.new(t.outputs["Color"], b.inputs["Emission Color"])
                b.inputs["Emission Strength"].default_value = emission
    o = plane(name, w, h, loc, rot, mat=m, coll=coll)
    if not o.data.uv_layers:
        uv = o.data.uv_layers.new(name="UVMap")
        for lp in o.data.loops:
            v = o.data.vertices[lp.vertex_index].co
            uv.data[lp.index].uv = (v.x / w + 0.5, v.y / h + 0.5)
    return o


def _root(coll, n, loc=(0, 0, 0), yaw=0.0):
    r = bpy.data.objects.new(n, None)
    coll.objects.link(r)
    r.location = loc
    r.rotation_euler = (0, 0, math.radians(yaw))
    return r


def _heart(coll, n, loc, rot=(0, 0, 0), s=1.0, col=PINK):
    o = P.felt_heart(n, coll=coll, color=col, s=s)
    o.location, o.rotation_euler = loc, rot
    return o


def _jeans(coll, n, loc, rot=(0, 0, 0), back=False, h=1.04):
    """The photographed pair as a hanging or lying card (one face)."""
    path = _img("heart-back" if back else "heart")
    if not path:
        return None
    c, _ = P._photo_card(n, path, h, coll, bulge=0.012)
    c.location, c.rotation_euler = loc, rot
    return c


def _felt(col):
    return toon(col, pattern="fleece", rough=0.96, contrast=0.15, name=f"ac_felt{col}")


def _patched():
    p = _img("patched")
    return toon("#5E7C9A", pattern=("img:" + p) if p else "denim", rough=0.85, scale=1.1, name="ac_patched")


def _scissors(coll, n, loc, yaw=0.0, col="#D8383A"):
    r = _root(coll, n, loc, yaw)
    st = toon("#C9CED3", metallic=0.9, rough=0.25, name="ac_steel")
    ps = [box(f"{n}b{s}", (0.012, 0.13, 0.004), (s * 0.012, -0.06, 0.004), None, mat=st, bevel=0.002, outline=0, coll=coll, rot=(0, 0, s * 0.16)) for s in (1, -1)]
    ps += [torus(f"{n}h{s}", 0.022, 0.006, (s * 0.024, 0.035, 0.006), col, outline=0, coll=coll, major_seg=14, minor_seg=5) for s in (1, -1)]
    _kit(coll, r, n, ps)


def _bulb(coll, n, x, y, z, top, energy=40, col=(1.0, 0.8, 0.56)):
    _seg(coll, f"{n}w", (x, y, top), (x, y, z + 0.1), 0.005, toon("#141212", name="ac_wire"))
    cylinder(f"{n}h", 0.022, 0.07, (x, y, z + 0.08), "#1A1816", outline=0, coll=coll).visible_shadow = False
    b = sphere(f"{n}b", 0.045, (x, y, z), (1, 1, 1.25), None, mat=toon("#FFD9A0", emission=9.0, name="ac_bulb"), outline=0, coll=coll)
    b.visible_shadow = False
    if energy:
        _point(coll, f"{n}l", (x, y, z), energy, col, 0.05)


# ================================================================ 1. the school art room
def _kid(coll, n, x, y, yaw, seed, hat=True, busy=True):
    """A seated pupil: yellow school cap or a dark bob, bright top, arms on the table."""
    rnd = random.Random(seed)
    top = rnd.choice(["#D8473F", "#3E7FC1", "#F0B83C", "#5AA469", "#EFEBDD", "#C77DB0"])
    r = person(coll, n, x, y, yaw=yaw, seated=True, seed=seed, top=top, scale=0.72, prop="busy" if busy else None)
    ps = _face(coll, n, 0.47)
    if hat:
        ps += [sphere(f"{n}cap", 0.14, (0, 0.005, 1.225), (1, 1, 0.8), "#F6CF2E", outline=0.003, coll=coll, cut_below=0.0, segs=18),
               cylinder(f"{n}brim", 0.185, 0.012, (0, 0, 1.232), "#F6CF2E", outline=0.002, coll=coll)]
    else:
        ps.append(sphere(f"{n}bob", 0.142, (0, 0.035, 1.19), (1.02, 0.9, 1.05), "#17110F", outline=0, coll=coll, segs=16))
    return _kit(coll, r, n, ps)


def ac_school(coll, opts):
    rnd = random.Random(36)
    w, y0, y1, h = 7.6, -6.5, 4.6, 3.1
    wood = toon("#C99A62", pattern="wood", scale=1.4, rough=0.5, name="ac_wood")
    dw = toon("#8D6238", pattern="wood", scale=1.4, rough=0.5, name="ac_dwood")
    wall = toon("#EFE7D3", pattern="plaster", rough=0.95, contrast=0.1, name="ac_swall")
    alu = toon("#BFC4C6", metallic=0.6, rough=0.4, name="ac_alu")
    _shell(coll, w, y0, y1, h, toon("#B07C48", pattern="planks", scale=1.1, rough=0.28, contrast=0.2, name="ac_sfloor"), wall, toon("#EDEBE2", pattern="plaster", rough=0.95, contrast=0.08, name="ac_sceil"))
    for sx in (1, -1):  # timber dado
        box(f"dado{sx}", (0.04, y1 - y0, 0.85), (sx * (w / 2 - 0.02), (y0 + y1) / 2, 0.43), None, mat=wood, bevel=0, outline=0.002, coll=coll)
    box("dadob", (w, 0.04, 0.85), (0, y1 - 0.02, 0.43), None, mat=wood, bevel=0, outline=0.002, coll=coll)
    for k in range(4):  # ceiling tubes
        for sx in (-1.9, 1.9):
            box(f"tb{k}{sx}", (1.5, 0.16, 0.05), (sx, -4 + k * 2.4, h - 0.08), None, mat=toon("#FAFAF2", emission=1.5, name="ac_tube"), bevel=0, outline=0, coll=coll)
            box(f"tbh{k}{sx}", (1.6, 0.24, 0.05), (sx, -4 + k * 2.4, h - 0.03), "#E4E2D8", bevel=0.005, outline=0.002, coll=coll)
    yb = y1 - 0.05
    # chalkboard with the class on it, chalk rail, felt samples, clock, loudspeaker, class goals
    box("cbf", (3.5, 0.06, 1.45), (0.1, yb - 0.01, 1.72), None, mat=wood, bevel=0.01, outline=0.004, coll=coll)
    _pic(coll, "cb", "chalk", 3.36, 1.3, (0.1, yb - 0.05, 1.72))
    box("crail", (3.4, 0.12, 0.03), (0.1, yb - 0.1, 1.02), None, mat=wood, bevel=0.004, outline=0.002, coll=coll)
    for k in range(9):
        cylinder(f"chk{k}", 0.008, 0.07, (-1.2 + k * 0.17 + rnd.uniform(-0.03, 0.03), yb - 0.12, 1.044), ["#F6F4EA", "#F3A7BE", "#F7DC6A"][k % 3], rot=(0, HP, rnd.uniform(-0.5, 0.5)), outline=0, coll=coll, verts=8)
    for k in range(2):
        box(f"ers{k}", (0.15, 0.06, 0.05), (0.75 + k * 0.4, yb - 0.11, 1.06), ["#2E5EA8", "#C7362F"][k], bevel=0.008, outline=0.002, coll=coll)
    cylinder("clk", 0.19, 0.05, (0.1, yb - 0.04, 2.78), "#F7F5EC", rot=(HP, 0, 0), outline=0.006, coll=coll)
    ink = toon("#1A1A1C", name="ac_ink")
    _seg(coll, "ch", (0.1, yb - 0.075, 2.78), (0.18, yb - 0.075, 2.83), 0.009, ink)
    _seg(coll, "cm", (0.1, yb - 0.075, 2.78), (0.07, yb - 0.075, 2.92), 0.006, ink)
    box("spk", (0.34, 0.14, 0.24), (1.0, yb - 0.08, 2.8), "#CDB890", bevel=0.01, outline=0.003, coll=coll)
    _pic(coll, "tt", "timetable", 0.95, 1.25, (2.4, yb - 0.03, 1.95))
    box("ttf", (1.01, 0.02, 1.31), (2.4, yb - 0.01, 1.95), None, mat=toon("#C8453B", name="ac_red"), bevel=0.003, outline=0.002, coll=coll)
    for k in range(4):
        sphere(f"mg{k}", 0.022, (1.97 + (k % 2) * 0.86, yb - 0.04, 2.53 - (k // 2) * 1.16), (1, 0.6, 1), ["#E03A3A", "#3E7FC1", "#F0B83C", "#5AA469"][k], outline=0, coll=coll, segs=10)
    # drawings pinned round the board and all over the right wall
    for k in range(5):
        _pic(coll, f"dl{k}", f"kid{k}", 0.62, 0.465, (-2.35 - 0.75 * (k % 2), yb - 0.03 - 0.002 * k, 2.55 - 0.55 * (k // 2) - 0.05 * (k % 2)), rot=(HP, rnd.uniform(-0.06, 0.06), 0))
    for r_ in range(3):
        for c_ in range(9):
            yy = -4.6 + c_ * 0.82 + rnd.uniform(-0.03, 0.03)
            if yy > 2.6:
                continue
            _pic(coll, f"dr{r_}{c_}", f"kid{(r_ * 4 + c_) % 10}", 0.7, 0.525, (w / 2 - 0.045, yy, 1.32 + r_ * 0.6), rot=(HP, rnd.uniform(-0.05, 0.05), -HP))
            sphere(f"pin{r_}{c_}", 0.012, (w / 2 - 0.06, yy, 1.32 + r_ * 0.6 + 0.24), (0.6, 1, 1), rnd.choice(["#E03A3A", "#3E7FC1", "#F0B83C"]), outline=0, coll=coll, segs=6)
    # drawings and felt shapes pegged on lines across the room
    for q, yy in enumerate((0.9, 2.6)):
        zl = 2.75 - q * 0.05
        _seg(coll, f"ln{q}", (-w / 2, yy, zl), (w / 2, yy, zl), 0.005, toon("#EDEBE0", name="ac_line"))
        for k in range(10):
            x = -3.6 + k * 0.8 + rnd.uniform(-0.05, 0.05)
            box(f"peg{q}{k}", (0.016, 0.02, 0.06), (x, yy, zl), None, mat=wood, bevel=0.002, outline=0, coll=coll)
            if (k + q) % 3 == 0:
                _heart(coll, f"lh{q}{k}", (x, yy - 0.01, zl - 0.17), (0, rnd.uniform(-0.2, 0.2), 0), 1.6, [PINK, PALE, HOT][k % 3])
            else:
                _pic(coll, f"lp{q}{k}", f"kid{(k * 3 + q) % 10}", 0.5, 0.375, (x, yy - 0.012, zl - 0.21), rot=(HP, rnd.uniform(-0.05, 0.05), 0))
    # tall windows on the playground (left): sky, trees, school wall, climbing frame
    sky = toon("#BFE0F5", emission=1.3, name="ac_sky")
    lx = -w / 2
    for k in range(4):
        yy = -4.9 + k * 2.35
        plane(f"win{k}", 1.9, 1.75, (lx + 0.02, yy, 1.85), (HP, 0, HP), mat=sky, coll=coll)
        plane(f"grd{k}", 1.9, 0.42, (lx + 0.024, yy, 1.18), (HP, 0, HP), mat=toon("#D9BE8C", emission=0.9, name="ac_yard"), coll=coll)
        for t in range(3):
            sphere(f"tr{k}{t}", 0.27, (lx + 0.03, yy - 0.7 + t * 0.62, 1.58 + 0.07 * (t % 2)), (0.05, 1.0, 0.85), None, mat=toon("#6FAE58", emission=0.7, name="ac_tree"), outline=0, coll=coll, segs=14)
        for t in (-0.95, 0, 0.95):
            box(f"wv{k}{t}", (0.07, 0.05, 1.85), (lx + 0.05, yy + t, 1.85), None, mat=alu, bevel=0, outline=0.002, coll=coll)
        for t in (-0.9, 0.35, 0.9):
            box(f"wh{k}{t}", (0.07, 1.95, 0.05), (lx + 0.05, yy, 1.85 + t), None, mat=alu, bevel=0, outline=0.002, coll=coll)
        for t in range(5):  # cream curtains tied back
            cylinder(f"cur{k}{t}", 0.04, 1.95, (lx + 0.13, yy + 1.02 + 0.055 * t, 1.83), "#F3E9C8", outline=0, coll=coll, verts=10, r2=0.03)
        plane(f"sunp{k}", 1.4, 0.8, (lx + 1.7, yy - 0.5, 0.004), (0, 0, 0.35), mat=toon("#FFE9B8", emission=0.55, name="ac_sunp"), coll=coll)
    # low cupboard under the windows: paint pots, brushes, clay animals, plants, felt rolls
    box("lcup", (0.5, 9.6, 0.72), (lx + 0.3, -1.2, 0.36), None, mat=wood, bevel=0.01, outline=0.004, coll=coll)
    for k in range(10):
        box(f"lcd{k}", (0.02, 0.88, 0.58), (lx + 0.56, -5.5 + k * 0.96, 0.36), None, mat=dw, bevel=0.005, outline=0.002, coll=coll)
    for k in range(26):
        yy, c = -5.6 + k * 0.33, ["#E23C3C", "#F5A028", "#FAD73C", "#50AA5A", "#3C82D2", "#965ABE", "#F082AA", "#F4F0E6"][k % 8]
        if k % 5 == 0:
            cylinder(f"jar{k}", 0.05, 0.13, (lx + 0.32, yy, 0.79), "#E8E4DA", outline=0.002, coll=coll)
            for q in range(6):
                a = q * 1.05
                _seg(coll, f"br{k}{q}", (lx + 0.32, yy, 0.8), (lx + 0.32 + 0.06 * math.cos(a), yy + 0.06 * math.sin(a), 1.02), 0.006, wood)
                sphere(f"brt{k}{q}", 0.013, (lx + 0.32 + 0.063 * math.cos(a), yy + 0.063 * math.sin(a), 1.035), (1, 1, 1.6), c, outline=0, coll=coll, segs=6)
        elif k % 5 == 3:  # clay animal
            q = toon(c, rough=0.8, name=f"ac_clay{c}")
            sphere(f"an{k}", 0.075, (lx + 0.32, yy, 0.8), (1, 1.3, 0.9), None, mat=q, outline=0.002, coll=coll, segs=14)
            sphere(f"anh{k}", 0.05, (lx + 0.36, yy + 0.09, 0.87), (1, 1, 1), None, mat=q, outline=0.002, coll=coll, segs=12)
            for s in (1, -1):
                cone(f"ane{k}{s}", 0.016, 0.04, (lx + 0.36 + s * 0.025, yy + 0.09, 0.91), None, mat=q, coll=coll, outline=0)
        else:
            cylinder(f"pp{k}", 0.055, 0.1, (lx + 0.3, yy, 0.77), c, outline=0.002, coll=coll)
            cylinder(f"ppl{k}", 0.058, 0.018, (lx + 0.3, yy, 0.83), "#F4F2EA", outline=0.001, coll=coll)
    # work tables with square stools, half-made felt pictures, paints, scissors and glue
    tabs = ((-2.0, 1.6), (2.1, 1.6), (-2.1, -1.35), (2.2, -1.35))
    for t, (tx, ty) in enumerate(tabs):
        box(f"tt{t}", (1.7, 0.95, 0.06), (tx, ty, 0.6), None, mat=wood, bevel=0.012, outline=0.004, coll=coll)
        for sx in (1, -1):
            for sy in (1, -1):
                box(f"tl{t}{sx}{sy}", (0.08, 0.08, 0.57), (tx + sx * 0.75, ty + sy * 0.38, 0.285), None, mat=dw, bevel=0.008, outline=0.003, coll=coll)
        for k in range(5):  # sheets of felt
            box(f"fs{t}{k}", (0.24, 0.3, 0.006), (tx - 0.6 + k * 0.3, ty + rnd.uniform(-0.15, 0.15), 0.635 + 0.004 * k), None, mat=_felt([PINK, "#F0B83C", PALE, "#5AA469", "#3E7FC1"][(k + t) % 5]), bevel=0.002, outline=0.001, coll=coll, rot=(0, 0, rnd.uniform(-0.6, 0.6)))
        for k in range(5):
            _heart(coll, f"th{t}{k}", (tx - 0.55 + k * 0.28, ty + rnd.uniform(-0.28, 0.2), 0.664), (-HP, 0, rnd.uniform(-1.5, 1.5)), 0.95, [HOT, PALE, PINK][k % 3])
        for k in range(16):
            box(f"sc{t}{k}", (rnd.uniform(0.015, 0.04), 0.012, 0.003), (tx + rnd.uniform(-0.75, 0.75), ty + rnd.uniform(-0.42, 0.42), 0.634), rnd.choice([PINK, "#F0B83C", "#5AA469", "#3E7FC1", "#F6F2E6"]), bevel=0, outline=0, coll=coll, rot=(0, 0, rnd.uniform(0, 3)))
        _scissors(coll, f"sci{t}", (tx + 0.25, ty - 0.3, 0.64), rnd.uniform(-60, 60), ["#D8383A", "#3E7FC1"][t % 2])
        cylinder(f"glue{t}", 0.032, 0.11, (tx + 0.62, ty + 0.25, 0.69), "#F5D23A", outline=0.002, coll=coll)
        cone(f"gluec{t}", 0.018, 0.04, (tx + 0.62, ty + 0.25, 0.745), "#D8383A", coll=coll, outline=0)
        for k in range(12):  # tray of paints
            cylinder(f"pt{t}{k}", 0.022, 0.03, (tx - 0.66 + (k % 6) * 0.055, ty + 0.3 + (k // 6) * 0.055, 0.65), PALS[k % 8], outline=0, coll=coll, verts=12)
        for k, (sx, sy) in enumerate(((-0.45, 0.72), (0.45, 0.72), (-0.45, -0.72), (0.45, -0.72))):
            box(f"st{t}{k}", (0.3, 0.3, 0.05), (tx + sx, ty + sy, 0.36), None, mat=wood, bevel=0.01, outline=0.003, coll=coll)
            for a in (1, -1):
                box(f"sl{t}{k}{a}", (0.03, 0.27, 0.34), (tx + sx + a * 0.12, ty + sy, 0.17), None, mat=dw, bevel=0.004, outline=0.002, coll=coll)
    _kid(coll, "kid0", -2.45, 2.42, 0, 5)
    _kid(coll, "kid1", -1.5, 2.42, 0, 9, hat=False)
    if opts.get("rack") != "jeans_hero":  # out of the way when the camera is at the timetable
        _kid(coll, "kid2", 1.65, 2.42, 0, 12, hat=False)
        _kid(coll, "kid3", 2.6, 2.42, 0, 15)
    for k in range(46):  # scraps on the floor
        box(f"fsc{k}", (rnd.uniform(0.02, 0.07), rnd.uniform(0.012, 0.035), 0.003), (rnd.uniform(-2.6, 2.6), rnd.uniform(-3.0, 3.4), 0.003), None, mat=_felt([PINK, PALE, HOT, "#F0B83C", "#5AA469", "#3E7FC1"][k % 6]), bevel=0, outline=0, coll=coll, rot=(0, 0, rnd.uniform(0, 3)))
    _kid(coll, "kid4", -2.55, -0.55, 0, 21)
    _kid(coll, "kid5", 2.65, -0.55, 0, 24, hat=False)
    # randoseru bags and yellow caps on hooks along the back left, drying rack, sink
    for k in range(4):
        x = 3.2 + (k % 2) * 0.5
        z = 1.25 - (k // 2) * 0.62
        box(f"rb{k}", (0.3, 0.2, 0.36), (x, yb - 0.16, z), None, mat=toon(["#B3201E", "#1A1A20", "#8E2A5B", "#1F4C86"][k], pattern="leather", rough=0.35, name=f"ac_rando{k}"), bevel=0.05, outline=0.004, coll=coll)
        box(f"rbf{k}", (0.29, 0.02, 0.25), (x, yb - 0.27, z + 0.06), None, mat=toon(["#B3201E", "#1A1A20", "#8E2A5B", "#1F4C86"][k], pattern="leather", rough=0.35, name=f"ac_rando{k}"), bevel=0.01, outline=0.002, coll=coll)
        box(f"rbb{k}", (0.05, 0.015, 0.03), (x, yb - 0.285, z - 0.06), "#D8DCE0", bevel=0.003, outline=0, coll=coll)
    for k in range(3):
        sphere(f"ycap{k}", 0.13, (3.15 + k * 0.3, yb - 0.12, 1.75), (1, 0.7, 0.75), "#F6CF2E", outline=0.003, coll=coll, segs=16)
    box("sink", (1.1, 0.5, 0.2), (-3.35, yb - 0.3, 0.8), None, mat=alu, bevel=0.02, outline=0.004, coll=coll)
    for k in range(3):
        _seg(coll, f"tap{k}", (-3.7 + k * 0.35, yb - 0.05, 1.12), (-3.7 + k * 0.35, yb - 0.25, 1.12), 0.014, alu)
        _seg(coll, f"tapd{k}", (-3.7 + k * 0.35, yb - 0.25, 1.12), (-3.7 + k * 0.35, yb - 0.25, 1.03), 0.012, alu)
        cylinder(f"soap{k}", 0.028, 0.09, (-3.7 + k * 0.35, yb - 0.17, 0.98), "#F7F3E6", outline=0.001, coll=coll)
    for k in range(6):  # buckets of water, one tipped colour each
        x, yy = (-1.1 + k * 0.12, 3.6) if k < 3 else (1.0 + k * 0.1, 3.65)
        cylinder(f"bk{k}", 0.09, 0.16, (x * 1.6, yy, 0.08), PALS[(k * 3) % 8], outline=0.003, coll=coll, r2=0.11)
    # big papier-mache dog on the cupboard, an easel with a half-done jeans drawing
    ez = _root(coll, "easel", (-0.95, 3.35, 0), 14)
    _kit(coll, ez, "easel", [box("ez1", (0.04, 0.03, 1.6), (-0.3, 0, 0.8), None, mat=wood, bevel=0.004, outline=0.002, coll=coll, rot=(-0.12, 0.08, 0)), box("ez2", (0.04, 0.03, 1.6), (0.3, 0, 0.8), None, mat=wood, bevel=0.004, outline=0.002, coll=coll, rot=(-0.12, -0.08, 0)),
                             box("ez3", (0.75, 0.05, 0.04), (0, -0.05, 0.62), None, mat=wood, bevel=0.004, outline=0.002, coll=coll), _pic(coll, "ezp", "sk0", 0.6, 0.79, (0, -0.06, 1.05), rot=(HP - 0.12, 0, 0))])
    lights(sky="#DCEBF5", ambient=0.4, sun_color="#FFF0D0", sun_energy=0.8, sun_angle=(52, 0, -70), fill=False)
    area_light("room", (0, -0.6, h - 0.2), energy=125, size=5.0, color="#FFFBEE", rot=(0, 0, 0))
    area_light("room_b", (0, 2.6, h - 0.2), energy=45, size=3.5, color="#FFFBEE", rot=(0, 0, 0))
    area_light("winl", (lx + 0.4, -0.5, 2.0), energy=140, size=4.5, color="#E9F4FF", rot=(0, math.radians(-80), 0))
    area_light("front_soft", (0.3, -5.4, 2.2), energy=190, size=3.0, color="#FFF6E8", rot=(math.radians(74), 0, 0))
    return {"marks": {"center": (0, -0.7, 0), "far": (0.0, 2.6, 0), "board": (0.15, 3.2, 0), "timetable": (1.25, 3.3, 12), "aisle": (0.0, 1.2, 0), "left": (-0.75, -0.8, 10), "right": (0.75, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.6, 0)},
            "surfaces": {"timetable": (2.55, yb - 0.05, 1.85), "hearts": (2.1, 1.5, 0.7), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.2, -5.6, 1.7), "target": (0, 1.6, 1.25)}}


PALS = ["#E23C3C", "#F5A028", "#FAD73C", "#50AA5A", "#3C82D2", "#965ABE", "#F082AA", "#6E4B32"]


# ================================================================ 2. the fall 2005 show, Paris
def _felt_look(coll, n, x, y, yaw, seed, look):
    """A still model from the runway photos: felt hair or a tall felt hat, felt tailoring, cut-felt "fur"."""
    rnd = random.Random(seed)
    tops = {"fur": "#D6CBBE", "bomber": "#B98A5E", "coat": "#D9D5CA", "grey": "#77787A", "darkfur": "#33363A", "white": "#EDEAE2", "pin": "#2A2B30"}
    legs = {"fur": _patched(), "pin": _patched(), "bomber": _felt("#A99A9E"), "coat": _felt("#6C625E"), "grey": _felt("#8C8D90"), "darkfur": _felt("#1F2124"), "white": toon("#4A4C52", pattern="stripes", scale=3.0, contrast=0.4, rough=0.9, name="ac_pinleg")}
    r = person(coll, n, x, y, yaw=yaw, seed=seed, top=tops[look], leg_mat=legs[look])
    ps = _face(coll, n, 0.84)
    fm = _felt(tops[look])
    hat = look in ("fur", "darkfur", "grey")
    hair = _felt(rnd.choice(["#7C7A78", "#4A3428", "#241C1A", "#8C6A48"]))
    ps.append(sphere(f"{n}fh", 0.142, (0, 0.012, 1.575), (1, 1.02, 1.0), None, mat=hair, outline=0.003, coll=coll, cut_below=0.12, segs=20))
    for k in range(6):
        a = -0.7 + k * 0.28
        ps.append(box(f"{n}fl{k}", (0.055, 0.014, 0.03), (0.135 * math.sin(a), -0.13 * math.cos(a), 1.635 - 0.008 * k), None, mat=hair, bevel=0.005, outline=0.001, coll=coll, rot=(0, 0.45, a)))
    if hat:
        hm = _felt({"fur": "#C9A468", "darkfur": "#26262A", "grey": "#5A3A26"}[look])
        ps += [cylinder(f"{n}h1", 0.135, 0.16, (0, 0.01, 1.74), None, mat=hm, outline=0.003, coll=coll, r2=0.1, bevel=0.015), cylinder(f"{n}h2", 0.205, 0.014, (0, 0, 1.665), None, mat=hm, outline=0.002, coll=coll, )]
    if look in ("fur", "darkfur"):
        ms = [_felt(tops[look]), _felt({"fur": "#BBAA9C", "darkfur": "#1D1F22"}[look])]
        rows = 8 if look == "fur" else 13
        for i in range(rows):
            for k in range(18):
                a = 2 * math.pi * (k + 0.5 * (i % 2)) / 18
                rr = 0.12 if i == 0 else 0.175 + 0.006 * min(i, 6)
                ps.append(box(f"{n}s{i}_{k}", (0.036, 0.012, 0.1), (rr * math.sin(a), -rr * math.cos(a), 1.42 - i * 0.065), None, mat=ms[rnd.randrange(2)], bevel=0, outline=0, coll=coll, rot=(rnd.uniform(-0.7, -0.2), rnd.uniform(-0.3, 0.3), a)))
    elif look in ("coat", "pin", "bomber", "grey"):
        ln = {"coat": 0.95, "pin": 0.62, "bomber": 0.42, "grey": 0.45}[look]
        for s in (1, -1):
            ps.append(box(f"{n}c{s}", (0.15, 0.17, ln), (s * 0.095, -0.03, 1.42 - ln / 2), None, mat=fm, bevel=0.05, outline=0.003, coll=coll, rot=(0, -s * 0.05, 0)))
            ps.append(box(f"{n}la{s}", (0.055, 0.016, 0.18), (s * 0.06, -0.135, 1.3), None, mat=fm, bevel=0.004, outline=0.002, coll=coll, rot=(0, s * 0.35, 0)))
        ps.append(box(f"{n}cb", (0.34, 0.12, ln), (0, 0.08, 1.42 - ln / 2), None, mat=fm, bevel=0.05, outline=0.003, coll=coll))
        if look == "bomber":
            ps += [torus(f"{n}tr{k}", 0.13 + 0.05 * (k > 0), 0.02, (0, -0.01, 1.4 - k * 0.42), None, mat=_felt("#6E3B1E"), outline=0, coll=coll, major_seg=20, minor_seg=6) for k in range(2)]
    elif look == "white":
        for k in range(16):
            a = 2 * math.pi * k / 16
            ps.append(sphere(f"{n}rf{k}", 0.035, (0.095 * math.sin(a), -0.095 * math.cos(a), 1.41 + 0.012 * (k % 2)), (1, 1, 0.8), None, mat=_felt("#E4DCC8"), outline=0, coll=coll, segs=8))
    bc = {"fur": "#E3C98A", "bomber": "#5A3320", "coat": "#3A2219", "grey": "#1C1816", "darkfur": "#15151A", "white": "#1A1A1C", "pin": "#17171A"}[look]
    bm = toon(bc, pattern="leather", rough=0.45, name=f"ac_boot{bc}")
    if look not in ("bomber", "white"):
        for s in (1, -1):  # trousers tucked into tall boots
            ps += [cylinder(f"{n}bt{s}", 0.068, 0.34, (s * 0.085, 0, 0.22), None, mat=bm, outline=0.003, coll=coll, r2=0.075), box(f"{n}bf{s}", (0.1, 0.22, 0.08), (s * 0.085, -0.045, 0.045), None, mat=bm, bevel=0.03, outline=0.003, coll=coll)]
    return _kit(coll, r, n, ps)


def ac_show(coll, opts):
    rnd = random.Random(2005)
    w, y0, y1, h = 12.0, -6.0, 9.0, 5.5
    blk = toon("#040405", rough=1.0, name="ac_void")
    _shell(coll, w, y0, y1, h, toon("#3B2630", pattern="planks", scale=0.35, rough=0.55, contrast=0.12, name="ac_plum"), blk, blk)
    for k in range(9):  # seams of the stage boards
        box(f"js{k}", (w, 0.008, 0.002), (0, y0 + 0.8 + k * 1.6, 0.0015), "#1A0F15", bevel=0, outline=0, coll=coll)
    # the low orange and red glow seen on the floor behind the models in every photo
    for k in range(26):
        a = k / 25
        x = -4.2 + a * 8.4
        yy = 6.7 + 0.55 * math.sin(a * 5.2) + rnd.uniform(-0.25, 0.25)
        c = ["#E2521B", "#C0301A", "#F08A28", "#7E1C16"][k % 4]
        o = sphere(f"gl{k}", 1.0, (x, yy, 0.03 + 0.05 * rnd.random()), (rnd.uniform(0.15, 0.6), rnd.uniform(0.04, 0.1), rnd.uniform(0.012, 0.04)), None, mat=toon(c, emission=0.5, name=f"ac_glow{c}"), outline=0, coll=coll, segs=14)
        o.rotation_euler = (0, 0, rnd.uniform(-0.5, 0.5))
    area_light("glow", (0, 6.6, 0.5), energy=95, size=5.0, color="#FF6A2A", rot=(math.radians(60), 0, 0))
    # overhead: lighting bars with cans, barely lit
    st = toon("#16171A", metallic=0.6, rough=0.4, name="ac_truss")
    for q, yy in enumerate((-1.5, 2.2, 5.6)):
        for z in (h - 0.45, h - 0.75):
            _seg(coll, f"bar{q}{z}", (-5.2, yy, z), (5.2, yy, z), 0.025, st)
        for k in range(22):
            _seg(coll, f"bx{q}{k}", (-5.2 + k * 0.47, yy, h - (0.45 if k % 2 else 0.75)), (-4.73 + k * 0.47, yy, h - (0.75 if k % 2 else 0.45)), 0.012, st)
        for k in range(9):
            cylinder(f"can{q}{k}", 0.09, 0.24, (-4.4 + k * 1.1, yy - 0.05, h - 0.95), None, mat=st, rot=(0.5, 0, 0), outline=0.002, coll=coll)
            cylinder(f"canl{q}{k}", 0.075, 0.01, (-4.4 + k * 1.1, yy - 0.11, h - 1.065), None, mat=toon("#FFE7C4", emission=6.0 if (k + q) % 2 else 0.4, name=f"ac_can{(k + q) % 2}"), rot=(0.5, 0, 0), outline=0, coll=coll)
    # models who have walked stay standing at the back like paper dolls
    looks = [(-1.75, 3.5, 8, "bomber"), (-0.75, 4.4, 3, "fur"), (1.75, 3.3, -10, "coat"), (0.9, 4.5, -3, "grey"), (-2.75, 4.5, 14, "darkfur"), (2.75, 4.4, -14, "white"), (0.05, 5.4, 0, "pin"), (-1.6, 5.6, 5, "white"), (1.8, 5.6, -5, "fur"), (-2.6, 3.2, 16, "grey"), (2.65, 3.1, -18, "darkfur")]
    for k, (x, y, yaw, lk) in enumerate(looks):
        _felt_look(coll, f"doll{k}", x, y, yaw, 60 + k, lk)
    # the audience, close and dark on both sides, a few faces and programmes catching the light
    for k in range(30):
        sx = 1 if k % 2 else -1
        row = (k // 2) % 3
        yy = -4.4 + (k // 6) * 1.25 + row * 0.12
        x = sx * (2.55 + row * 0.6)
        if yy > 2.4:
            continue
        person(coll, f"aud{k}", x, yy, yaw=-sx * 90, seated=True, seed=300 + k, top=rnd.choice(["#101114", "#16171B", "#1D1B1E", "#221A18"]))
        box(f"ach{k}", (0.42, 0.42, 0.42), (x, yy, 0.21 + 0.0 * row), "#0B0B0D", bevel=0.01, outline=0.002, coll=coll)
        if k % 5 == 0:
            _pic(coll, f"prog{k}", "timetable", 0.16, 0.21, (x - sx * 0.4, yy, 0.62), rot=(0.4, 0, -sx * HP))
    for k in range(5):
        person(coll, f"ph{k}", 2.6 + k * 0.45, -5.6, yaw=160, seed=400 + k, top="#131418", prop="camera")
    lights(sky="#0E0C12", ambient=0.12, sun_color="#FFE7CC", sun_energy=0.0, sun_angle=(60, 0, 20), fill=False)
    _spot(coll, "key", (-1.8, -4.4, 4.6), (0, 0.4, 0.9), energy=900, color=(1.0, 0.95, 0.9), size_deg=46, blend=0.7)
    _spot(coll, "key2", (2.6, -4.2, 4.2), (0.2, 1.0, 0.8), energy=420, color=(1.0, 0.9, 0.84), size_deg=40, blend=0.8)
    for k, x in enumerate((-2.2, 0, 2.2)):
        _spot(coll, f"dl{k}", (x * 0.8, 0.6, h - 0.6), (x, 4.4, 1.0), energy=900, color=(1.0, 0.86, 0.74), size_deg=46, blend=0.8)
    for sx in (1, -1):
        _spot(coll, f"audl{sx}", (sx * 0.6, -2.0, 4.8), (sx * 3.0, -1.0, 0.8), energy=420, color=(1.0, 0.8, 0.7), size_deg=70, blend=0.9)
    _spot(coll, "rim", (0.5, 6.0, 4.6), (0, 0.2, 1.0), energy=520, color=(1.0, 0.78, 0.62), size_deg=30, blend=0.7)
    return {"marks": {"center": (0, -0.7, 0), "host": (-0.55, -0.5, 8), "door": (0.0, 5.0, 0), "walk_start": (0.75, 3.4, 0), "walk_end": (0.8, -0.2, 0), "back": (-0.3, 2.4, 0), "among": (0.05, 3.2, 0), "lane2": (-0.9, 0.3, 0), "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.9, 0), "entrance": (0, -3.4, 0)},
            "surfaces": {"floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.2, -5.4, 1.7), "target": (0, 2.2, 1.35)}}


# ================================================================ 3. Undercover's workroom
def _form(coll, n, x, y, yaw, col, kind):
    """A dress form on a stand wearing one of the collection's felt pieces."""
    rnd = random.Random(sum(map(ord, n)))
    r = _root(coll, n, (x, y, 0), yaw)
    iron = toon("#1C1C1F", metallic=0.6, rough=0.4, name="ac_iron")
    ln = toon("#D8C7A4", pattern="canvas", rough=0.9, name="ac_linen")
    ps = [cylinder(f"{n}p", 0.018, 0.9, (0, 0, 0.45), None, mat=iron, outline=0.001, coll=coll), cylinder(f"{n}b", 0.17, 0.03, (0, 0, 0.015), None, mat=iron, outline=0.002, coll=coll),
          capsule(f"{n}t", 0.155, 0.42, (0, 0, 1.38), None, mat=ln, outline=0.004, coll=coll, r2=0.15), cylinder(f"{n}n", 0.05, 0.1, (0, 0, 1.52), None, mat=ln, outline=0.002, coll=coll)]
    ms = [_felt(col), _felt("#8F857C" if kind == "fur" else col)]
    if kind == "fur":
        for i in range(12):
            for k in range(20):
                a = 2 * math.pi * (k + 0.5 * (i % 2)) / 20
                rr = 0.1 if i == 0 else 0.185 + 0.004 * i
                ps.append(box(f"{n}s{i}_{k}", (0.036, 0.012, 0.1), (rr * math.sin(a), -rr * math.cos(a), 1.47 - i * 0.07), None, mat=ms[rnd.randrange(2)], bevel=0, outline=0, coll=coll, rot=(rnd.uniform(-0.7, -0.2), rnd.uniform(-0.3, 0.3), a)))
    else:  # felt coat; skull cut-outs on the black one
        for s in (1, -1):
            ps.append(box(f"{n}c{s}", (0.17, 0.2, 0.8), (s * 0.1, -0.01, 1.05), None, mat=ms[0], bevel=0.06, outline=0.003, coll=coll))
            ps.append(capsule(f"{n}a{s}", 0.058, 0.46, (s * 0.215, 0, 1.36), None, mat=ms[0], rot=(0, -s * 0.12, 0), outline=0.003, coll=coll))
            ps.append(box(f"{n}l{s}", (0.06, 0.016, 0.2), (s * 0.06, -0.118, 1.33), None, mat=ms[0], bevel=0.004, outline=0.002, coll=coll, rot=(0, s * 0.35, 0)))
        if kind == "skull":
            wf = _felt("#CFCAC0")
            for k in range(7):
                sx, sz = (-0.11 if k % 2 else 0.11) + rnd.uniform(-0.02, 0.02), 1.2 - k * 0.075
                ps += [sphere(f"{n}k{k}", 0.034, (sx, -0.115, sz), (1, 0.25, 1), None, mat=wf, outline=0, coll=coll, segs=10), box(f"{n}j{k}", (0.034, 0.012, 0.022), (sx, -0.115, sz - 0.036), None, mat=wf, bevel=0.003, outline=0, coll=coll)]
                ps += [sphere(f"{n}e{k}{q}", 0.009, (sx + q * 0.013, -0.125, sz), (1, 0.4, 1), "#111114", outline=0, coll=coll, segs=6) for q in (1, -1)]
    return _kit(coll, r, n, ps)


def ac_workroom(coll, opts):
    rnd = random.Random(85)
    w, y0, y1, h = 5.9, -5.5, 3.9, 3.0
    conc = toon("#A9A69E", pattern="concrete", rough=0.85, contrast=0.2, name="ac_conc")
    wood = toon("#A97B4C", pattern="wood", scale=1.3, rough=0.55, name="ac_wwood")
    iron = toon("#2A2B2E", metallic=0.6, rough=0.4, name="ac_iron2")
    _shell(coll, w, y0, y1, h, toon("#6E5A48", pattern="planks", scale=1.1, rough=0.4, contrast=0.28, name="ac_wfloor"), conc, toon("#8E8B84", pattern="concrete", rough=0.9, contrast=0.2, name="ac_wceil"))
    yb = y1 - 0.05
    for k in range(3):  # pipes and cable tray
        _seg(coll, f"pipe{k}", (-w / 2, 2.9 - k * 0.22, h - 0.16), (w / 2, 2.9 - k * 0.22, h - 0.16), 0.04 + 0.012 * (k == 1), toon("#8B8F92", metallic=0.6, rough=0.4, name="ac_pipe"))
    # wide night window over Tokyo
    plane("wsky", 2.7, 1.5, (1.55, yb - 0.01, 1.95), (HP, 0, 0), mat=toon("#141B34", emission=0.6, name="ac_night"), coll=coll)
    for k in range(17):
        bw, bh = rnd.uniform(0.12, 0.26), rnd.uniform(0.35, 1.15)
        x = 0.3 + k * 0.158
        box(f"bld{k}", (bw, 0.01, bh), (x, yb - 0.02 - 0.0006 * k, 1.2 + bh / 2), None, mat=toon(["#1C2540", "#232C49", "#182036"][k % 3], emission=0.35, name=f"ac_bld{k % 3}"), bevel=0, outline=0, coll=coll)
        for q in range(int(bh / 0.09)):
            for c in (-1, 1):
                if rnd.random() < 0.55:
                    box(f"bw{k}{q}{c}", (0.03, 0.004, 0.03), (x + c * bw * 0.22, yb - 0.033, 1.26 + q * 0.09), None, mat=toon(["#FFD78A", "#BFE3FF", "#FF9A6A"][rnd.randrange(3)], emission=2.2, name=f"ac_lit{rnd.randrange(3)}"), bevel=0, outline=0, coll=coll)
    for k in range(9):  # Tokyo Tower far off
        z = 1.2 + k * 0.13
        hw = 0.16 * (1 - k / 9.5) ** 1.5
        for s in (1, -1):
            _seg(coll, f"tw{k}{s}", (1.55 + s * hw, yb - 0.036, z), (1.55 + s * 0.16 * (1 - (k + 1) / 9.5) ** 1.5, yb - 0.036, z + 0.13), 0.008, toon("#FF6A2E", emission=2.4, name="ac_tower"))
    for k in range(5):
        box(f"wm{k}", (0.05, 0.08, 1.6), (0.18 + k * 0.685, yb - 0.05, 1.95), None, mat=iron, bevel=0, outline=0.002, coll=coll)
    for z in (1.18, 1.95, 2.72):
        box(f"wn{z}", (2.8, 0.08, 0.05), (1.55, yb - 0.05, z), None, mat=iron, bevel=0, outline=0.002, coll=coll)
    # pinboard: timetable invitation, sketches, felt hearts, swatches, kids' drawings, strings
    box("pb", (2.5, 0.04, 1.7), (-1.75, yb - 0.02, 1.95), None, mat=toon("#B98C58", pattern="canvas", rough=0.95, name="ac_cork"), bevel=0.005, outline=0.004, coll=coll)
    for n, im, pw, ph, x, z, a in (("p0", "timetable", 0.5, 0.66, -1.72, 2.32, 0.03), ("p1", "sk0", 0.46, 0.6, -2.62, 2.35, -0.04), ("p2", "sk1", 0.46, 0.6, -2.15, 2.4, 0.05), ("p3", "sk2", 0.42, 0.55, -1.2, 2.38, 0.02), ("p4", "sk3", 0.42, 0.55, -0.76, 2.3, -0.06),
                                   ("p5", "kid2", 0.5, 0.375, -2.6, 1.72, 0.05), ("p6", "kid1", 0.44, 0.33, -2.1, 1.65, -0.05), ("p7", "ink1", 0.3, 0.4, -1.65, 1.6, 0.04), ("p8", "kid7", 0.44, 0.33, -1.2, 1.72, -0.03), ("p9", "ink0", 0.3, 0.4, -0.78, 1.6, 0.05)):
        _pic(coll, n, im, pw, ph, (x, yb - 0.046, z), rot=(HP, a, 0))
        sphere(n + "t", 0.013, (x, yb - 0.055, z + ph / 2 - 0.03), (1, 0.6, 1), "#D8383A", outline=0, coll=coll, segs=6)
    for k in range(7):
        _heart(coll, f"ph{k}", (-2.8 + k * 0.36, yb - 0.07, 1.28 + 0.05 * (k % 2)), (0, rnd.uniform(-0.5, 0.5), 0), 0.9, [HOT, PALE, PINK][k % 3])
    # the long table: jeans front and back being worked on, felt sheets, hearts, scissors, thread, lamp
    tx, ty = -0.1, 2.0
    box("tab", (4.3, 1.15, 0.07), (tx, ty, 0.88), None, mat=wood, bevel=0.012, outline=0.004, coll=coll)
    for sx in (-2.0, 0, 2.0):
        for sy in (-0.45, 0.45):
            box(f"tl{sx}{sy}", (0.07, 0.07, 0.85), (tx + sx, ty + sy, 0.425), None, mat=iron, bevel=0.005, outline=0.002, coll=coll)
    box("tsh", (4.0, 0.95, 0.03), (tx, ty, 0.3), None, mat=wood, bevel=0.005, outline=0.003, coll=coll)
    box("cutm", (1.3, 0.8, 0.008), (tx + 0.05, ty, 0.922), "#2F6B54", bevel=0.002, outline=0.001, coll=coll)
    _jeans(coll, "tj", (tx - 0.62, ty - 0.06, 0.94), (-HP, 0, HP), h=1.0)
    _jeans(coll, "tj2", (tx + 1.2, ty + 0.1, 0.94), (-HP, 0, HP + 0.12), back=True, h=1.0)
    for k in range(11):
        _heart(coll, f"thx{k}", (tx - 0.4 + (k % 6) * 0.2, ty - 0.42 + 0.14 * (k // 6) + rnd.uniform(-0.03, 0.03), 0.95), (-HP, 0, rnd.uniform(-2, 2)), 0.9, [HOT, PALE, PINK][k % 3])
    for k in range(5):
        box(f"fst{k}", (0.42, 0.3, 0.012), (tx - 1.85, ty + 0.1, 0.925 + k * 0.013), None, mat=_felt([PINK, "#77787A", PALE, "#D6CBBE", "#2A2B30"][k]), bevel=0.003, outline=0.001, coll=coll, rot=(0, 0, rnd.uniform(-0.12, 0.12)))
    _scissors(coll, "sA", (tx + 0.62, ty - 0.35, 0.93), 35, "#1A1A1C")
    _scissors(coll, "sB", (tx - 1.4, ty - 0.38, 0.93), -50, "#1A1A1C")
    for k in range(7):
        cylinder(f"spl{k}", 0.024, 0.07, (tx - 1.55 + k * 0.075, ty + 0.44, 0.955), [HOT, "#EFE8D8", "#1A1A1C", PINK, "#D9A441", "#8E1E22", PALE][k], outline=0.001, coll=coll, verts=12)
    _seg(coll, "la1", (tx + 1.95, ty + 0.42, 0.92), (tx + 1.75, ty + 0.4, 1.35), 0.012, iron)
    _seg(coll, "la2", (tx + 1.75, ty + 0.4, 1.35), (tx + 1.4, ty + 0.2, 1.62), 0.012, iron)
    cone("la3", 0.12, 0.16, (tx + 1.38, ty + 0.18, 1.48), "#C8352D", coll=coll, outline=0.003)
    _spot(coll, "lamp", (tx + 1.38, ty + 0.18, 1.5), (tx + 1.2, ty, 0.9), energy=60, color=(1, 0.85, 0.62), size_deg=95)
    for k in range(6):  # under the table: boxes, fabric bundles
        box(f"ub{k}", (0.45, 0.6, 0.34), (tx - 1.7 + k * 0.66, ty, 0.49), None, mat=toon(["#B98E5E", "#3A3B40", "#D6CBBE"][k % 3], pattern="canvas", rough=0.95, name=f"ac_ub{k % 3}"), bevel=0.03, outline=0.003, coll=coll)
    # hung on the wall rail at right: the two sides of the finished pair
    _seg(coll, "rail", (w / 2 - 0.32, -2.6, 1.78), (w / 2 - 0.32, 1.2, 1.78), 0.014, iron)
    for k in range(10):
        yy = -2.4 + k * 0.38
        if k in (3, 6):
            _jeans(coll, f"rj{k}", (w / 2 - 0.34, yy, 0.66), (0, 0, -HP), back=k == 6)
            continue
        c = ["#77787A", "#D6CBBE", "#2A2B30", "#B98A5E", "#EDEAE2"][k % 5]
        box(f"rg{k}", (0.42, 0.07, 0.8), (w / 2 - 0.34, yy, 1.34), None, mat=_felt(c), bevel=0.03, outline=0.003, coll=coll)
        torus(f"rgh{k}", 0.03, 0.004, (w / 2 - 0.34, yy, 1.78), "#B8BABD", rot=(0, HP, HP), outline=0, coll=coll, major_seg=12, minor_seg=4)
    # shelves at left: rolls of felt, wool, folded denim, boxes; sewing machine; forms; radio and records
    lx = -w / 2 + 0.24
    for z in (0.4, 0.95, 1.5, 2.05, 2.6):
        box(f"sh{z}", (0.46, 3.9, 0.04), (lx, -0.4, z), None, mat=wood, bevel=0.005, outline=0.003, coll=coll)
    for k in range(5):
        box(f"shp{k}", (0.46, 0.05, 2.75), (lx, -2.33 + k * 0.965, 1.38), None, mat=wood, bevel=0.005, outline=0.003, coll=coll)
    fc = [PINK, "#77787A", "#D6CBBE", HOT, "#2A2B30", "#C9A468", PALE, "#8E1E22", "#EDEAE2", "#6C625E"]
    for r_, z in enumerate((0.42, 0.97, 1.52, 2.07)):
        for c_ in range(4):
            yy = -1.85 + c_ * 0.965
            if (r_ + c_) % 3 == 2:
                for q in range(6):
                    box(f"fd{r_}{c_}{q}", (0.36, 0.34, 0.05), (lx + 0.02, yy - 0.2 + 0.4 * (q % 2), z + 0.03 + 0.055 * (q // 2)), None, mat=toon(["#3E5C82", "#5E7C9A", "#2A3A56"][q % 3], pattern="denim", rough=0.9, name=f"ac_fd{q % 3}"), bevel=0.02, outline=0.002, coll=coll)
            else:
                for q in range(7):
                    cylinder(f"fr{r_}{c_}{q}", 0.062, 0.42, (lx + 0.02, yy - 0.36 + 0.125 * q + (0.06 if q > 5 else 0), z + 0.065), None, mat=_felt(fc[(r_ * 4 + c_ * 3 + q) % 10]), rot=(0, HP, 0), outline=0.002, coll=coll, verts=16)
    box("smt", (0.95, 0.55, 0.05), (2.35, -3.4, 0.74), None, mat=wood, bevel=0.01, outline=0.003, coll=coll)
    _form(coll, "f1", -1.95, 0.85, 22, "#D6CBBE", "fur")
    _form(coll, "f2", 2.05, 1.25, -16, "#1D1E22", "skull")
    _form(coll, "f3", -1.95, -1.0, 40, "#77787A", "coat")
    _patched()
    # sewing machine on its own small table at right
    mx, my = 1.85, -0.75
    box("mt", (0.95, 0.55, 0.05), (mx, my, 0.74), None, mat=wood, bevel=0.01, outline=0.003, coll=coll)
    for sx in (-0.42, 0.42):
        box(f"mtl{sx}", (0.05, 0.5, 0.72), (mx + sx, my, 0.36), None, mat=iron, bevel=0.005, outline=0.002, coll=coll)
    cr = toon("#D8D9D2", rough=0.35, name="ac_mach")
    box("mb", (0.5, 0.2, 0.06), (mx, my, 0.8), None, mat=cr, bevel=0.015, outline=0.003, coll=coll)
    box("mh", (0.13, 0.16, 0.26), (mx + 0.18, my, 0.95), None, mat=cr, bevel=0.03, outline=0.003, coll=coll)
    box("ma", (0.44, 0.13, 0.12), (mx - 0.02, my, 1.06), None, mat=cr, bevel=0.03, outline=0.003, coll=coll)
    box("mn", (0.09, 0.12, 0.17), (mx - 0.19, my, 0.98), None, mat=cr, bevel=0.02, outline=0.002, coll=coll)
    cylinder("mw", 0.07, 0.03, (mx + 0.27, my, 1.03), None, mat=iron, rot=(0, HP, 0), outline=0.002, coll=coll)
    cylinder("msp", 0.022, 0.07, (mx + 0.1, my, 1.16), HOT, outline=0.001, coll=coll)
    box("mden", (0.42, 0.34, 0.025), (mx - 0.22, my - 0.1, 0.785), None, mat=_patched(), bevel=0.01, outline=0.002, coll=coll)
    cylinder("mst", 0.17, 0.06, (mx, my - 0.6, 0.5), "#3A2A22", outline=0.003, coll=coll)
    cylinder("mstp", 0.025, 0.47, (mx, my - 0.6, 0.24), None, mat=iron, outline=0.001, coll=coll)
    for k in range(9):  # paper patterns and felt laid out on the boards
        box(f"pap{k}", (rnd.uniform(0.18, 0.32), rnd.uniform(0.2, 0.36), 0.003), (-1.3 + (k % 4) * 0.8 + rnd.uniform(-0.1, 0.1), -0.1 + (k // 4) * 0.45, 0.002 + 0.0012 * k), None, mat=_felt([PALE, "#D8C7A4", PINK, "#D6CBBE"][k % 4]), bevel=0, outline=0.001, coll=coll, rot=(0, 0, rnd.uniform(-0.7, 0.7)))
    for k in range(5):  # rolls of felt standing in a bin
        cylinder(f"rol{k}", 0.055, 1.15 + 0.07 * (k % 3), (2.45 + 0.1 * math.cos(k * 1.3), 0.35 + 0.1 * math.sin(k * 1.3), 0.62), None, mat=_felt([HOT, "#77787A", PALE, "#C9A468", "#2A2B30"][k]), rot=(0.05 * math.cos(k), 0.05 * math.sin(k), 0), outline=0.002, coll=coll)
    cylinder("rbin", 0.22, 0.42, (2.45, 0.35, 0.21), "#3A3B40", outline=0.004, coll=coll)
    for k in range(60):  # felt snippets on the floor
        box(f"sn{k}", (rnd.uniform(0.02, 0.09), rnd.uniform(0.012, 0.04), 0.004), (rnd.uniform(-2.6, 2.6), rnd.uniform(-1.6, 1.5), 0.003), rnd.choice([PINK, PALE, HOT, "#77787A", "#D6CBBE"]), bevel=0, outline=0, coll=coll, rot=(0, 0, rnd.uniform(0, 3)))
    box("radio", (0.4, 0.16, 0.22), (-0.75, yb - 0.14, 1.06), "#2A2A30", bevel=0.02, outline=0.003, coll=coll)
    for s in (1, -1):
        cylinder(f"rsp{s}", 0.065, 0.01, (-0.75 + s * 0.11, yb - 0.225, 1.05), "#5A5B62", rot=(HP, 0, 0), outline=0.001, coll=coll)
    box("rsh", (0.6, 0.24, 0.03), (-0.75, yb - 0.14, 0.94), None, mat=wood, bevel=0.004, outline=0.002, coll=coll)
    t = person(coll, "maker", 1.0, 2.95, yaw=0, seed=44, top="#2A2B30", prop="work")
    _kit(coll, t, "maker", _face(coll, "maker", 0.84))
    for k, (x, y) in enumerate(((-1.2, 1.5), (0.8, 1.7), (-0.4, -0.9))):
        z = 2.35
        _seg(coll, f"pw{k}", (x, y, h), (x, y, z + 0.1), 0.006, iron)
        cone(f"ps{k}", 0.2, 0.16, (x, y, z), "#23262A", coll=coll, outline=0.003)
        sphere(f"pb{k}", 0.05, (x, y, z - 0.01), (1, 1, 1), None, mat=toon("#FFD9A0", emission=9.0, name="ac_bulb"), outline=0, coll=coll).visible_shadow = False
        _spot(coll, f"pl{k}", (x, y, z - 0.05), (x, y - 0.05, 0), energy=210, color=(1.0, 0.86, 0.66), size_deg=125, blend=0.6)
    lights(sky="#8A93A6", ambient=0.5, sun_color="#FFE9CC", sun_energy=0.05, sun_angle=(60, 0, 20), fill=False)
    area_light("front_soft", (0.3, -4.6, 2.3), energy=340, size=3.0, color="#FFF1DE", rot=(math.radians(72), 0, 0))
    area_light("ceil", (0, 0.4, h - 0.2), energy=210, size=4.0, color="#FFEBD0", rot=(0, 0, 0))
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_low", (0.6, -2.6, 1.5), (0, -0.6, 0.6), energy=130, color=(1, 0.97, 0.92), size_deg=38)
    return {"marks": {"center": (0, -0.7, 0), "far": (0.95, 0.95, 0), "table": (0.05, 1.05, 0), "board": (-1.3, 3.0, 0), "machine": (1.35, -0.2, 0), "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.9, 0), "entrance": (0, -3.4, 0)},
            "surfaces": {"hearts": (tx + 0.05, ty - 0.35, 0.96), "table": (tx + 0.1, ty - 0.3, 0.93), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -4.7, 1.75), "target": (0, 1.4, 1.2)}}


# ================================================================ 4. a hotel room in 1970s New York
def ac_newyork(coll, opts):
    rnd = random.Random(1973)
    w, y0, y1, h = 5.7, -5.2, 3.8, 3.2
    wall = toon("#7C2A28", pattern="plaster", rough=0.9, contrast=0.25, name="ac_nywall")
    trim = toon("#D9C8A4", rough=0.6, name="ac_nytrim")
    dw = toon("#4A2C1B", pattern="wood", scale=1.4, rough=0.45, name="ac_nywood")
    iron = toon("#141416", metallic=0.5, rough=0.45, name="ac_nyiron")
    _shell(coll, w, y0, y1, h, toon("#5C3A24", pattern="planks", scale=1.1, rough=0.35, contrast=0.3, name="ac_nyfloor"), wall, toon("#CDBB98", pattern="plaster", rough=0.95, contrast=0.2, name="ac_nyceil"))
    yb = y1 - 0.05
    for (sx, L, x, y, r) in ((0, w, 0, yb, 0), (1, y1 - y0, w / 2 - 0.03, (y0 + y1) / 2, 1), (-1, y1 - y0, -w / 2 + 0.03, (y0 + y1) / 2, 1)):
        for z, t in ((0.14, 0.28), (h - 0.1, 0.18), (2.75, 0.05)):
            box(f"tr{sx}{z}", (L, 0.05, t) if not r else (0.05, L, t), (x, y, z), None, mat=trim, bevel=0.008, outline=0.003, coll=coll)
    # French window onto the iron balcony: brick tenements, water tanks, lit windows, the hotel's neon
    cx = 0.35
    plane("nsky", 2.0, 2.5, (cx, yb + 0.03, 1.45), (HP, 0, 0), mat=toon("#1B2144", emission=0.7, name="ac_nysky"), coll=coll)
    plane("dusk", 2.0, 0.8, (cx, yb + 0.02, 1.35), (HP, 0, 0), mat=toon("#7A3B4C", emission=0.6, name="ac_nydusk"), coll=coll)
    for k in range(7):
        bw, bh = 0.32, [1.5, 1.15, 1.75, 1.3, 1.95, 1.2, 1.6][k]
        x = cx - 0.95 + k * 0.31
        box(f"nb{k}", (bw, 0.01, bh), (x, yb + 0.01 - 0.001 * k, 0.3 + bh / 2), None, mat=toon(["#4E2620", "#3B1F24", "#5C3026"][k % 3], emission=0.35, name=f"ac_nyb{k % 3}"), bevel=0, outline=0, coll=coll)
        for q in range(int(bh / 0.2)):
            for c in (-1, 1):
                box(f"nw{k}{q}{c}", (0.06, 0.004, 0.1), (x + c * 0.075, yb - 0.004, 0.46 + q * 0.2), None, mat=toon("#FFCF7A", emission=2.0, name="ac_nyl1") if rnd.random() < 0.5 else toon("#1D1A2A", emission=0.2, name="ac_nyl0"), bevel=0, outline=0, coll=coll)
        if k in (1, 5):  # water tank
            cylinder(f"wt{k}", 0.09, 0.17, (x, yb - 0.01, 0.3 + bh + 0.16), None, mat=toon("#2B1A16", emission=0.2, name="ac_tank"), outline=0, coll=coll, verts=12).scale = (1, 0.1, 1)
            cone(f"wtc{k}", 0.1, 0.08, (x, yb - 0.01, 0.3 + bh + 0.28), None, mat=toon("#2B1A16", emission=0.2, name="ac_tank"), coll=coll, outline=0).scale = (1, 0.1, 1)
    _pic(coll, "neon", "hotel", 0.26, 1.17, (cx + 0.72, yb - 0.03, 1.75), emission=5.0)
    _point(coll, "neonl", (cx + 0.6, yb - 0.3, 1.8), 26, (1.0, 0.25, 0.2), 0.2).data.use_shadow = False
    for k in range(13):  # balcony rail with scrolls
        x = cx - 0.95 + k * 0.158
        _seg(coll, f"bal{k}", (x, yb - 0.05, 0.3), (x, yb - 0.05, 1.05), 0.009, iron)
        if k < 12:
            torus(f"scr{k}", 0.055, 0.007, (x + 0.079, yb - 0.05, 0.85 - 0.3 * (k % 2)), None, mat=iron, rot=(HP, 0, 0), outline=0, coll=coll, major_seg=14, minor_seg=4)
    for z in (0.33, 1.05):
        box(f"balr{z}", (2.0, 0.04, 0.03), (cx, yb - 0.05, z), None, mat=iron, bevel=0, outline=0, coll=coll)
    for x in (-1.04, 0, 1.04):
        box(f"fw{x}", (0.08, 0.12, 2.6), (cx + x, yb - 0.09, 1.45), None, mat=trim, bevel=0.008, outline=0.003, coll=coll)
    for z in (0.18, 1.3, 2.1, 2.75):
        box(f"fwh{z}", (2.1, 0.1, 0.05 if z < 2.7 else 0.1), (cx, yb - 0.09, z), None, mat=trim, bevel=0.006, outline=0.002, coll=coll)
    vel = toon("#3B2347", pattern="fleece", rough=0.8, contrast=0.2, name="ac_nyvel")
    for s in (1, -1):
        for k in range(6):
            cylinder(f"cu{s}{k}", 0.055, 2.75, (cx + s * (1.12 + k * 0.075), yb - 0.18 + 0.02 * math.sin(k * 2), 1.42), None, mat=vel, outline=0.001, coll=coll, verts=12, r2=0.045)
    _seg(coll, "crod", (cx - 1.65, yb - 0.18, 2.83), (cx + 1.65, yb - 0.18, 2.83), 0.018, toon("#B08A3E", metallic=0.8, rough=0.3, name="ac_brass"))
    # walls papered with ink drawings, handbills, photos; a wall shelf of books
    for k in range(9):
        r_, c_ = k // 3, k % 3
        _pic(coll, f"il{k}", f"ink{(k * 3 + r_) % 8}", 0.42, 0.56, (-2.5 + c_ * 0.5 + rnd.uniform(-0.03, 0.03), yb - 0.03 - 0.001 * k, 2.42 - r_ * 0.6), rot=(HP, rnd.uniform(-0.08, 0.08), 0))
    for k in range(21):
        yy = -3.6 + (k % 7) * 0.56 + rnd.uniform(-0.03, 0.03)
        _pic(coll, f"ir{k}", f"ink{(k * 5 + k // 7) % 8}", 0.42, 0.56, (w / 2 - 0.05 - 0.001 * (k % 3), yy, 2.35 - (k // 7) * 0.62), rot=(HP, rnd.uniform(-0.08, 0.08), -HP))
    # marble fireplace at left: candles in bottles, mirror, skull, dried roses, books stacked in the grate
    lx = -w / 2
    mar = toon("#CFC6B8", pattern="concrete", rough=0.3, contrast=0.25, name="ac_nymarble")
    fy = 1.4
    for s in (1, -1):
        box(f"fp{s}", (0.26, 0.24, 1.1), (lx + 0.16, fy + s * 0.62, 0.55), None, mat=mar, bevel=0.015, outline=0.004, coll=coll)
    box("fpt", (0.36, 1.65, 0.1), (lx + 0.2, fy, 1.15), None, mat=mar, bevel=0.015, outline=0.004, coll=coll)
    box("fpv", (0.06, 1.0, 1.0), (lx + 0.05, fy, 0.5), "#0C0A0A", bevel=0, outline=0, coll=coll)
    for k in range(12):
        box(f"fbk{k}", (0.24, 0.32, 0.045), (lx + 0.2, fy - 0.2 + 0.38 * (k % 2) + rnd.uniform(-0.03, 0.03), 0.03 + 0.05 * (k // 2)), PALS[(k * 5) % 8], bevel=0.004, outline=0.002, coll=coll, rot=(0, 0, rnd.uniform(-0.2, 0.2)))
    torus("mir", 0.42, 0.045, (lx + 0.05, fy, 1.85), "#B08A3E", rot=(0, HP, 0), outline=0.003, coll=coll).scale = (1.25, 1, 1)
    cylinder("mirg", 0.42, 0.01, (lx + 0.04, fy, 1.85), None, mat=toon("#5A5560", metallic=0.9, rough=0.12, name="ac_nymir"), rot=(0, HP, 0), outline=0, coll=coll).scale = (1.25, 1, 1)
    def candle(n, x, y, z, bot=True):
        if bot:
            cylinder(n + "b", 0.045, 0.2, (x, y, z + 0.1), None, mat=toon("#24472E", rough=0.1, name="ac_bottle"), outline=0.002, coll=coll)
            cylinder(n + "n", 0.018, 0.09, (x, y, z + 0.24), None, mat=toon("#24472E", rough=0.1, name="ac_bottle"), outline=0.001, coll=coll)
            z += 0.27
            for q in range(4):
                sphere(f"{n}w{q}", 0.014, (x + 0.02 * math.cos(q * 1.7), y + 0.02 * math.sin(q * 1.7), z - 0.03 - q * 0.02), (1, 1, 2), "#EFE4C8", outline=0, coll=coll, segs=6)
        cylinder(n + "c", 0.015, 0.14, (x, y, z + 0.07), "#EFE4C8", outline=0.001, coll=coll)
        sphere(n + "f", 0.013, (x, y, z + 0.165), (1, 1, 2.1), None, mat=toon("#FFC45A", emission=14.0, name="ac_flame"), outline=0, coll=coll, segs=10).visible_shadow = False
        _point(coll, n + "l", (x, y, z + 0.2), 7, (1.0, 0.62, 0.28), 0.04).data.use_shadow = False
    for k in range(5):
        candle(f"cd{k}", lx + 0.24, fy - 0.68 + k * 0.33, 1.2, k % 2 == 0)
    # guitar amp and electric guitar, drum-stool, typewriter desk, record player with LPs in crates
    ax, ay = 2.2, 2.9
    box("amp", (0.75, 0.34, 0.62), (ax, ay, 0.33), "#17171A", bevel=0.02, outline=0.004, coll=coll)
    box("ampg", (0.67, 0.01, 0.42), (ax, ay - 0.175, 0.28), None, mat=toon("#A89A78", pattern="canvas", rough=0.9, name="ac_grill"), bevel=0, outline=0.002, coll=coll)
    for k in range(7):
        cylinder(f"ak{k}", 0.016, 0.02, (ax - 0.27 + k * 0.09, ay - 0.18, 0.565), "#E8E4D8", rot=(HP, 0, 0), outline=0, coll=coll, verts=12)
    g = _root(coll, "gtr", (ax - 0.55, ay - 0.05, 0.05), -8)
    gm = toon("#E8E2D0", rough=0.2, name="ac_gtr")
    _kit(coll, g, "gtr", [sphere("g1", 0.17, (0, 0, 0.17), (1, 0.16, 0.95), None, mat=gm, outline=0.004, coll=coll), sphere("g2", 0.13, (0, 0, 0.36), (1, 0.18, 0.95), None, mat=gm, outline=0.004, coll=coll), box("g3", (0.16, 0.012, 0.2), (0.02, -0.03, 0.26), "#8E1E22", bevel=0.03, outline=0, coll=coll),
                          box("g4", (0.045, 0.025, 0.62), (0, -0.012, 0.72), "#5A3520", bevel=0.004, outline=0.002, coll=coll), box("g5", (0.07, 0.025, 0.16), (0.01, -0.01, 1.1), None, mat=gm, bevel=0.01, outline=0.002, coll=coll)] +
         [box(f"gs{k}", (0.0025, 0.003, 0.85), (-0.014 + k * 0.0056, -0.04, 0.65), "#D8DCE0", bevel=0, outline=0, coll=coll) for k in range(6)])
    g.rotation_euler = (-0.16, 0, -0.14)
    dx, dy = -1.75, 2.75
    box("dk", (1.35, 0.62, 0.05), (dx, dy, 0.74), None, mat=dw, bevel=0.01, outline=0.004, coll=coll)
    for sx in (-0.6, 0.6):
        for sy in (-0.24, 0.24):
            cylinder(f"dkl{sx}{sy}", 0.026, 0.72, (dx + sx, dy + sy, 0.36), None, mat=dw, outline=0.002, coll=coll)
    ty_ = toon("#1F2B33", rough=0.35, name="ac_typer")
    box("ty1", (0.34, 0.32, 0.09), (dx - 0.1, dy - 0.06, 0.81), None, mat=ty_, bevel=0.02, outline=0.003, coll=coll)
    cylinder("ty2", 0.028, 0.4, (dx - 0.1, dy + 0.06, 0.9), "#101012", rot=(0, HP, 0), outline=0.002, coll=coll)
    plane("ty3", 0.22, 0.26, (dx - 0.1, dy + 0.09, 1.03), (HP - 0.25, 0, 0), mat=toon("#F2EBD6", name="ac_page"), coll=coll)
    for k in range(27):
        cylinder(f"tk{k}", 0.009, 0.012, (dx - 0.22 + (k % 9) * 0.03, dy - 0.2 + (k // 9) * 0.035, 0.862 + 0.008 * (k // 9)), "#E8E2D0", outline=0, coll=coll, verts=8)
    for k in range(6):
        plane(f"pg{k}", 0.2, 0.27, (dx + 0.32 + rnd.uniform(-0.1, 0.1), dy + rnd.uniform(-0.12, 0.12), 0.769 + 0.001 * k), (0, 0, rnd.uniform(-0.6, 0.6)), mat=toon("#EFE6CE", name="ac_page2"), coll=coll)
    candle("cdk", dx + 0.58, dy + 0.18, 0.765)
    cylinder("cup", 0.035, 0.08, (dx - 0.5, dy - 0.15, 0.805), "#E9E4D6", outline=0.002, coll=coll)
    for k in range(9):
        _seg(coll, f"pen{k}", (dx - 0.5, dy + 0.15, 0.78), (dx - 0.5 + 0.05 * math.cos(k), dy + 0.15 + 0.05 * math.sin(k), 0.96), 0.005, toon(["#1A1A1C", "#B3201E", "#D9A441"][k % 3], name=f"ac_pen{k % 3}"))
    # record player on a crate, LPs leaning and on the floor
    rx, ry = 2.2, 0.85
    box("crt", (0.6, 0.5, 0.42), (rx, ry, 0.21), None, mat=dw, bevel=0.01, outline=0.004, coll=coll)
    box("rp", (0.46, 0.38, 0.1), (rx, ry, 0.47), "#C9C2B0", bevel=0.015, outline=0.003, coll=coll)
    cylinder("rpd", 0.155, 0.012, (rx - 0.04, ry, 0.53), "#101012", outline=0.001, coll=coll)
    cylinder("rpl", 0.05, 0.014, (rx - 0.04, ry, 0.531), "#C8352D", outline=0, coll=coll)
    _seg(coll, "rpa", (rx + 0.17, ry + 0.12, 0.56), (rx + 0.04, ry - 0.08, 0.545), 0.007, toon("#C9CED3", metallic=0.9, rough=0.25, name="ac_steel"))
    for k in range(5):
        _pic(coll, f"lpw{k}", f"lp{k}", 0.32, 0.32, (rx - 0.35 - k * 0.06, ry - 0.55 - 0.05 * k, 0.17), rot=(HP - 0.25, 0, -0.5 + 0.1 * k))
    for k in range(4):
        _pic(coll, f"lpf{k}", f"lp{(k + 2) % 6}", 0.32, 0.32, (1.75 + rnd.uniform(-0.2, 0.3), 0.1 + k * 0.2, 0.005 + 0.002 * k), rot=(0, 0, rnd.uniform(-1, 1)))
    # mattress bed with a striped Indian blanket, kilim rug, scarf over a lamp, coat hook with a black jacket
    bx, by = 2.1, -1.15
    box("mat1", (1.35, 2.1, 0.26), (bx, by, 0.15), "#E5DCC6", bevel=0.06, outline=0.004, coll=coll)
    box("blk", (1.4, 1.55, 0.08), (bx, by - 0.3, 0.31), None, mat=toon("#A33A2C", pattern="stripes", scale=1.2, contrast=0.5, rough=0.95, name="ac_blanket"), bevel=0.035, outline=0.003, coll=coll)
    for k in range(3):
        box(f"pil{k}", (0.5, 0.34, 0.16), (bx - 0.3 + k * 0.32, by + 0.82, 0.38 + 0.03 * k), ["#E9E2CF", "#3B2347", "#C98A2E"][k], bevel=0.07, outline=0.003, coll=coll, rot=(0.5, 0, 0.2 * (k - 1)))
    box("rug", (2.3, 2.6, 0.014), (0.25, 0.2, 0.008), None, mat=toon("#7A2320", pattern="fleece", rough=0.95, name="ac_rug"), bevel=0.004, outline=0.002, coll=coll)
    for k in range(5):
        for q in range(4):
            box(f"rgd{k}{q}", (0.22, 0.22, 0.004), (0.25 - 0.88 + k * 0.44, -0.75 + q * 0.62, 0.0165), ["#D9A441", "#1F3A4A", "#E5DCC6"][(k + q) % 3], bevel=0, outline=0, coll=coll, rot=(0, 0, math.pi / 4))
    for k in range(26):
        for s in (1, -1):
            _seg(coll, f"frg{k}{s}", (0.25 - 1.12 + k * 0.09, 0.2 + s * 1.3, 0.01), (0.25 - 1.12 + k * 0.09, 0.2 + s * 1.37, 0.004), 0.004, trim)
    cylinder("flp", 0.014, 1.5, (2.6, 1.75, 0.75), "#B08A3E", outline=0.001, coll=coll)
    cone("fls", 0.22, 0.26, (2.6, 1.75, 1.5), None, mat=toon("#E8743A", emission=1.6, name="ac_lampshade"), coll=coll, outline=0.003)
    _point(coll, "fll", (2.5, 1.55, 1.55), 40, (1.0, 0.6, 0.3), 0.15).data.use_shadow = False
    # exposed pipes, radiator
    _seg(coll, "stp", (w / 2 - 0.12, 3.6, 0), (w / 2 - 0.12, 3.6, h), 0.05, trim)
    _bulb(coll, "bb", 0.2, 0.9, 2.65, h, 60)
    lights(sky="#3A2C3E", ambient=0.45, sun_color="#FFD9A8", sun_energy=0.03, sun_angle=(60, 0, 20), fill=False)
    area_light("front_soft", (0.4, -4.4, 2.3), energy=320, size=2.8, color="#FFE3C2", rot=(math.radians(72), 0, 0))
    area_light("ceil", (0, 0.8, h - 0.2), energy=75, size=3.5, color="#FFD3A0", rot=(0, 0, 0))
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_low", (0.7, -2.6, 1.3), (0, -0.6, 0.4), energy=130, color=(1, 0.95, 0.88), size_deg=36)
    return {"marks": {"center": (0, -0.7, 0), "far": (0.45, 2.3, 0), "window": (0.3, 2.6, 0), "strum": (0.3, 1.25, -8), "desk": (-1.4, 1.95, 0), "left": (-0.75, -0.8, 10), "right": (0.8, -0.8, -10), "front": (0, -1.8, 0), "entrance": (0, -3.2, 0)},
            "surfaces": {"desk": (dx + 0.3, dy, 0.77), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -4.5, 1.7), "target": (0, 1.4, 1.3)}}


# ================================================================ 5. a second-hand clothes shop, Tokyo
def ac_shop(coll, opts):
    rnd = random.Random(2)
    w, y0, y1, h = 5.9, -5.6, 3.9, 3.0
    wood = toon("#A8743F", pattern="wood", scale=1.3, rough=0.5, name="ac_shwood")
    dw = toon("#6A4426", pattern="wood", scale=1.3, rough=0.5, name="ac_shdwood")
    iron = toon("#26272A", metallic=0.6, rough=0.4, name="ac_iron2")
    wall = toon("#E9DFC8", pattern="plaster", rough=0.95, contrast=0.14, name="ac_shwall")
    _shell(coll, w, y0, y1, h, toon("#8C6440", pattern="planks", scale=1.2, rough=0.3, contrast=0.3, name="ac_shfloor"), wall, toon("#B78A58", pattern="planks", scale=0.9, rough=0.7, contrast=0.2, name="ac_shceil"))
    yb = y1 - 0.05
    for k in range(5):  # beams
        box(f"bm{k}", (w, 0.16, 0.2), (0, -4.6 + k * 2.0, h - 0.1), None, mat=dw, bevel=0.01, outline=0.004, coll=coll)
    # back wall: the heart jeans hung front and back under spots, sign above, shelf of folded denim below, band tees
    box("pan", (2.7, 0.05, 1.75), (0, yb - 0.01, 1.55), None, mat=dw, bevel=0.008, outline=0.004, coll=coll)
    _seg(coll, "jr", (-1.25, yb - 0.14, 2.28), (1.25, yb - 0.14, 2.28), 0.016, iron)
    for k, (x, bk) in enumerate(((-0.75, False), (0.0, True), (0.75, False))):
        j = P.ac_jeans(f"hj{k}", bk, coll=coll)
        j.location = (x, yb - 0.14, 1.15)
        _spot(coll, f"js{k}", (x, yb - 1.3, h - 0.25), (x, yb - 0.1, 1.6), energy=75, color=(1.0, 0.92, 0.8), size_deg=38)
        cylinder(f"jsc{k}", 0.05, 0.14, (x, yb - 1.3, h - 0.27), None, mat=iron, rot=(0.6, 0, 0), outline=0.002, coll=coll)
        _pic(coll, f"jt{k}", "tag", 0.1, 0.14, (x + 0.2, yb - 0.22, 2.08), rot=(HP, 0.1, 0))
    _pic(coll, "sg", "shop", 2.0, 0.5, (0, yb - 0.05, 2.72))
    box("sgb", (2.08, 0.04, 0.58), (0, yb - 0.02, 2.72), None, mat=dw, bevel=0.01, outline=0.004, coll=coll)
    box("bshf", (2.7, 0.45, 0.05), (0, yb - 0.24, 0.9), None, mat=wood, bevel=0.008, outline=0.004, coll=coll)
    box("bshf2", (2.7, 0.45, 0.05), (0, yb - 0.24, 0.42), None, mat=wood, bevel=0.008, outline=0.004, coll=coll)
    for q, z in enumerate((0.05, 0.46)):
        for c in range(6):
            for s in range(5):
                box(f"fd{q}{c}{s}", (0.36, 0.36, 0.06), (-1.1 + c * 0.44, yb - 0.24, z + 0.03 + s * 0.066), None, mat=toon(["#3E5C82", "#5E7C9A", "#2A3A56", "#8CA5BC", "#1C1E24"][(c + s * 2) % 5], pattern="denim", rough=0.9, name=f"ac_shd{(c + s * 2) % 5}"), bevel=0.022, outline=0.002, coll=coll)
    for s in (1, -1):  # tees and jerseys pinned high either side
        for k in range(4):
            x, z = s * (1.68 + 0.68 * (k % 2)), 2.45 - 0.78 * (k // 2)
            c = ["#1C1C20", "#C8453B", "#E9E2CF", "#2F5D8C", "#E0A52E", "#5B7F52", "#7A4A86", "#F0EDE4"][k + (4 if s > 0 else 0)]
            m = toon(c, pattern="canvas", rough=0.95, name=f"ac_tee{c}")
            box(f"te{s}{k}", (0.4, 0.03, 0.52), (x, yb - 0.04, z), None, mat=m, bevel=0.02, outline=0.003, coll=coll)
            for a in (1, -1):
                box(f"tes{s}{k}{a}", (0.2, 0.03, 0.17), (x + a * 0.25, yb - 0.04, z + 0.16), None, mat=m, bevel=0.02, outline=0.002, coll=coll, rot=(0, a * 0.6, 0))
            _pic(coll, f"teg{s}{k}", f"lp{(k + s) % 6}", 0.2, 0.2, (x, yb - 0.062, z + 0.05))
    # long packed rails down both sides, shoes under them, hats and bags on top
    cols = ["#7B2C3A", "#2F4F3A", "#C9A468", "#1D1E22", "#3E5C82", "#D8D2C2", "#8A5A2E", "#5A5F3E", "#B9502E", "#44506A", "#A98A9A", "#E0C04A", "#2A6A6E"]
    pats = ["fleece", "plaid", "cord", "leather", "denim", "knit", "canvas", "stripes"]
    for s in (1, -1):
        x = s * (w / 2 - 0.5)
        for yy in (-4.4, -1.2, 2.0):
            _seg(coll, f"rp{s}{yy}", (x, yy, 0), (x, yy, 1.62), 0.02, iron)
        _seg(coll, f"rl{s}", (x, -4.5, 1.6), (x, 2.1, 1.6), 0.018, iron)
        n = 62
        for k in range(n):
            yy = -4.35 + k * 6.3 / n
            c, p_ = cols[(k * 7 + (s > 0) * 3) % 13], pats[(k * 5) % 8]
            L = rnd.uniform(0.6, 0.98)
            box(f"rg{s}{k}", (0.46, 0.06, L), (x + rnd.uniform(-0.02, 0.02), yy, 1.54 - L / 2), None, mat=toon(c, pattern=p_, contrast=0.35 if p_ in ("plaid", "stripes") else 0.2, rough=0.9, name=f"ac_g{c}{p_}"), bevel=0.022, outline=0.002, coll=coll, rot=(0, 0, rnd.uniform(-0.05, 0.05)))
            if k % 9 == 4:
                _pic(coll, f"rt{s}{k}", "tag", 0.08, 0.11, (x - s * 0.25, yy, 1.2), rot=(HP, 0, -s * HP))
        box(f"tshf{s}", (0.5, 6.7, 0.04), (x, -1.2, 1.86), None, mat=wood, bevel=0.006, outline=0.003, coll=coll)
        for k in range(11):
            yy = -4.2 + k * 0.6
            c = cols[(k * 5 + 2) % 13]
            if k % 3 == 0:  # hats
                cylinder(f"hb{s}{k}", 0.17, 0.014, (x, yy, 1.89), c, outline=0.002, coll=coll)
                cylinder(f"hc{s}{k}", 0.1, 0.12, (x, yy, 1.95), c, outline=0.002, coll=coll, r2=0.085, bevel=0.015)
            elif k % 3 == 1:  # leather bags
                box(f"bg{s}{k}", (0.18, 0.34, 0.22), (x, yy, 1.99), None, mat=toon(["#7A4A28", "#2A1C16", "#A8743F"][k % 3 - 1], pattern="leather", rough=0.4, name=f"ac_bag{k % 3}"), bevel=0.03, outline=0.003, coll=coll)
                torus(f"bgh{s}{k}", 0.08, 0.01, (x, yy, 2.12), "#2A1C16", rot=(0, HP, 0), outline=0, coll=coll, major_seg=16, minor_seg=5)
            else:
                for q in range(4):
                    box(f"ft{s}{k}{q}", (0.32, 0.34, 0.05), (x, yy, 1.905 + q * 0.055), cols[(k + q * 3) % 13], bevel=0.02, outline=0.002, coll=coll)
            for q in (0.0, 0.13):  # shoes on the floor below
                box(f"sh{s}{k}{q}", (0.27, 0.095, 0.08), (x - s * 0.05, yy + q, 0.06), ["#17150F", "#5A3320", "#EDEAE2", "#8E1E22"][k % 4], bevel=0.03, outline=0.002, coll=coll)
                cylinder(f"sht{s}{k}{q}", 0.045, 0.14 if k % 2 else 0.05, (x + s * 0.05, yy + q, 0.14), ["#17150F", "#5A3320", "#EDEAE2", "#8E1E22"][k % 4], outline=0.001, coll=coll, verts=12)
        for k in range(6):  # posters above
            _pic(coll, f"po{s}{k}", ["ink3", "lp1", "ink7", "lp0", "ink1", "lp4"][k], 0.42, 0.5 if k % 2 == 0 else 0.42, (s * (w / 2 - 0.03), -3.8 + k * 1.05, 2.55), rot=(HP, 0, -s * HP))
    # table in the middle back: folded knits, a bowl of badges, a felt heart, magnifier; counter with till at right
    tx, ty = -1.45, 1.9
    box("tb", (1.15, 0.75, 0.05), (tx, ty, 0.72), None, mat=wood, bevel=0.012, outline=0.004, coll=coll)
    for sx in (-0.5, 0.5):
        for sy in (-0.3, 0.3):
            cylinder(f"tbl{sx}{sy}", 0.028, 0.7, (tx + sx, ty + sy, 0.35), None, mat=dw, outline=0.002, coll=coll)
    for k in range(3):
        for q in range(4):
            box(f"kn{k}{q}", (0.3, 0.32, 0.055), (tx - 0.38 + k * 0.38, ty + 0.12, 0.775 + q * 0.058), None, mat=toon(cols[(k * 4 + q * 3) % 13], pattern="knit", scale=2, rough=0.95, name=f"ac_kn{(k * 4 + q * 3) % 13}"), bevel=0.02, outline=0.002, coll=coll)
    cylinder("bowl", 0.1, 0.05, (tx - 0.3, ty - 0.24, 0.77), "#3E7FC1", outline=0.002, coll=coll, r2=0.13)
    for k in range(14):
        cylinder(f"bdg{k}", 0.022, 0.008, (tx - 0.3 + rnd.uniform(-0.08, 0.08), ty - 0.24 + rnd.uniform(-0.08, 0.08), 0.8 + rnd.uniform(0, 0.02)), PALS[k % 8], outline=0, coll=coll, verts=12)
    for k in range(3):
        _heart(coll, f"sh{k}", (tx + 0.1 + k * 0.16, ty - 0.22, 0.765), (-HP, 0, 0.4 * k), 0.9, [HOT, PALE, PINK][k])
    cx_, cy_ = 1.65, 2.15
    box("ctr", (1.25, 0.55, 0.92), (cx_, cy_, 0.46), None, mat=dw, bevel=0.015, outline=0.004, coll=coll)
    box("ctt", (1.35, 0.62, 0.05), (cx_, cy_, 0.95), None, mat=wood, bevel=0.01, outline=0.003, coll=coll)
    for k in range(9):
        _pic(coll, f"stk{k}", ["lp0", "lp1", "lp2", "lp3", "lp4", "lp5", "ink3", "ink7", "tag"][k], 0.16, 0.16, (cx_ - 0.5 + (k % 5) * 0.24, cy_ - 0.282, 0.68 - 0.24 * (k // 5)), rot=(HP, rnd.uniform(-0.25, 0.25), 0))
    till = P.build("cash_register", "till", {}, coll)
    till.location = (cx_ + 0.32, cy_, 0.975)
    cylinder("jar", 0.05, 0.12, (cx_ - 0.45, cy_ + 0.05, 1.035), None, mat=_glass_mat(), outline=0.001, coll=coll)
    for k in range(6):
        sphere(f"cnd{k}", 0.018, (cx_ - 0.45 + 0.02 * math.cos(k), cy_ + 0.05 + 0.02 * math.sin(k), 0.99 + 0.013 * k), (1, 1, 1), PALS[k], outline=0, coll=coll, segs=8)
    s_ = person(coll, "keeper", cx_ - 0.1, cy_ + 0.65, yaw=0, seed=71, top="#5A5F3E")
    _kit(coll, s_, "keeper", _face(coll, "keeper", 0.84) + [sphere("kcap", 0.14, (0, 0.005, 1.6), (1, 1.05, 0.85), "#C8453B", outline=0.003, coll=coll, cut_below=0.1, segs=18)])
    # noren curtain over the fitting room at the back right, mannequin, plants, paper lanterns, rug, stool
    for k in range(2):
        o = plane(f"nrb{k}", 0.38, 0.8, (2.3 + k * 0.4, yb - 0.1 + 0.03 * k, 1.05), (HP, 0, 0.1 * (k * 2 - 1)), mat=toon("#24365F", pattern="canvas", rough=0.95, name="ac_noren"), coll=coll)
    for k in range(4):
        x, y = (-1.9, -1.35, 1.9, -0.75)[k], (0.4, 2.7, -0.2, -1.6)[k]
        z = 2.45
        _seg(coll, f"lw{k}", (x, y, h), (x, y, z + 0.2), 0.005, iron)
        sphere(f"ln{k}", 0.19, (x, y, z), (1, 1, 0.92), None, mat=toon("#FFE2AE", emission=2.1, name="ac_lantern"), outline=0, coll=coll, segs=20).visible_shadow = False
        for q in range(6):
            zz = -0.14 + q * 0.056
            torus(f"lr{k}{q}", math.sqrt(max(0.001, 0.19 ** 2 - (zz / 0.92) ** 2)) + 0.001, 0.003, (x, y, z + zz), "#C99A5A", outline=0, coll=coll, major_seg=24, minor_seg=4)
        _point(coll, f"lpp{k}", (x, y, z - 0.02), 46, (1.0, 0.82, 0.58), 0.18)
    for k, (x, y, sz) in enumerate(((-2.45, 3.1, 1.0), (2.35, -2.9, 0.9))):
        p_ = P.build("plant", f"pl{k}", {"size": sz, "seed": 3 + k}, coll)
        p_.location = (x, y, 0)
    box("rug", (2.1, 3.0, 0.014), (0, -0.6, 0.008), None, mat=toon("#9A3B2C", pattern="fleece", rough=0.95, name="ac_shrug"), bevel=0.004, outline=0.002, coll=coll)
    for k in range(2):
        box(f"rgb{k}", (1.9 - 0.22 * k, 2.8 - 0.22 * k, 0.004), (0, -0.6, 0.016 + 0.002 * k), ["#E3C98A", "#2F4A5C"][k], bevel=0, outline=0, coll=coll)
    box("rgc", (1.55, 2.45, 0.004), (0, -0.6, 0.021), None, mat=toon("#9A3B2C", pattern="fleece", rough=0.95, name="ac_shrug"), bevel=0, outline=0, coll=coll)
    lights(sky="#D9CDB4", ambient=0.42, sun_color="#FFEFD2", sun_energy=0.15, sun_angle=(55, 0, 25), fill=False)
    area_light("front_soft", (0.3, -4.8, 2.4), energy=300, size=3.2, color="#FFF2DE", rot=(math.radians(72), 0, 0))
    area_light("ceil", (0, 0.6, h - 0.3), energy=85, size=4.0, color="#FFEBCB", rot=(0, 0, 0))
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_low", (0.6, -2.6, 1.4), (0, -0.6, 0.5), energy=130, color=(1, 0.97, 0.92), size_deg=38)
    return {"marks": {"center": (0, -0.7, 0), "far": (0.1, 1.9, 0), "wall": (0.05, 2.35, 0), "rail": (-1.6, -0.4, 40), "browse": (1.75, 0.5, -70), "browse2": (1.7, -0.9, -60), "left": (-0.8, -0.8, 10), "right": (0.8, -0.8, -10), "front": (0, -1.9, 0), "entrance": (0, -3.5, 0)},
            "surfaces": {"counter": (cx_ - 0.1, cy_, 0.98), "table": (tx + 0.1, ty - 0.25, 0.75), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -4.8, 1.7), "target": (0, 1.5, 1.3)}}
