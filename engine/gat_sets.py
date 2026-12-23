"""Five sets for the Maison Margiela GAT video: a West German barracks sports hall, an Austrian army
surplus shop, Margiela's white Paris studio (from the magazine photos of it), the spring 1999 show in the
empty house on rue Ferou (from the runway photos) and an Italian shoe workshop."""
import math
import random

import bpy

import gat_shoe as G
import props as P
from common import box, capsule, cone, cylinder, plane, sphere, toon, torus
from look import area_light, lights
from sets import _dust_sheet, _glass_mat, _lab_coat, _last, _seg, _spot, person

HP = math.pi / 2


def _img(n):
    return P._logo_img(f"gat-{n}")


def _pic(coll, name, img, w, h, loc, rot=(HP, 0, 0), emission=0.0, rough=0.7):
    """A flat print (poster, sign, label) with the picture mapped once across it."""
    path = _img(img)
    key = f"gtpic_{img}_{emission}"
    m = bpy.data.materials.get(key)
    if m is None:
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


def _shell(coll, w, y0, y1, h, floor, wall, ceil, front=True):
    d, yc = y1 - y0, (y0 + y1) / 2
    plane("floor", w, d, (0, yc, 0), mat=floor, coll=coll)
    plane("wall_back", w, h, (0, y1, h / 2), (HP, 0, 0), mat=wall, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d, h, (sx * w / 2, yc, h / 2), (HP, 0, -sx * HP), mat=wall, coll=coll)
    plane("ceiling", w, d, (0, yc, h), (math.pi, 0, 0), mat=ceil, coll=coll)


def _point(coll, name, loc, energy, color, r=0.06):
    lt = bpy.data.lights.new(name, "POINT")
    lt.energy, lt.color, lt.shadow_soft_size = energy, color, r
    lo = bpy.data.objects.new(name, lt)
    coll.objects.link(lo)
    lo.location = loc
    return lo


def _kit(coll, root, name, parts):
    for o in parts:
        o.parent = root
    return root


def _face(coll, name, hip, brow="#1A120E", beard=False):
    z = hip + 0.72
    ps = []
    for sx in (1, -1):
        ps += [sphere(f"{name}_eye{sx}", 0.017, (sx * 0.043, -0.116, z + 0.012), (1, 0.45, 1.15), "#F5F2EC", outline=0, coll=coll, segs=10),
               sphere(f"{name}_pup{sx}", 0.009, (sx * 0.043, -0.1245, z + 0.01), (1, 0.4, 1.1), "#17120F", outline=0, coll=coll, segs=8),
               box(f"{name}_brow{sx}", (0.036, 0.008, 0.007), (sx * 0.043, -0.121, z + 0.042), brow, bevel=0.003, outline=0, coll=coll, rot=(0, sx * 0.12, 0))]
    ps += [sphere(f"{name}_nose", 0.015, (0, -0.13, z - 0.016), (0.8, 1, 1.2), "#B9805E", outline=0, coll=coll, segs=8),
           box(f"{name}_mouth", (0.04, 0.006, 0.006), (0, -0.119, z - 0.052), "#7A3F36", bevel=0.002, outline=0, coll=coll)]
    if beard:
        ps.append(sphere(f"{name}_beard", 0.075, (0, -0.062, z - 0.075), (1, 0.85, 0.7), brow, outline=0, coll=coll, segs=14))
    return ps


def _gats_on(coll, root, name, variant, k=0.86, sx_=0.085):
    for sx in (1, -1):
        o = G.build(f"{name}_{sx}", sx * sx_, coll, k=k, variant=variant)[0]
        o.location.y = 0.02
        o.rotation_euler = (0, 0, math.radians(sx * 6))
        o.parent = root


# ================================================================ 1. the barracks sports hall
def _soldier(coll, name, x, y, yaw, seed, arms=None, z=0.0, seated=False):
    """A conscript in the blue barracks tracksuit with a white stripe, in GATs."""
    blue = toon("#1F3C7A", pattern="canvas", rough=0.75, name="gt_track")
    r = person(coll, name, x, y, yaw=yaw, seed=seed, top="#1F3C7A", leg_mat=blue, prop=arms, seated=seated)
    hip = 0.47 if seated else 0.84
    ps = _face(coll, name, hip)
    ps += [box(f"{name}_zip", (0.008, 0.008, 0.4), (0, -0.152, hip + 0.36), "#E9E6DC", bevel=0, outline=0, coll=coll),
           cylinder(f"{name}_col", 0.075, 0.05, (0, 0, hip + 0.6), "#18305F", outline=0.002, coll=coll)]
    for i, c in enumerate(("#151515", "#B3201E", "#E0B12A")):  # small flag on the chest
        ps.append(box(f"{name}_fl{i}", (0.04, 0.006, 0.008), (0.07, -0.142, hip + 0.47 - i * 0.008), c, bevel=0, outline=0, coll=coll))
    if not seated:
        for sx in (1, -1):
            ps.append(box(f"{name}_st{sx}", (0.006, 0.03, 0.66), (sx * 0.147, 0, 0.45), "#EDEAE0", bevel=0, outline=0, coll=coll))
        _gats_on(coll, r, name, "white")
    r.location.z = z
    return _kit(coll, r, name, ps)


def gt_gym(coll, opts):
    rnd = random.Random(1984)
    w, y0, y1, h = 13.0, -8.5, 10.5, 6.6
    floor = toon("#A8713D", pattern="planks", scale=0.7, rough=0.16, contrast=0.12, name="gt_parquet")
    brick = toon("#C9A878", pattern="bricks", scale=1.0, rough=0.85, name="gt_brick")
    _shell(coll, w, y0, y1, h, floor, brick, toon("#CFC8B6", pattern="planks", scale=0.5, rough=0.8, contrast=0.1, name="gt_gceil"))
    wood = toon("#B98A55", pattern="wood", scale=1.5, rough=0.45, name="gt_wood")
    dwood = toon("#7C5430", pattern="wood", scale=1.5, rough=0.5, name="gt_dwood")
    steel = toon("#8E9296", metallic=0.7, rough=0.4, name="gt_steel")
    grn = toon("#4C6A58", rough=0.45, name="gt_green")
    leather = toon("#7A4A28", pattern="leather", rough=0.4, name="gt_leather")
    mat_b = toon("#2B5C94", pattern="leather", rough=0.5, name="gt_mat")
    white = "#EFECE2"
    # court markings: handball (yellow), volleyball (red), basketball (white), badminton (green)
    for col, x, dy, ly in (("#E8C22F", 4.6, 0.0, 16.0), ("#C2352B", 3.2, 0.5, 13.0), ("#F1EEE6", 5.4, 0.0, 17.0), ("#2F7A4C", 2.2, 0.5, 11.0)):
        for sx in (1, -1):
            box(f"ln{col}{sx}", (0.05, ly, 0.003), (sx * x, 0.8, 0.0025), col, bevel=0, outline=0, coll=coll)
        for q, yy in enumerate((0.8 - ly / 2, 0.8, 0.8 + ly / 2)):
            box(f"lx{col}{q}", (2 * x, 0.05, 0.003), (0, yy, 0.0028), col, bevel=0, outline=0, coll=coll)
    torus("circle", 1.8, 0.022, (0, 0.8, -0.018), "#F1EEE6", outline=0, coll=coll, major_seg=60, minor_seg=4)
    torus("arc6m", 4.0, 0.025, (0, 9.2, -0.02), "#E8C22F", outline=0, coll=coll, major_seg=70, minor_seg=4)
    # timber impact wall below, high window band above, steel trusses
    for sx in (1, -1):
        box(f"panel{sx}", (0.06, y1 - y0, 2.3), (sx * (w / 2 - 0.03), (y0 + y1) / 2, 1.15), None, mat=wood, bevel=0, outline=0, coll=coll)
        for k in range(16):
            box(f"pj{sx}{k}", (0.012, 0.012, 2.3), (sx * (w / 2 - 0.066), y0 + 0.6 + k * 1.2, 1.15), None, mat=dwood, bevel=0, outline=0, coll=coll)
        for k in range(7):
            yy = -6.6 + k * 2.6
            plane(f"gwin{sx}{k}", 2.2, 1.7, (sx * (w / 2 - 0.02), yy, 4.6), (HP, 0, -sx * HP), mat=toon("#DCE8F2", emission=1.5, name="gt_sky"), coll=coll)
            for q in (-1.1, -0.37, 0.37, 1.1):
                box(f"gwv{sx}{k}{q}", (0.07, 0.05, 1.75), (sx * (w / 2 - 0.05), yy + q, 4.6), None, mat=grn, bevel=0, outline=0, coll=coll)
            for q in (-0.87, 0.0, 0.87):
                box(f"gwh{sx}{k}{q}", (0.07, 2.25, 0.05), (sx * (w / 2 - 0.05), yy, 4.6 + q), None, mat=grn, bevel=0, outline=0, coll=coll)
            box(f"rad{sx}{k}", (0.14, 1.5, 0.5), (sx * (w / 2 - 0.13), yy, 2.75), "#DCD6C6", bevel=0.01, outline=0.002, coll=coll)
            for q in range(10):
                box(f"radf{sx}{k}{q}", (0.16, 0.04, 0.46), (sx * (w / 2 - 0.14), yy - 0.68 + q * 0.15, 2.75), "#E6E0D0", bevel=0.006, outline=0, coll=coll)
    for k in range(6):
        yy = -6 + k * 3.0
        for z in (h - 0.12, h - 0.75):
            box(f"tr{k}{z}", (w, 0.09, 0.09), (0, yy, z), None, mat=grn, bevel=0, outline=0.002, coll=coll)
        for q in range(14):
            a = -w / 2 + q * w / 14
            _seg(coll, f"td{k}{q}", (a, yy, h - (0.12 if q % 2 else 0.75)), (a + w / 14, yy, h - (0.75 if q % 2 else 0.12)), 0.018, grn)
        for sx in (-3.2, 0, 3.2):  # caged tubes between the trusses
            box(f"tb{k}{sx}", (1.7, 0.2, 0.06), (sx, yy + 1.5, h - 0.8), None, mat=toon("#F6F8F0", emission=3.0, name="gt_tube"), bevel=0, outline=0, coll=coll)
            for q in range(8):
                box(f"tc{k}{sx}{q}", (0.012, 0.24, 0.1), (sx - 0.8 + q * 0.23, yy + 1.5, h - 0.82), None, mat=steel, bevel=0, outline=0, coll=coll)
    # back wall: wall bars either side, handball goal, basketball hoop, clock, loudspeakers, doors
    yb = y1 - 0.05
    box("bpanel", (w, 0.06, 2.3), (0, yb, 1.15), None, mat=wood, bevel=0, outline=0, coll=coll)
    for u, bx in enumerate((-5.3, -4.3, -3.3, 3.3, 4.3, 5.3)):
        for sx in (-0.45, 0.45):
            box(f"wbp{u}{sx}", (0.05, 0.14, 2.7), (bx + sx, yb - 0.12, 1.4), None, mat=dwood, bevel=0.005, outline=0.002, coll=coll)
        for k in range(14):
            cylinder(f"wbr{u}{k}", 0.019, 0.9, (bx, yb - 0.17, 0.2 + k * 0.185), None, mat=wood, rot=(0, HP, 0), outline=0.001, coll=coll)
    gz, gx = 2.0, 1.5
    for i in range(10):  # red and white goal posts
        c = "#C2352B" if i % 2 else white
        for sx in (1, -1):
            box(f"gp{sx}{i}", (0.08, 0.08, 0.2), (sx * gx, yb - 1.3, 0.1 + i * 0.2), c, bevel=0, outline=0.002, coll=coll)
    for i in range(15):
        box(f"gb{i}", (0.2, 0.08, 0.08), (-1.4 + i * 0.2, yb - 1.3, gz + 0.04), "#C2352B" if i % 2 else white, bevel=0, outline=0.002, coll=coll)
    net = toon("#D9D8D0", rough=0.9, name="gt_net")
    for k in range(16):
        a = -gx + k * 0.2
        _seg(coll, f"nv{k}", (a, yb - 0.75, gz), (a, yb - 0.45, 0.02), 0.004, net)
        _seg(coll, f"nt{k}", (a, yb - 1.3, gz), (a, yb - 0.75, gz), 0.004, net)
    for k in range(11):
        f = k / 10
        _seg(coll, f"nh{k}", (-gx, yb - 0.75 + 0.3 * f, gz * (1 - f)), (gx, yb - 0.75 + 0.3 * f, gz * (1 - f)), 0.004, net)
    box("hoopb", (1.8, 0.05, 1.05), (0, yb - 0.9, 3.55), white, bevel=0.01, outline=0.004, coll=coll)
    for (dx, dz, a, b) in ((0, 0.12, 0.6, 0.04), (0, -0.33, 0.6, 0.04), (-0.3, -0.1, 0.04, 0.45), (0.3, -0.1, 0.04, 0.45)):
        box(f"hoops{dx}{dz}", (a, 0.01, b), (dx, yb - 0.93, 3.5 + dz), "#1B1B1B", bevel=0, outline=0, coll=coll)
    torus("hoop", 0.225, 0.014, (0, yb - 1.17, 3.05), "#D2571E", outline=0.001, coll=coll)
    for k in range(12):
        a = k * math.pi / 6
        _seg(coll, f"hn{k}", (0.22 * math.cos(a), yb - 1.17 + 0.22 * math.sin(a), 3.04), (0.13 * math.cos(a + 0.5), yb - 1.17 + 0.13 * math.sin(a + 0.5), 2.62), 0.005, net)
    for sx in (1, -1):
        _seg(coll, f"hoopa{sx}", (sx * 0.5, yb - 0.9, 3.6), (sx * 0.5, yb, 3.9), 0.03, grn)
        box(f"pa{sx}", (0.32, 0.22, 0.5), (sx * 2.4, yb - 0.14, 4.2), "#8A8474", bevel=0.01, outline=0.003, coll=coll)
        plane(f"bwin{sx}", 2.6, 1.3, (sx * 4.3, yb - 0.02, 4.5), (HP, 0, 0), mat=toon("#DCE8F2", emission=1.5, name="gt_sky"), coll=coll)
        for q in range(4):
            box(f"bwv{sx}{q}", (0.05, 0.06, 1.35), (sx * 4.3 - 1.3 + q * 0.867, yb - 0.05, 4.5), None, mat=grn, bevel=0, outline=0, coll=coll)
    cylinder("clock", 0.33, 0.06, (0, yb - 0.05, 4.75), "#F4F2EA", rot=(HP, 0, 0), outline=0.006, coll=coll)
    for k in range(12):
        a = k * math.pi / 6
        box(f"ct{k}", (0.02, 0.01, 0.06), (0.27 * math.sin(a), yb - 0.085, 4.75 + 0.27 * math.cos(a)), "#141414", bevel=0, outline=0, coll=coll, rot=(0, a, 0))
    _seg(coll, "chh", (0, yb - 0.09, 4.75), (0.13, yb - 0.09, 4.83), 0.012, toon("#141414", name="gt_ink"))
    _seg(coll, "chm", (0, yb - 0.09, 4.75), (-0.02, yb - 0.09, 4.99), 0.008, toon("#141414", name="gt_ink"))
    # climbing ropes from a ceiling rail (left), gymnastic rings (right)
    rope = toon("#B79A68", pattern="knit", scale=3.0, rough=1.0, name="gt_rope")
    box("roperail", (0.1, 5.2, 0.1), (-2.9, 4.0, h - 0.95), None, mat=steel, bevel=0, outline=0.002, coll=coll)
    for k in range(5):
        cylinder(f"rope{k}", 0.022, h - 1.35, (-2.9, 1.8 + k * 1.1, (h - 1.0) / 2 + 0.2), None, mat=rope, outline=0.002, coll=coll)
        cylinder(f"ropeend{k}", 0.032, 0.14, (-2.9, 1.8 + k * 1.1, 0.4), None, mat=leather, outline=0.002, coll=coll)
    for sx in (-0.25, 0.25):
        _seg(coll, f"ringl{sx}", (2.6 + sx, 5.2, h - 0.8), (2.6 + sx, 5.2, 2.75), 0.012, rope)
        torus(f"ring{sx}", 0.11, 0.016, (2.6 + sx, 5.2, 2.63), None, mat=wood, rot=(HP, 0, 0), outline=0.002, coll=coll)
    # vaulting box, pommel horse, buck, springboard, parallel bars, mats
    bx, byy = 2.35, 2.5
    for k in range(5):
        s = 1 - 0.05 * k
        box(f"vb{k}", (0.62 * s, 1.35 * s, 0.19), (bx, byy, 0.1 + k * 0.2), None, mat=wood, bevel=0.01, outline=0.004, coll=coll)
        for sy in (-0.32, 0.32):
            box(f"vbh{k}{sy}", (0.64 * s, 0.17, 0.045), (bx, byy + sy, 0.12 + k * 0.2), "#3A2615", bevel=0.01, outline=0, coll=coll)
    box("vbtop", (0.52, 1.12, 0.13), (bx, byy, 1.06), None, mat=leather, bevel=0.05, outline=0.004, coll=coll)
    box("spring", (0.6, 1.1, 0.05), (bx, byy - 1.35, 0.13), None, mat=wood, bevel=0.01, outline=0.003, coll=coll, rot=(0.14, 0, 0))
    hx, hy = -1.75, 4.9
    cz = 1.12
    b_ = capsule("horse", 0.19, 1.2, (hx - 0.6, hy, cz), None, mat=leather, rot=(0, -HP, 0), outline=0.005, coll=coll)
    for sx in (-0.45, 0.45):
        for sy in (-0.22, 0.22):
            _seg(coll, f"hl{sx}{sy}", (hx + sx, hy + sy * 0.4, cz - 0.12), (hx + sx * 1.15, hy + sy * 1.4, 0), 0.028, steel)
    for sx in (-0.2, 0.2):
        torus(f"pom{sx}", 0.1, 0.017, (hx + sx, hy, cz + 0.19), None, mat=wood, rot=(HP, 0, HP), outline=0.002, coll=coll)
    for sx in (-0.24, 0.24):  # parallel bars
        cylinder(f"pb{sx}", 0.022, 2.6, (4.6 + sx, 5.5, 1.65), None, mat=wood, rot=(HP, 0, 0), outline=0.002, coll=coll)
        for sy in (-0.9, 0.9):
            cylinder(f"pbl{sx}{sy}", 0.028, 1.62, (4.6 + sx, 5.5 + sy, 0.82), None, mat=grn, outline=0.002, coll=coll)
    box("pbb", (0.9, 2.2, 0.07), (4.6, 5.5, 0.04), None, mat=grn, bevel=0.01, outline=0.003, coll=coll)
    for k in range(3):
        box(f"mat{k}", (1.2, 2.0, 0.07), (bx + 0.1, 4.6 - 0.06 * k, 0.04 + k * 0.075), None, mat=mat_b, bevel=0.015, outline=0.003, coll=coll)
        for sx in (-0.6, 0.6):
            box(f"matl{k}{sx}", (0.02, 0.25, 0.03), (bx + 0.1 + sx, 4.4, 0.05 + k * 0.075), leather and "#4A2D18", bevel=0, outline=0, coll=coll)
    for k in range(9):  # mat trolley, upright mats
        box(f"tmat{k}", (0.07, 1.9, 1.15), (-5.9 + k * 0.08, 2.6, 0.75), None, mat=mat_b, bevel=0.012, outline=0.003, coll=coll)
    box("trolley", (0.95, 2.0, 0.08), (-5.55, 2.6, 0.13), None, mat=grn, bevel=0.01, outline=0.003, coll=coll)
    # medicine balls on a rack, footballs in a net, handballs
    for z in (0.35, 0.8):
        box(f"mbr{z}", (0.4, 1.9, 0.04), (5.95, 0.4, z), None, mat=grn, bevel=0, outline=0.002, coll=coll)
        for k in range(5):
            sphere(f"mb{z}{k}", 0.165, (5.95, -0.35 + k * 0.38, z + 0.18), (1, 1, 1), None, mat=toon(["#7A4A28", "#8B5A30", "#6A3F22"][k % 3], pattern="leather", rough=0.5, name=f"gt_mb{k % 3}"), outline=0.004, coll=coll)
            torus(f"mbs{z}{k}", 0.166, 0.004, (5.95, -0.35 + k * 0.38, z + 0.18), "#3A2212", rot=(0.4 * k, 0.5, 0), outline=0, coll=coll, major_seg=24, minor_seg=4)
    for k, (x, y) in enumerate(((-0.9, 7.6), (0.35, 6.9), (1.0, 8.0), (-3.7, 0.9))):
        sphere(f"hb{k}", 0.1, (x, y, 0.1), (1, 1, 1), ["#D8CDB0", "#B5542A", "#D8CDB0", "#EDE8DA"][k], outline=0.003, coll=coll)
    # long benches: one near the middle with the shoe line-up, kit bags, towels, whistle, clipboard
    def bench(n, x, y, yaw=0.0, L=3.0):
        r = bpy.data.objects.new(n, None); coll.objects.link(r)
        ps = [box(f"{n}t", (L, 0.26, 0.05), (0, 0, 0.35), None, mat=wood, bevel=0.01, outline=0.003, coll=coll), box(f"{n}b", (L - 0.3, 0.07, 0.06), (0, 0, 0.12), None, mat=wood, bevel=0.005, outline=0.002, coll=coll)]
        for sx in (-L / 2 + 0.3, 0, L / 2 - 0.3):
            ps.append(box(f"{n}l{sx}", (0.06, 0.3, 0.33), (sx, 0, 0.165), None, mat=dwood, bevel=0.01, outline=0.002, coll=coll))
        _kit(coll, r, n, ps); r.location = (x, y, 0); r.rotation_euler = (0, 0, math.radians(yaw))
    bench("bench", 0.35, 1.25, 0, 3.2)
    for k in range(6):
        G.pair(coll, f"line{k}", "white", (-0.95 + k * 0.52, 1.25, 0.376), yaw=-68 if k == 3 else rnd.uniform(-7, 7) - 20, k=1.05 if k == 3 else 0.95)
    for k in range(5):
        G.pair(coll, f"under{k}", ["white", "vintage"][k % 2], (-0.8 + k * 0.6, 0.95, 0.0), yaw=rnd.uniform(-20, 20), k=0.95)
    bench("bench2", -5.4, -1.6, 90, 3.4)
    bench("bench3", 5.5, -2.6, 90, 3.4)
    ol = toon("#5A5F3E", pattern="canvas", rough=0.95, name="gt_olive")
    for k, (x, y) in enumerate(((-5.35, -2.5), (-5.4, -1.0), (5.5, -3.4), (5.5, -1.8))):
        capsule(f"bag{k}", 0.17, 0.5, (x, y - 0.25, 0.54), None, mat=ol, rot=(-HP, 0, 0), outline=0.004, coll=coll)
        box(f"towel{k}", (0.24, 0.34, 0.04), (x, y + 0.65, 0.4), "#E9E5D8", bevel=0.01, outline=0.002, coll=coll)
        G.pair(coll, f"bpair{k}", "white", (x + (0.42 if x < 0 else -0.42), y, 0), yaw=90 if x < 0 else -90, k=0.95)
    # noticeboard, rules, chalk plan, fire extinguisher, first aid, barred doors (right and left walls)
    for sx, y in ((-1, 5.6), (1, 2.6)):
        for q in (-0.5, 0.5):
            box(f"door{sx}{q}", (0.07, 0.97, 2.15), (sx * (w / 2 - 0.09), y + q, 1.08), None, mat=grn, bevel=0.01, outline=0.004, coll=coll)
            plane(f"dgl{sx}{q}", 0.4, 0.55, (sx * (w / 2 - 0.13), y + q, 1.55), (HP, 0, -sx * HP), mat=toon("#C7D8DC", emission=0.5, name="gt_dglass"), coll=coll)
            box(f"dbar{sx}{q}", (0.05, 0.7, 0.05), (sx * (w / 2 - 0.15), y + q, 1.0), None, mat=steel, bevel=0.01, outline=0.001, coll=coll)
        box(f"exit{sx}", (0.05, 0.5, 0.2), (sx * (w / 2 - 0.1), y, 2.42), None, mat=toon("#1F8A4E", emission=1.2, name="gt_exit"), bevel=0, outline=0.002, coll=coll)
    _pic(coll, "rules", "order", 0.75, 1.0, (-2.3, yb - 0.05, 1.75))
    _pic(coll, "plan", "board-plan", 1.05, 0.75, (2.25, yb - 0.05, 1.75))
    box("plan_f", (1.13, 0.03, 0.83), (2.25, yb - 0.03, 1.75), None, mat=dwood, bevel=0.005, outline=0.002, coll=coll)
    for sx in (1, -1):
        cylinder(f"ext{sx}", 0.075, 0.45, (sx * 2.82, yb - 0.16, 0.85), "#B7201C", outline=0.003, coll=coll)
        cylinder(f"extn{sx}", 0.025, 0.1, (sx * 2.82, yb - 0.16, 1.12), "#1A1A1A", outline=0, coll=coll)
    for sx in (-1, 1):  # black red gold flags hung high on the back wall
        for i, c in enumerate(("#161616", "#B3201E", "#E0B12A")):
            box(f"flag{sx}{i}", (0.3, 0.02, 1.5), (sx * 1.65 - 0.3 + i * 0.3, yb - 0.06, 5.35), c, bevel=0, outline=0, coll=coll)
    # soldiers at work
    _soldier(coll, "climber", -2.9, 3.18, 180, 3, arms="up", z=1.35)
    _soldier(coll, "waiting", -3.6, 4.6, 120, 4)
    _soldier(coll, "vault", 2.35, 0.55 + 0.35, 180, 8)
    _soldier(coll, "vault2", 3.3, 0.7, 150, 12)
    _soldier(coll, "keeper", 0.1, yb - 1.7, 5, 14, arms="up")
    _soldier(coll, "ring", 2.6, 5.35, 0, 21, arms="up", z=0.55)
    _soldier(coll, "sit1", -5.35, -0.4, 90, 17, seated=True)
    t = person(coll, "sergeant", -4.3, 1.4, yaw=70, seed=30, top="#5A5F3E", leg_mat=ol)
    _kit(coll, t, "sergeant", _face(coll, "sergeant", 0.84) + [cylinder("beret", 0.135, 0.05, (0.02, 0.0, 1.66), "#7A1E1E", outline=0.003, coll=coll),
         box("clip", (0.2, 0.02, 0.28), (0.1, -0.24, 1.2), "#C9B48A", bevel=0.005, outline=0.002, coll=coll, rot=(0.5, 0, 0)), sphere("whistle", 0.02, (0, -0.16, 1.18), (1, 1, 1), "#D9DCE0", outline=0, coll=coll)])
    lights(sky="#B9C6D2", ambient=0.5, sun_color="#FFF1D8", sun_energy=0.8, sun_angle=(50, 0, -75), fill=False)
    for k, yy in enumerate((-3.5, 1.5, 6.5)):
        area_light(f"hall{k}", (0, yy, h - 0.95), energy=430, size=5.0, color="#FBF6E8", rot=(0, 0, 0))
    area_light("front_soft", (0.4, -5.0, 2.6), energy=240, size=3.5, color="#FFF6E6", rot=(math.radians(72), 0, 0))
    for sx in (1, -1):
        area_light(f"winl{sx}", (sx * (w / 2 - 0.4), 2.0, 4.6), energy=260, size=5.0, color="#E3EEFF", rot=(0, math.radians(sx * 75), 0))
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_low", (0.7, -2.2, 1.1), (0, -0.5, 0.1), energy=120, color=(1, 0.97, 0.9), size_deg=30)
    return {"marks": {"center": (-0.2, -0.6, 0), "bench": (-0.75, 0.3, 6), "goal": (-0.3, 3.0, 0), "far": (-2.35, 2.0, 0), "run_l": (-3.9, 2.3, 90), "run_r": (4.4, 2.0, -90), "jump": (1.45, 1.9, -15), "ropes": (-1.7, 1.6, 14), "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.8, 0), "entrance": (0, -3.4, 0)},
            "surfaces": {"shoes": (0.56, 1.2, 0.41), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "bounds": (-w / 2 + 0.3, w / 2 - 0.3, y0 + 0.3, y1 - 0.5, h - 1.0),
            "camera": {"wide": (0.3, -5.4, 1.9), "target": (0, 2.0, 1.5)}}


# ================================================================ 2. the army surplus shop
def _helmet(coll, n, loc, col="#4A5236", net=False):
    r = [sphere(n, 0.14, loc, (1, 1.15, 0.8), None, mat=toon(col, pattern="canvas" if net else None, rough=0.6, name=f"gt_helm{col}{net}"), outline=0.003, coll=coll, cut_below=-0.15, segs=18),
         torus(n + "r", 0.142, 0.01, (loc[0], loc[1], loc[2] - 0.015), col, outline=0.001, coll=coll, major_seg=22, minor_seg=5)]
    r[1].scale = (1.03, 1.17, 1)
    return r


def _boot(coll, n, loc, yaw=0.0, col="#17150F"):
    r = bpy.data.objects.new(n, None); coll.objects.link(r)
    lm = toon(col, pattern="leather", rough=0.35, name=f"gt_boot{col}")
    ps = [box(f"{n}s", (0.1, 0.28, 0.035), (0, -0.03, 0.018), "#0C0B09", bevel=0.01, outline=0.002, coll=coll), box(f"{n}f", (0.092, 0.26, 0.085), (0, -0.035, 0.075), None, mat=lm, bevel=0.035, outline=0.002, coll=coll),
          cylinder(f"{n}t", 0.05, 0.22, (0, 0.045, 0.2), None, mat=lm, outline=0.002, coll=coll, r2=0.056)]
    for k in range(4):
        ps.append(box(f"{n}l{k}", (0.05, 0.012, 0.007), (0, -0.012 , 0.14 + k * 0.045), "#0A0A09", bevel=0, outline=0, coll=coll))
    _kit(coll, r, n, ps); r.location = loc; r.rotation_euler = (0, 0, math.radians(yaw))


def _parka(coll, n, x, y, ztop, mat, yaw, fur=False):
    """A field parka on a hanger, with a hood, flap pockets, drawstring and the small sleeve flag."""
    r = bpy.data.objects.new(n, None); coll.objects.link(r)
    ps = [box(f"{n}b", (0.46, 0.17, 0.82), (0, 0, -0.5), None, mat=mat, bevel=0.06, outline=0.003, coll=coll), torus(f"{n}hd", 0.1, 0.05, (0, 0.03, -0.09), None, mat=mat, outline=0.002, coll=coll, major_seg=16, minor_seg=8),
          box(f"{n}z", (0.02, 0.012, 0.76), (0, -0.088, -0.52), "#2B2D20", bevel=0, outline=0, coll=coll), torus(f"{n}hk", 0.03, 0.004, (0, 0, 0.0), "#B8BABD", rot=(HP, 0, 0), outline=0, coll=coll, major_seg=12, minor_seg=4)]
    for sx in (1, -1):
        ps.append(capsule(f"{n}a{sx}", 0.065, 0.55, (sx * 0.27, 0, -0.2), None, mat=mat, rot=(0, -sx * 0.1, 0), outline=0.003, coll=coll))
        ps += [box(f"{n}p{sx}{z}", (0.14, 0.02, 0.13), (sx * 0.12, -0.09, z), None, mat=mat, bevel=0.01, outline=0.002, coll=coll) for z in (-0.72, -0.38)]
        for i, c in enumerate(("#151515", "#B3201E", "#E0B12A")):
            ps.append(box(f"{n}f{sx}{i}", (0.006, 0.045, 0.01), (sx * 0.338, -0.0, -0.3 - i * 0.01), c, bevel=0, outline=0, coll=coll))
    _kit(coll, r, n, ps); r.location = (x, y, ztop); r.rotation_euler = (0, 0, math.radians(yaw))


def gt_shop(coll, opts):
    rnd = random.Random(1993)
    w, y0, y1, h = 6.6, -5.5, 3.6, 3.1
    _shell(coll, w, y0, y1, h, toon("#6B5F4C", pattern="planks", scale=1.0, rough=0.6, contrast=0.25, name="gs_floor"), toon("#B7AB8C", pattern="plaster", rough=0.9, contrast=0.2, name="gs_wall"), toon("#8D866F", name="gs_ceil"))
    fl = _img("fleck")
    fleck = toon("#6B6E48", pattern=("img:" + fl) if fl else "canvas", rough=0.9, scale=1.4, name="gs_fleck")
    ol = toon("#5C6140", pattern="canvas", rough=0.95, name="gs_olive")
    grey = toon("#6D7068", pattern="canvas", rough=0.95, name="gs_grey")
    mole = toon("#70704A", pattern="fleece", rough=1.0, name="gs_mole")
    wood = toon("#8A6A45", pattern="wood", scale=1.6, rough=0.7, name="gs_wood")
    steel = toon("#6A6E70", metallic=0.5, rough=0.5, name="gs_steel")
    cl = [fleck, ol, mole, grey, fleck]
    # back wall: floor-to-ceiling shelving packed with folded clothing, blankets, boots, helmets
    yb = y1 - 0.27
    for x in (-3.2, -2.1, -1.0, 0.1, 1.2, 2.3, 3.2):
        box(f"shp{x}", (0.05, 0.5, 2.7), (x, yb, 1.35), None, mat=wood, bevel=0.003, outline=0.002, coll=coll)
    zs = (0.12, 0.62, 1.08, 1.54, 2.0, 2.46)
    for z in zs:
        box(f"shs{z}", (6.4, 0.5, 0.035), (0, yb, z), None, mat=wood, bevel=0.003, outline=0.002, coll=coll)
    for c in range(6):
        cx = -2.65 + c * 1.1 if c < 5 else 2.75
        W_ = 1.0 if c < 5 else 0.8
        for r_, z in enumerate(zs):
            z += 0.02
            kind = [["boots", "crate", "fold", "fold", "helm", "bag"], ["crate", "fold", "fold", "blank", "fold", "cant"], ["boots", "boots", "fold", "fold", "helm", "bag"], ["fold", "gats", "gats", "fold", "mask", "helm"], ["boots", "blank", "fold", "fold", "fold", "bag"], ["crate", "blank", "fold", "cant", "helm", "bag"]][c][r_]
            n = f"i{c}{r_}"
            if kind == "fold":
                for i in range(3):
                    m = rnd.choice(cl)
                    for j in range(rnd.randint(4, 6)):
                        box(f"{n}{i}{j}", (0.28, 0.34, 0.055), (cx - W_ / 3 + i * W_ / 3, yb - 0.04 + rnd.uniform(-0.015, 0.015), z + 0.03 + j * 0.058), None, mat=m, bevel=0.02, outline=0.002, coll=coll)
            elif kind == "blank":
                for i in range(2):
                    for j in range(4):
                        box(f"{n}{i}{j}", (0.42, 0.38, 0.085), (cx - W_ / 4 + i * W_ / 2, yb - 0.03, z + 0.045 + j * 0.088), None, mat=toon(["#7C7868", "#5E6250"][i], pattern="fleece", rough=1.0, name=f"gs_bl{i}"), bevel=0.03, outline=0.002, coll=coll)
                        for q in (-0.12, 0.12):
                            box(f"{n}{i}{j}{q}", (0.03, 0.388, 0.087), (cx - W_ / 4 + i * W_ / 2 + q, yb - 0.032, z + 0.045 + j * 0.088), "#A83228", bevel=0.01, outline=0, coll=coll)
            elif kind == "boots":
                for i in range(6):
                    _boot(coll, f"{n}{i}", (cx - W_ / 2 + 0.1 + i * W_ / 6.4, yb - 0.08, z), col=["#17150F", "#17150F", "#3A2A1A"][i % 3])
            elif kind == "helm":
                for i in range(3):
                    _helmet(coll, f"{n}{i}", (cx - W_ / 3 + i * W_ / 3, yb - 0.05, z + 0.03), ["#4A5236", "#5A5F48", "#3E4530"][i], net=i == 1)
            elif kind == "gats":
                for i in range(3):
                    G.pair(coll, f"{n}{i}", "vintage", (cx - W_ / 3 + i * W_ / 3, yb - 0.1, z), yaw=rnd.uniform(-18, 18), k=0.95)
            elif kind == "cant":
                for i in range(5):
                    capsule(f"{n}{i}", 0.06, 0.12, (cx - W_ / 2 + 0.12 + i * W_ / 5.3, yb - 0.05, z + 0.19), None, mat=[ol, steel][i % 2], outline=0.002, coll=coll)
                    cylinder(f"{n}c{i}", 0.022, 0.03, (cx - W_ / 2 + 0.12 + i * W_ / 5.3, yb - 0.05, z + 0.265), "#1A1A18", outline=0, coll=coll)
            elif kind == "mask":
                for i in range(4):
                    cylinder(f"{n}{i}", 0.09, 0.3, (cx - W_ / 2 + 0.14 + i * W_ / 4.3, yb - 0.05, z + 0.15), None, mat=ol, outline=0.003, coll=coll)
                    cylinder(f"{n}l{i}", 0.094, 0.03, (cx - W_ / 2 + 0.14 + i * W_ / 4.3, yb - 0.05, z + 0.29), "#3E4530", outline=0.001, coll=coll)
            elif kind == "bag":
                for i in range(2):
                    capsule(f"{n}{i}", 0.17, 0.34, (cx - 0.12 - W_ / 4 + i * W_ / 2 + 0.3 - 0.17, yb, z + 0.18), None, mat=[ol, fleck][i], rot=(0, HP, 0), outline=0.004, coll=coll)
            else:
                box(n, (W_ * 0.9, 0.42, 0.36), (cx, yb, z + 0.19), None, mat=toon("#5B6040", pattern="wood", rough=0.7, name="gs_crate"), bevel=0.008, outline=0.004, coll=coll)
                _pic(coll, n + "p", "crate", 0.5, 0.2, (cx, yb - 0.215, z + 0.2))
    for k in range(4):
        _pic(coll, f"tag{k}", f"tag{k}", 0.4, 0.12, (-2.65 + k * 1.1 + (1.1 if k == 3 else 0), y1 - 0.53, 1.555))
    # camouflage net slung under the ceiling with leaf scraps, lamps poking through, hanging kit
    ngr = [toon(c, pattern="canvas", rough=1.0, name=f"gs_net{c}") for c in ("#4B5533", "#6B6A3C", "#39402A", "#5E4A30")]
    for k in range(12):
        xx = -3.2 + k * 0.58
        _seg(coll, f"nla{k}", (xx, y0 + 2, 2.8 + 0.08 * math.sin(k)), (xx + 0.3, y1 - 0.6, 2.75 + 0.08 * math.cos(k)), 0.006, ngr[2])
        yy = -3.2 + k * 0.55
        _seg(coll, f"nlb{k}", (-3.3, yy, 2.85), (3.3, yy + 0.2, 2.78), 0.006, ngr[2])
    for k in range(330):
        x, y = rnd.uniform(-3.2, 3.2), rnd.uniform(-3.2, 3.0)
        box(f"nl{k}", (rnd.uniform(0.09, 0.2), rnd.uniform(0.05, 0.1), 0.004), (x, y, 2.79 + 0.06 * math.sin(x * 2 + y) + rnd.uniform(-0.05, 0.05)), None, mat=rnd.choice(ngr), bevel=0, outline=0, coll=coll, rot=(rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), rnd.uniform(0, 3)))
    for k, (x, y) in enumerate(((-1.9, 1.6), (0.4, 2.1), (2.2, 1.4), (-2.4, 0.2))):
        _seg(coll, f"hk{k}", (x, y, 2.78), (x, y, 2.45), 0.005, steel)
        [_helmet(coll, f"hh{k}", (x, y, 2.35), "#4A5236", True), capsule(f"hh{k}", 0.13, 0.3, (x, y, 2.4), None, mat=ol, outline=0.003, coll=coll)][k % 2]
    # left: a double rail of parkas and field jackets; hats above
    lx = -w / 2 + 0.38
    for z in (1.02, 2.15):
        cylinder(f"lr{z}", 0.018, 4.2, (lx, 0.2, z), None, mat=steel, rot=(HP, 0, 0), outline=0.001, coll=coll)
        for k in range(17):
            _parka(coll, f"pk{z}{k}", lx, -1.75 + k * 0.245, z, [fleck, ol, grey, fleck, mole][(k * 3 + int(z)) % 5], 90 + rnd.uniform(-9, 9)) if z > 2 else box(f"tr{k}", (0.42, 0.07, 0.8), (lx, -1.75 + k * 0.245, 0.58), None, mat=[ol, fleck, grey, mole][k % 4], bevel=0.025, outline=0.003, coll=coll, rot=(0, 0, rnd.uniform(-0.1, 0.1)))
    for sy in (-1.95, 2.3):
        cylinder(f"lrp{sy}", 0.022, 2.2, (lx, sy, 1.1), None, mat=steel, outline=0.001, coll=coll)
    # right: counter with till, medal case, patches, flags; mannequin in full field kit
    cx, cy = 2.35, -0.1
    box("cnt", (0.75, 2.4, 0.95), (cx, cy, 0.475), None, mat=wood, bevel=0.008, outline=0.004, coll=coll)
    for k in range(7):
        box(f"cntj{k}", (0.01, 0.012, 0.9), (cx - 0.378, cy - 1.05 + k * 0.35, 0.47), "#4C3822", bevel=0, outline=0, coll=coll)
    box("case", (0.6, 1.2, 0.2), (cx, cy - 0.5, 1.06), None, mat=_glass_mat(), bevel=0, outline=0.002, coll=coll)
    box("casefelt", (0.56, 1.16, 0.02), (cx, cy - 0.5, 0.965), "#5A1C1C", bevel=0, outline=0, coll=coll)
    for k in range(24):
        a, b = k % 4, k // 4
        q = (cx - 0.2 + a * 0.13, cy - 0.98 + b * 0.19)
        box(f"rib{k}", (0.05, 0.03, 0.008), (q[0] + 0.04, q[1], 0.982), ["#B3201E", "#E0B12A", "#2B4A7A", "#E9E5D8"][(a + b) % 4], bevel=0, outline=0, coll=coll)
        cylinder(f"med{k}", 0.022, 0.008, (q[0], q[1], 0.982), None, mat=toon(["#C7A44A", "#B9BEC4", "#8A5A34"][k % 3], metallic=0.9, rough=0.3, name=f"gs_med{k % 3}"), outline=0.001, coll=coll)
    box("till", (0.4, 0.42, 0.18), (cx, cy + 0.75, 1.04), "#3A3C3A", bevel=0.02, outline=0.004, coll=coll)
    box("till2", (0.2, 0.4, 0.2), (cx + 0.12, cy + 0.75, 1.2), "#4A4C48", bevel=0.02, outline=0.004, coll=coll)
    for k in range(12):
        box(f"tk{k}", (0.03, 0.05, 0.02), (cx - 0.13 + (k // 4) * 0.05, cy + 0.63 + (k % 4) * 0.075, 1.14), "#E2DCC6", bevel=0.005, outline=0, coll=coll)
    for k in range(4):  # tins, a thermos, rope coils and mess kits on the counter end
        cylinder(f"tin{k}", 0.055, 0.12, (cx - 0.2 + 0.13 * (k % 2), cy + 0.22 + 0.13 * (k // 2), 1.01), ["#6B7040", "#A6A08A", "#4E5236", "#8A3A26"][k], outline=0.002, coll=coll)
    ow = person(coll, "owner", w / 2 - 0.42, cy + 0.35, yaw=-90, seed=41, top="#4F5538", leg_mat=ol)
    _kit(coll, ow, "owner", _face(coll, "owner", 0.84, brow="#6A6660", beard=True) + [cylinder("ocap", 0.13, 0.07, (0, 0, 1.68), None, mat=fleck, outline=0.003, coll=coll), box("opeak", (0.16, 0.1, 0.012), (0, -0.15, 1.65), None, mat=fleck, bevel=0.004, outline=0.002, coll=coll)])
    rx = w / 2 - 0.02
    for k in range(40):  # wall of patches and insignia
        yy, zz = -1.35 + (k % 8) * 0.21, 1.5 + (k // 8) * 0.19
        c = rnd.choice(["#6B7040", "#B3201E", "#E0B12A", "#2B4A7A", "#1C1C1A", "#C9C2A6"])
        (box if k % 3 else cylinder)(*((f"pt{k}", (0.01, 0.13, 0.11), (rx - 0.01, yy, zz), c) if k % 3 else (f"pt{k}", 0.065, 0.01, (rx - 0.01, yy, zz), c)), **({"bevel": 0.004} if k % 3 else {"rot": (0, HP, 0)}), outline=0.001, coll=coll)
        box(f"ptc{k}", (0.012, 0.05, 0.035), (rx - 0.014, yy, zz), rnd.choice(["#E9E5D8", "#C7A44A", "#1C1C1A"]), bevel=0.003, outline=0, coll=coll)
    mx, my = 2.55, 2.35
    mq = person(coll, "mann", mx, my, yaw=-25, seed=3, top="#6B6E48", leg_mat=fleck)
    _kit(coll, mq, "mann", [box("mj", (0.4, 0.28, 0.72), (0, 0, 1.12), None, mat=fleck, bevel=0.1, outline=0.004, coll=coll), box("mw", (0.42, 0.3, 0.05), (0, 0, 0.98), "#4A4F34", bevel=0.01, outline=0.002, coll=coll),
         *[box(f"mp{s}", (0.1, 0.08, 0.13), (s * 0.13, -0.17, 0.96), None, mat=ol, bevel=0.02, outline=0.002, coll=coll) for s in (1, -1)], *[box(f"ms{s}", (0.04, 0.3, 0.5), (s * 0.11, 0, 1.26), "#4A4F34", bevel=0.005, outline=0.001, coll=coll) for s in (1, -1)],
         *_helmet(coll, "mh", (0, 0, 1.63), "#4A5236", True)])
    # the wooden bin heaped with used GATs, front and centre-left, with its hand-lettered sign
    bx, by = -1.15, 0.95
    for (dx, dy, sx, sy) in ((0, -0.42, 1.5, 0.04), (0, 0.42, 1.5, 0.04), (-0.73, 0, 0.04, 0.84), (0.73, 0, 0.04, 0.84)):
        for q in range(3):
            box(f"bin{dx}{dy}{q}", (sx, sy, 0.17), (bx + dx, by + dy, 0.12 + q * 0.19), None, mat=wood, bevel=0.006, outline=0.004, coll=coll)
    box("binf", (1.44, 0.82, 0.45), (bx, by, 0.24), "#2A2419", bevel=0, outline=0, coll=coll)
    for k in range(44):
        a, q = rnd.uniform(0, 6.28), rnd.random() ** 0.6
        px, py = 0.6 * q * math.cos(a), 0.3 * q * math.sin(a)
        G.single(coll, f"heap{k}", "vintage" if k % 5 else "white", (bx + px, by + py, 0.5 + 0.24 * (1 - q) + rnd.uniform(0, 0.06)), (rnd.uniform(-35, 35), rnd.choice([0, 0, 85, -85, 30]), rnd.uniform(0, 360)), k=0.98)
    _pic(coll, "binsign", "bin", 0.95, 0.41, (bx, by - 0.45, 0.33))
    for k in range(3):
        _seg(coll, f"tl{k}", (bx + 0.9, by - 0.3 + k * 0.02, 0.0), (bx + 0.9, by - 0.3, 0.001), 0.001, wood)
    # floor stock: ammo crates with pairs on top, jerrycans, sandbags, duffels, ladder, sign
    for k, (x, y, z) in enumerate(((0.55, 2.35, 0), (0.55, 2.35, 0.32), (1.15, 2.5, 0), (-2.35, -1.95 + 0.4, 0))):
        box(f"cr{k}", (0.62, 0.42, 0.3), (x, y, z + 0.155), None, mat=toon("#5B6040", pattern="wood", rough=0.7, name="gs_crate"), bevel=0.008, outline=0.004, coll=coll)
        _pic(coll, f"crp{k}", "crate", 0.5, 0.2, (x, y - 0.215, z + 0.16))
        for sx in (1, -1):
            torus(f"crh{k}{sx}", 0.05, 0.01, (x + sx * 0.32, y, z + 0.18), "#B79A68", rot=(0, HP, 0), outline=0, coll=coll, major_seg=12, minor_seg=5)
    G.pair(coll, "crpair", "vintage", (0.5, 2.3, 0.635), yaw=-25)
    G.pair(coll, "crpair2", "white", (1.15, 2.45, 0.315), yaw=20)
    for k in range(4):
        x, y = 1.35 + k * 0.17, 1.55
        box(f"jc{k}", (0.14, 0.33, 0.42), (x, y, 0.22), None, mat=toon("#4A5236", rough=0.5, name="gs_jerry"), bevel=0.03, outline=0.004, coll=coll)
        for q in (-0.05, 0.0, 0.05):
            _seg(coll, f"jch{k}{q}", (x + q, y - 0.1, 0.46), (x + q, y + 0.08, 0.46), 0.009, toon("#3E4530", name="gs_jh"))
    for k in range(5):
        capsule(f"duf{k}", 0.18, 0.45, (-2.75 + (k % 3) * 0.42, 2.55 - (k // 3) * 0.1, 0.42 + 0.36 * (k // 3)), None, mat=[ol, fleck, grey][k % 3], outline=0.004, coll=coll)
    for k in range(9):
        sphere(f"sb{k}", 0.2, (1.55 + (k % 3) * 0.3 + 0.12 * (k // 3 % 2), -1.95, 0.09 + (k // 3) * 0.14), (1, 0.65, 0.45), None, mat=toon("#A39466", pattern="canvas", name="gs_sand"), outline=0.003, coll=coll, segs=14)
    _pic(coll, "shopsign", "shopsign", 2.0, 0.4, (0.0, y1 - 0.56, 2.62), emission=0.25)
    # strip lights and a warm bulb over the bin
    for k, (x, y) in enumerate(((-1.3, 0.9), (1.2, 0.9), (0, -1.6))):
        box(f"st{k}", (1.3, 0.09, 0.05), (x, y, 2.7), None, mat=toon("#FFF6DC", emission=4.0, name="gs_tube"), bevel=0, outline=0, coll=coll)
        area_light(f"stl{k}", (x, y, 2.66), energy=75, size=1.4, color="#FFF0D0", rot=(0, 0, 0))
    lights(sky="#8E8A74", ambient=0.35, sun_color="#FFE9C6", sun_energy=0.2, sun_angle=(55, 0, 20), fill=False)
    area_light("front_soft", (0.3, -4.2, 2.1), energy=210, size=3.2, color="#FFF0D8", rot=(math.radians(72), 0, 0))
    _spot(coll, "binspot", (-0.6, -1.2, 2.6), (bx, by, 0.5), energy=170, color=(1, 0.93, 0.8), size_deg=42, blend=0.6)
    return {"marks": {"center": (0.15, -0.5, 0), "bin": (-1.1, 1.62, 0), "back": (0.1, 1.75, 0), "browse": (1.35, 1.1, -20), "counter": (1.35, -0.2, -14), "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.8, 0), "entrance": (0, -3.4, 0)},
            "surfaces": {"bin": (bx, by, 0.6), "counter": (cx, cy, 1.0), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.2, -4.4, 1.7), "target": (0, 1.2, 1.2)}}


# ================================================================ 3. Margiela's studio
def _slip_chair(coll, n, x, y, yaw, seed):
    """A chair under a loose white cotton slipcover: high back, soft seat, skirt to the floor."""
    rnd = random.Random(seed)
    m = toon("#F3F1EB", pattern="canvas", rough=0.98, contrast=0.14, name="gt_slip")
    bh = rnd.uniform(0.5, 0.62)
    ps = [box(f"{n}s", (0.46, 0.46, 0.46), (0, 0, 0.24), None, mat=m, bevel=0.035, outline=0.003, coll=coll), box(f"{n}b", (0.45, 0.11, bh), (0, 0.2, 0.45 + bh / 2), None, mat=m, bevel=0.045, outline=0.003, coll=coll, rot=(-0.07, 0, 0)),
          box(f"{n}c", (0.43, 0.42, 0.05), (0, -0.02, 0.48), None, mat=m, bevel=0.025, outline=0.001, coll=coll)]
    for k in range(7):  # gathers in the skirt
        ps.append(cylinder(f"{n}g{k}", 0.014, 0.42, (-0.2 + k * 0.066, -0.232, 0.22), None, mat=m, outline=0, coll=coll, verts=8, r2=0.006))
    r = bpy.data.objects.new(n, None); coll.objects.link(r)
    _kit(coll, r, n, ps); r.location = (x, y, 0); r.rotation_euler = (0, 0, math.radians(yaw))


def gt_studio(coll, opts):
    rnd = random.Random(1998)
    w, y0, y1, h = 8.0, -5.5, 4.4, 3.9
    wh = toon("#EFEDE5", pattern="plaster", rough=0.95, contrast=0.12, name="gt_emulsion")
    old = toon("#EAE2C8", pattern="plaster", rough=0.95, contrast=0.14, name="gt_oldwhite")  # the paint that has yellowed
    trim = toon("#F4F2EC", rough=0.8, name="gt_trim")
    cloth = toon("#F5F3EE", pattern="canvas", rough=0.98, contrast=0.12, name="gt_slip")
    gal = toon("#C9CCCB", metallic=0.5, rough=0.5, name="gt_galv")
    _shell(coll, w, y0, y1, h, toon("#3A3430", pattern="planks", scale=1.2, rough=0.38, contrast=0.3, name="gt_darkfloor"), wh, toon("#EFECE3", pattern="plaster", rough=0.95, contrast=0.12, name="gt_sceil"))
    # sunlight through the panes lying on the dark boards
    sunp = toon("#FFF6DF", emission=0.75, name="gt_sunpatch")
    for k in range(4):
        for i in range(2):
            for j in range(2):
                o = plane(f"sun{k}{i}{j}", 0.3, 0.36, (0.55 + k * 0.3 + i * 0.36 - j * 0.1, -2.5 + k * 1.05 + j * 0.42, 0.004), mat=sunp, coll=coll)
    # back wall: rows of white coat pegs, floor to ceiling, between scuffed columns
    for z in (1.15, 1.75, 2.35, 2.95):
        for c, x in enumerate((-0.75, 1.0)):
            box(f"pr{z}{c}", (1.55, 0.03, 0.07), (x, y1 - 0.02, z), None, mat=trim, bevel=0.004, outline=0.002, coll=coll)
            for k in range(9):
                cylinder(f"pg{z}{c}{k}", 0.011, 0.09, (x - 0.68 + k * 0.17, y1 - 0.075, z + 0.01), None, mat=trim, rot=(HP - 0.25, 0, 0), outline=0.001, coll=coll, verts=8)
    for k, (c, i, z) in enumerate(((0, 1, 1.75), (0, 5, 1.75), (1, 2, 2.35), (1, 6, 1.75), (1, 4, 1.75))):  # lab coats on the pegs
        x = (-0.75, 1.0)[c] - 0.68 + i * 0.17
        box(f"pc{k}", (0.42, 0.11, 0.95), (x, y1 - 0.13, z - 0.5), None, mat=cloth, bevel=0.045, outline=0.003, coll=coll)
        for sx in (1, -1):
            capsule(f"pca{k}{sx}", 0.05, 0.6, (x + sx * 0.23, y1 - 0.13, z - 0.12), None, mat=cloth, rot=(0, -sx * 0.06, 0), outline=0.002, coll=coll)
        box(f"pcl{k}", (0.008, 0.01, 0.85), (x, y1 - 0.187, z - 0.52), "#D8D5CB", bevel=0, outline=0, coll=coll)
        for sx, sz in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
            pass
    for x in (-1.7, 0.12, 2.0):
        box(f"col{x}", (0.14, 0.14, h), (x, y1 - 0.1, h / 2), None, mat=trim, bevel=0.01, outline=0.003, coll=coll)
        for k in range(8):
            box(f"scuff{x}{k}", (0.142, 0.004, rnd.uniform(0.03, 0.14)), (x + rnd.uniform(-0.02, 0.02), y1 - 0.172, rnd.uniform(0.2, 3.0)), "#DAD6CA", bevel=0, outline=0, coll=coll)
    # painted cupboards and mismatched filing cabinets right of the pegs; binders with hand-written spines
    box("cup", (1.7, 0.45, 2.15), (3.05, y1 - 0.25, 1.08), None, mat=old, bevel=0.01, outline=0.004, coll=coll)
    box("cup_in", (0.7, 0.03, 1.8), (2.68, y1 - 0.49, 1.12), "#D8D3C2", bevel=0, outline=0.002, coll=coll)
    box("cup_door", (0.75, 0.04, 1.9), (3.45, y1 - 0.5, 1.12), None, mat=trim, bevel=0.01, outline=0.003, coll=coll)
    for k in range(13):
        ww = rnd.choice([0.08, 0.1, 0.13])
        x = 2.25 + k * 0.125
        box(f"bi{k}", (0.115, 0.3, 0.4 + rnd.uniform(-0.04, 0.03)), (x, y1 - 0.3, 2.36), "#F1EFE8", bevel=0.004, outline=0.003, coll=coll)
        _pic(coll, f"bil{k}", f"lab{k % 8}", 0.085, 0.3, (x, y1 - 0.453, 2.36))
    for r_ in range(3):
        for k in range(5):
            x = 2.42 + k * 0.125
            box(f"bj{r_}{k}", (0.11, 0.1, 0.38), (x, y1 - 0.53, 0.5 + r_ * 0.48), "#F1EFE8", bevel=0.004, outline=0.003, coll=coll)
            _pic(coll, f"bjl{r_}{k}", f"lab{(k * 3 + r_) % 8}", 0.085, 0.3, (x, y1 - 0.583, 0.5 + r_ * 0.48))
    for k, (x, hh) in enumerate(((-3.55, 1.35), (-3.05, 1.6), (-2.55, 1.1))):
        box(f"fc{k}", (0.46, 0.55, hh), (x, y1 - 0.33, hh / 2), None, mat=[trim, old, trim][k], bevel=0.01, outline=0.004, coll=coll)
        n = int(hh / 0.27)
        for j in range(n):
            box(f"fcd{k}{j}", (0.42, 0.012, hh / n - 0.03), (x, y1 - 0.61, (j + 0.5) * hh / n), None, mat=trim, bevel=0.004, outline=0.002, coll=coll)
            box(f"fch{k}{j}", (0.12, 0.025, 0.02), (x, y1 - 0.625, (j + 0.6) * hh / n), "#CFCBBF", bevel=0.004, outline=0.001, coll=coll)
        for j in range(3 - k % 2):
            box(f"fcb{k}{j}", (0.36, 0.26, 0.13), (x, y1 - 0.33, hh + 0.07 + j * 0.135), "#F7F5F0", bevel=0.006, outline=0.003, coll=coll, rot=(0, 0, rnd.uniform(-0.12, 0.12)))
    # chandelier bagged in white muslin
    cx, cy = -0.55, 2.3
    mus = bpy.data.materials.get("gt_muslin")
    if mus is None:
        mus = bpy.data.materials.new("gt_muslin"); mus.use_nodes = True
        b = mus.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (0.93, 0.91, 0.86, 1); b.inputs["Roughness"].default_value = 1.0; b.inputs["Alpha"].default_value = 0.62
        try:
            mus.surface_render_method = "BLENDED"
        except Exception:
            pass
        mus.diffuse_color = (0.93, 0.91, 0.86, 0.6)
    cylinder("ch_top", 0.06, 0.75, (cx, cy, h - 0.35), None, mat=mus, outline=0, coll=coll, r2=0.05)
    cylinder("ch_cone", 0.5, 0.62, (cx, cy, h - 0.76), None, mat=mus, outline=0, coll=coll, r2=0.07, verts=28)
    sphere("ch_bag", 0.52, (cx, cy, h - 1.07), (0.97, 0.97, 0.8), None, mat=mus, outline=0, coll=coll, segs=28)
    cylinder("ch_stem", 0.02, 1.2, (cx, cy, h - 0.6), None, mat=gal, outline=0, coll=coll)
    for t, (R, z, n) in enumerate(((0.36, h - 1.12, 8), (0.2, h - 0.85, 6))):
        for k in range(n):
            a = k * 2 * math.pi / n
            p = (cx + R * math.cos(a), cy + R * math.sin(a), z)
            _seg(coll, f"cha{t}{k}", (cx, cy, z - 0.08), p, 0.01, gal)
            cylinder(f"chc{t}{k}", 0.013, 0.1, (p[0], p[1], p[2] + 0.06), "#F6F3EA", outline=0, coll=coll)
            sphere(f"chd{t}{k}", 0.018, (p[0], p[1], p[2] - 0.05), (1, 1, 1.6), None, mat=_glass_mat(), outline=0, coll=coll, segs=8)
    for k in range(12):  # folds of the cloth
        a = k * math.pi / 6
        _seg(coll, f"chf{k}", (cx + 0.06 * math.cos(a), cy + 0.06 * math.sin(a), h - 0.5), (cx + 0.48 * math.cos(a), cy + 0.48 * math.sin(a), h - 1.1), 0.007, cloth)
    # tables pushed together under white cotton, slip-covered chairs all round
    def table(n, x, y, sx, sy, hh=0.76):
        box(n, (sx, sy, 0.04), (x, y, hh), None, mat=cloth, bevel=0.008, outline=0.003, coll=coll)
        for qx in (1, -1):
            for qy in (1, -1):
                box(f"{n}l{qx}{qy}", (0.07, 0.07, hh), (x + qx * (sx / 2 - 0.06), y + qy * (sy / 2 - 0.06), hh / 2), None, mat=trim, bevel=0.006, outline=0.002, coll=coll)
        box(f"{n}ap", (sx - 0.06, sy - 0.06, 0.09), (x, y, hh - 0.06), None, mat=trim, bevel=0.004, outline=0.001, coll=coll)
        for k in range(int(sx / 0.16)):  # the cloth hanging over the front edge
            cylinder(f"{n}f{k}", 0.02, 0.2 + 0.03 * math.sin(k * 2), (x - sx / 2 + 0.08 + k * 0.16, y - sy / 2 - 0.004, hh - 0.09), None, mat=cloth, outline=0, coll=coll, verts=8, r2=0.012)
        box(f"{n}fs", (sx, 0.012, 0.19), (x, y - sy / 2 - 0.002, hh - 0.08), None, mat=cloth, bevel=0.004, outline=0.002, coll=coll)
    table("t1", -0.5, 2.3, 1.7, 0.95); table("t2", 1.05, 2.2, 1.35, 0.85, 0.72)
    for k, (x, y, a) in enumerate(((-1.1, 3.05, 180), (-0.4, 3.1, 172), (0.7, 2.95, 185), (1.4, 2.95, 176), (-1.75, 2.3, 95), (2.05, 2.15, -92))):
        _slip_chair(coll, f"ch{k}", x, y, a + 180 - 180, k)
    TX, TY = -2.2, 0.55  # the cleaning bench (left) ------------------------------------------------
    ex_ = TX + 0.28
    table("tc", TX, TY, 1.9, 0.9, 0.86)
    for k in range(5):
        G.pair(coll, f"dirty{k}", "vintage", (TX - 0.75 + k * 0.33, TY + 0.22, 0.88), yaw=rnd.uniform(-12, 12), k=0.95)
    G.single(coll, "clean0", "white", (ex_ + 0.3, TY - 0.2, 0.88), (0, 0, -72), k=1.0)
    G.single(coll, "clean1", "white", (ex_ - 0.3, TY - 0.12, 0.88), (0, 0, 62), k=1.0)
    cylinder("bowl", 0.14, 0.09, (TX - 0.62, TY - 0.2, 0.925), "#EDEBE4", outline=0.003, coll=coll, r2=0.17)
    cylinder("bowlw", 0.14, 0.01, (TX - 0.62, TY - 0.2, 0.955), None, mat=toon("#B9C4C2", rough=0.05, name="gt_water"), outline=0, coll=coll)
    for k in range(9):
        sphere(f"suds{k}", 0.03, (TX - 0.62 + rnd.uniform(-0.1, 0.1), TY - 0.2 + rnd.uniform(-0.09, 0.09), 0.965), (1, 1, 0.6), "#FBFBF8", outline=0, coll=coll, segs=8)
    for k in range(2):
        box(f"brush{k}", (0.15, 0.045, 0.025), (TX - 0.32 + k * 0.1, TY - 0.3, 0.905), "#B08A58", bevel=0.01, outline=0.002, coll=coll, rot=(0, 0, 0.5 + k * 0.3))
        box(f"brushb{k}", (0.13, 0.035, 0.02), (TX - 0.32 + k * 0.1, TY - 0.3, 0.887), "#EDE8DA", bevel=0, outline=0, coll=coll, rot=(0, 0, 0.5 + k * 0.3))
    for k in range(6):  # new laces wound on cards
        box(f"lace{k}", (0.09, 0.05, 0.02), (TX + 0.12 + (k % 3) * 0.11, TY - 0.33 + (k // 3) * 0.07, 0.89), "#F2EFE6", bevel=0.006, outline=0.002, coll=coll, rot=(0, 0, rnd.uniform(-0.2, 0.2)))
        for q in (-0.02, 0.0, 0.02):
            box(f"laceq{k}{q}", (0.012, 0.054, 0.024), (TX + 0.12 + (k % 3) * 0.11 + q, TY - 0.33 + (k // 3) * 0.07, 0.891), "#D9D2BC", bevel=0, outline=0, coll=coll)
    # the embossing press with a tongue on its bed, stamped 22
    ex, ey = TX + 0.28, TY + 0.02
    box("em_b", (0.26, 0.3, 0.04), (ex, ey + 0.1, 0.9), "#3C3E40", bevel=0.01, outline=0.003, coll=coll)
    box("em_c", (0.09, 0.09, 0.42), (ex, ey + 0.2, 1.1), "#3C3E40", bevel=0.015, outline=0.003, coll=coll)
    box("em_h", (0.1, 0.26, 0.09), (ex, ey + 0.1, 1.27), "#3C3E40", bevel=0.02, outline=0.003, coll=coll)
    cylinder("em_r", 0.028, 0.16, (ex, ey, 1.16), None, mat=gal, outline=0.002, coll=coll)
    box("em_d", (0.07, 0.07, 0.03), (ex, ey, 1.07), None, mat=toon("#C7A44A", metallic=0.9, rough=0.3, name="gt_brass"), bevel=0.003, outline=0.002, coll=coll)
    _seg(coll, "em_l", (ex, ey + 0.05, 1.32), (ex + 0.26, ey - 0.12, 1.5), 0.012, gal)
    sphere("em_k", 0.028, (ex + 0.26, ey - 0.12, 1.5), (1, 1, 1), "#8E1E1A", outline=0.002, coll=coll)
    for k in range(4):  # tongues waiting, each stamped
        x, y = (ex, ey - 0.02) if k == 0 else (TX - 0.05 + 0.0 * k + 0.09 * k - 0.1, TY - 0.13)
        box(f"tng{k}", (0.085, 0.13, 0.008), (x, y, 0.925 if k == 0 else 0.888 + 0.003 * k), "#ECEAE2", bevel=0.02, outline=0.002, coll=coll, rot=(0, 0, 0.0 if k == 0 else 0.3 - k * 0.2))
        _pic(coll, f"tngp{k}", "22", 0.06, 0.06, (x, y, 0.9305 if k == 0 else 0.8935 + 0.003 * k), rot=(0, 0, 0.0 if k == 0 else 0.3 - k * 0.2))
    for k in range(3):  # surplus crates of unwashed pairs under and beside the bench
        x, y = (TX - 0.55 + k * 0.62, TY - 0.05) if k < 2 else (-3.3, -0.75)
        box(f"sc{k}", (0.58, 0.5, 0.34), (x, y, 0.18), None, mat=toon("#5B6040", pattern="wood", rough=0.75, name="gs_crate"), bevel=0.008, outline=0.004, coll=coll)
        _pic(coll, f"scp{k}", "crate", 0.46, 0.18, (x, y - 0.256, 0.18))
        for j in range(7):
            G.single(coll, f"scs{k}{j}", "vintage", (x + rnd.uniform(-0.17, 0.17), y + rnd.uniform(-0.12, 0.12), 0.34 + rnd.uniform(0, 0.05)), (rnd.uniform(-20, 20), rnd.choice([0, 80, -80]), rnd.uniform(0, 360)), k=0.9)
    _lab_coat(coll, "washer", TX - 0.35, TY + 0.85, 0, 51)
    GX, GY = 2.25, 0.6  # the graffiti table (right) ----------------------------------------------
    table("tg", GX, GY, 1.9, 0.95, 0.86)
    box("paperg", (1.75, 0.82, 0.004), (GX, GY, 0.884), "#E9E4D4", bevel=0, outline=0.001, coll=coll)
    for k in range(5):
        G.pair(coll, f"gf{k}", ["graffiti", "graffiti2"][k % 2], (GX - 0.72 + k * 0.36, GY + 0.27, 0.888), yaw=-48 + rnd.uniform(-8, 8), k=0.95)
    G.single(coll, "gfh1", "graffiti", (GX - 0.42, GY - 0.02, 0.888), (0, 0, -80), k=1.1)
    G.single(coll, "gfh2", "graffiti2", (GX - 0.1, GY - 0.29, 0.888), (0, 0, -84), k=1.15)
    _pic(coll, "card", "card", 0.23, 0.15, (GX + 0.2, GY - 0.06, 0.965), rot=(HP - 0.28, 0, 0.05))
    _pic(coll, "card2", "card", 0.2, 0.13, (GX + 0.5, GY - 0.2, 0.8935), rot=(0, 0, -0.25))
    inks = ["#16161A", "#1C3A8C", "#A81E22", "#16703E", "#16161A", "#D9A21E"]
    for k in range(9):
        x, y, a = GX + 0.1 + rnd.uniform(0, 0.7), GY - 0.06 + rnd.uniform(-0.05, 0.08), rnd.uniform(0, 3)
        cylinder(f"mk{k}", 0.009, 0.13, (x, y, 0.897), inks[k % 6], rot=(HP, 0, a), outline=0.001, coll=coll, verts=10)
        cylinder(f"mkc{k}", 0.0095, 0.045, (x + 0.06 * math.sin(a), y - 0.06 * math.cos(a), 0.897), "#EDEBE4", rot=(HP, 0, a), outline=0, coll=coll, verts=10)
    for k in range(4):
        x = GX + 0.55 + 0.11 * (k % 2)
        cylinder(f"pot{k}", 0.042, 0.075, (x + 0.1, GY + 0.12 + 0.11 * (k // 2), 0.925), "#D9DBD8", outline=0.002, coll=coll)
        cylinder(f"potp{k}", 0.036, 0.008, (x + 0.1, GY + 0.12 + 0.11 * (k // 2), 0.96), ["#F6F5F0", "#1C3A8C", "#F6F5F0", "#16161A"][k], outline=0, coll=coll)
        _seg(coll, f"potb{k}", (x + 0.1, GY + 0.12 + 0.11 * (k // 2), 0.95), (x + 0.16, GY + 0.16 + 0.11 * (k // 2), 1.09), 0.006, toon("#B08A58", name="gt_hand"))
    for k in range(26):
        q = rnd.uniform(0.006, 0.02)
        cylinder(f"drip{k}", q, 0.002, (GX + rnd.uniform(-0.8, 0.8), GY + rnd.uniform(-0.38, 0.38), 0.8875), rnd.choice(inks + ["#FFFFFF"] * 4), outline=0, coll=coll, verts=12)
        cylinder(f"fdrip{k}", q * 1.5, 0.002, (GX + rnd.uniform(-1.2, 0.9), GY - 0.5 + rnd.uniform(-0.6, 0.3), 0.003), "#EFEDE5", outline=0, coll=coll, verts=12)
    a = _lab_coat(coll, "draw1", GX - 0.82, GY + 0.95, 0, 61); b2 = _lab_coat(coll, "draw2", GX + 0.8, GY + 0.95, 0, 66)
    for r, nm in ((a, "draw1"), (b2, "draw2")):
        _kit(coll, r, nm, _face(coll, nm, 0.84))
    # left wall: tall windows with gauzy curtains; right wall: moulded double doors, one with handwriting
    for k, yy in enumerate((-2.2, 0.2, 2.6)):
        plane(f"sw{k}", 1.5, 2.6, (-w / 2 + 0.02, yy, 2.05), (HP, 0, HP), mat=toon("#F2F5F6", emission=1.5, name="gt_day"), coll=coll)
        for q in (-0.75, -0.25, 0.25, 0.75):
            box(f"swv{k}{q}", (0.06, 0.04, 2.65), (-w / 2 + 0.05, yy + q, 2.05), None, mat=trim, bevel=0, outline=0.001, coll=coll)
        for q in range(4):
            box(f"swh{k}{q}", (0.06, 1.55, 0.04), (-w / 2 + 0.05, yy, 0.8 + q * 0.83), None, mat=trim, bevel=0, outline=0.001, coll=coll)
        for q in range(15):
            cylinder(f"gz{k}{q}", 0.035, 2.75, (-w / 2 + 0.17, yy - 0.86 + q * 0.123, 2.0), None, mat=mus, outline=0, coll=coll, verts=8)
        box(f"swr{k}", (0.03, 1.9, 0.03), (-w / 2 + 0.17, yy, 3.42), None, mat=trim, bevel=0, outline=0.001, coll=coll)
    _pic(coll, "door_hand", "door", 0.8, 1.95, (w / 2 - 0.045, 2.55, 1.05), rot=(HP, 0, -HP))
    for q, yy in enumerate((-1.9, -1.0)):
        box(f"dd{q}", (0.06, 0.86, 2.6), (w / 2 - 0.05, yy, 1.3), None, mat=trim, bevel=0.01, outline=0.004, coll=coll)
        for zc, hh in ((1.75, 1.35), (0.85, 0.24), (0.38, 0.5)):
            for (dy, dz, sy, sz) in ((0, hh / 2, 0.6, 0.03), (0, -hh / 2, 0.6, 0.03), (0.3, 0, 0.03, hh), (-0.3, 0, 0.03, hh)):
                box(f"dm{q}{zc}{dy}{dz}", (0.03, sy, sz), (w / 2 - 0.085, yy + dy, zc + dz), None, mat=old, bevel=0.008, outline=0.001, coll=coll)
        torus(f"dr{q}", 0.06, 0.012, (w / 2 - 0.09, yy, 0.85), None, mat=old, rot=(0, HP, 0), outline=0, coll=coll, major_seg=14, minor_seg=5)
        box(f"dh{q}", (0.05, 0.12, 0.035), (w / 2 - 0.11, yy + (0.33 if q == 0 else -0.33), 1.08), "#2A2826", bevel=0.01, outline=0.002, coll=coll)
    # galvanised cable trays with tubes and small spots under the ceiling; surface sockets and trailing flex
    for k, (x, ln) in enumerate(((2.4, 8.5), (-2.6, 8.5))):
        box(f"tray{k}", (0.22, ln, 0.05), (x, 0, h - 0.4), None, mat=gal, bevel=0, outline=0.002, coll=coll)
        for q in range(16):
            box(f"trr{k}{q}", (0.26, 0.02, 0.07), (x, -4 + q * 0.53, h - 0.39), None, mat=gal, bevel=0, outline=0, coll=coll)
        for q in range(6):
            _seg(coll, f"trd{k}{q}", (x, -3.6 + q * 1.45, h - 0.38), (x, -3.6 + q * 1.45, h), 0.006, gal)
            box(f"tru{k}{q}", (0.05, 1.1, 0.04), (x + 0.13, -3.4 + q * 1.4, h - 0.44), None, mat=toon("#FAFBF6", emission=2.6, name="gt_ttube"), bevel=0, outline=0, coll=coll)
    box("traymid", (5.0, 0.16, 0.05), (-0.1, 3.4, h - 0.45), None, mat=gal, bevel=0, outline=0.002, coll=coll)
    for k in range(4):
        cylinder(f"sp{k}", 0.05, 0.11, (-1.6 + k * 1.1, 3.35, h - 0.6), "#F1EFE8", rot=(0.7, 0, 0), outline=0.002, coll=coll)
    box("sock", (0.09, 0.03, 0.09), (-1.7, y1 - 0.185, 0.35), "#F6F4EE", bevel=0.01, outline=0.002, coll=coll)
    _seg(coll, "flex", (-1.7, y1 - 0.18, 0.4), (-1.66, y1 - 0.18, h), 0.008, trim)
    # dust-sheeted armchair, dress form in calico with tape, bolts of cloth, white-covered notebooks, telephone in cotton
    _dust_sheet(coll, "arm", (-3.1, -2.2, 0), (0.85, 0.8, 0.45), yaw=40)
    for k, (x, y) in enumerate(((3.2, -2.6), (-1.55, 3.6))):
        sphere(f"df{k}", 0.17, (x, y, 1.2), (1, 0.72, 1.75), None, mat=toon("#D9CFB6", pattern="canvas", rough=0.95, name="gt_calico"), outline=0.004, coll=coll)
        cylinder(f"dfs{k}", 0.018, 0.95, (x, y, 0.5), None, mat=trim, outline=0.001, coll=coll)
        for q in range(3):
            _seg(coll, f"dfb{k}{q}", (x, y, 0.15), (x + 0.24 * math.cos(q * 2.1), y + 0.24 * math.sin(q * 2.1), 0.01), 0.013, trim)
        box(f"dft{k}", (0.006, 0.25, 0.5), (x, y, 1.2), "#1B1B1D", bevel=0, outline=0, coll=coll)
    for k in range(7):
        box(f"nb{k}", (0.2, 0.27, 0.025), (-0.85, 2.2, 0.795 + k * 0.026), "#F3F1EA", bevel=0.004, outline=0.002, coll=coll, rot=(0, 0, rnd.uniform(-0.3, 0.3)))
    box("tel", (0.2, 0.2, 0.09), (-0.1, 2.25, 0.82), None, mat=cloth, bevel=0.03, outline=0.003, coll=coll)
    capsule("telh", 0.028, 0.16, (-0.18, 2.25, 0.89), None, mat=cloth, rot=(0, HP, 0), outline=0.002, coll=coll)
    for k in range(4):
        G.pair(coll, f"tp{k}", ["white", "vintage", "white", "painted"][k], (0.62 + k * 0.28, 2.15, 0.742), yaw=rnd.uniform(-30, 10), k=0.9)
    lights(sky="#DDE2E6", ambient=0.4, sun_color="#FFF3DC", sun_energy=0.45, sun_angle=(52, 0, -65), fill=False)
    area_light("window_light", (-w / 2 + 0.4, 0.4, 2.2), energy=190, size=4.0, color="#FFF9EE", rot=(0, math.radians(-80), 0))
    area_light("front_soft", (0.3, -4.2, 2.3), energy=165, size=3.5, color="#FFFAF2", rot=(math.radians(72), 0, 0))
    area_light("ceil_soft", (0, 1.0, h - 0.6), energy=45, size=5.0, color="#FFFBF3", rot=(0, 0, 0))
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_low", (0.6, -2.2, 1.1), (0, -0.55, 0.1), energy=90, color=(1, 0.98, 0.94), size_deg=30)
    return {"marks": {"center": (0, -0.6, 0), "clean": (-1.0, -0.35, 12), "back": (0.15, 1.45, 0), "graffiti": (2.2, 1.35, 0), "draw_front": (1.75, -0.3, -4), "tables": (-0.3, 1.2, 4), "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.8, 0), "entrance": (0, -3.4, 0)},
            "surfaces": {"press": (ex, ey, 0.96), "graffiti": (GX - 0.08, GY - 0.25, 0.94), "card": (GX + 0.38, GY - 0.25, 0.9), "wash": (TX - 0.3, TY, 0.93), "floor": (0.3, -0.5, 0)},
            "seats": {}, "props": {}, "camera": {"wide": (0.1, -4.6, 1.8), "target": (0, 1.4, 1.3)}}


# ================================================================ 4. spring/summer 1999, rue Ferou
def _look99(coll, name, x, y, yaw, seed, look):
    """One of the cast from the runway photos. The men are in low white-painted sneakers."""
    tees = {"trench": "#8C9095", "navy": "#9A9DA0", "white": "#E9E7E0", "leather": "#ECEAE3", "board": "#ECEAE3", "coat": "#D8B79C", "vest": "#8D8A84", "denim": "#7C7F82"}
    legs = {"trench": "#1D2630", "navy": "#1E2B45", "white": "#E6E2D8", "leather": "#E8E5DC", "board": "#2A2D33", "coat": "#8A7568", "vest": "#14161B", "denim": "#24406A"}
    lm = toon(legs[look], pattern="canvas", rough=0.9, name=f"gt99_leg_{look}")
    r = person(coll, name, x, y, yaw=yaw, seed=seed, top=tees[look], leg_mat=lm)
    ps = _face(coll, name, 0.84, beard=look in ("trench", "white"))
    if look in ("trench", "navy", "white", "leather", "board", "coat"):
        c = {"trench": "#A69A80", "navy": "#10141F", "white": "#ECE9E2", "leather": "#0F1013", "board": "#F0EEE8", "coat": "#EDEBE5"}[look]
        cm = toon(c, pattern="leather" if look == "leather" else "canvas", rough=0.3 if look == "leather" else 0.9, name=f"gt99_{look}")
        ln = {"trench": 0.98, "navy": 0.8, "white": 0.5, "leather": 0.42, "board": 0.95, "coat": 1.0}[look]
        for sx in (1, -1):  # two open fronts and a back, so the tee shows between
            ps.append(box(f"{name}_cf{sx}", (0.13, 0.17, ln), (sx * 0.125, -0.05, 1.41 - ln / 2), None, mat=cm, bevel=0.05, outline=0.003, coll=coll, rot=(0, -sx * 0.05, 0)))
            ps.append(capsule(f"{name}_ca{sx}", 0.058, 0.44, (sx * 0.2, 0, 1.33), None, mat=cm, rot=(0, -sx * 0.13, 0), outline=0.003, coll=coll))
            ps.append(box(f"{name}_cl{sx}", (0.05, 0.02, 0.16), (sx * 0.075, -0.142, 1.3), None, mat=cm, bevel=0.006, outline=0.002, coll=coll, rot=(0, sx * 0.35, 0)))
        ps.append(box(f"{name}_cb", (0.36, 0.13, ln), (0, 0.075, 1.42 - ln / 2), None, mat=cm, bevel=0.05, outline=0.003, coll=coll))
    if look in ("white", "leather"):  # striped jersey
        for k in range(7):
            ps.append(torus(f"{name}_str{k}", 0.149, 0.0035, (0, 0, 1.08 + k * 0.035), "#2A2D3A", outline=0, coll=coll, major_seg=20, minor_seg=4))
    if look in ("trench", "white"):
        for k in range(70):  # big loose curls
            q = random.Random(seed * 31 + k)
            a, b = q.uniform(-0.35, 3.5), q.uniform(-0.6, 0.55)
            if k % 3 == 0:
                a, b = q.uniform(0, 6.28), q.uniform(0.75, 1.15)
            ps.append(sphere(f"{name}_cu{k}", q.uniform(0.028, 0.042), (0.125 * math.cos(a) * (1.0 if b < 0.7 else 0.6), 0.03 + 0.11 * math.sin(a) * (1.0 if b < 0.7 else 0.6), 1.6 + b * 0.12), (1, 1, 1), "#4A3524" if look == "white" else "#1C130E", outline=0, coll=coll, segs=8))
    if look == "vest":
        ps.append(cone(f"{name}_sk", 0.2, 0.78, (0, 0, 0.08), "#14161B", coll=coll))
    if look == "navy":
        ps.append(box(f"{name}_tp", (0.05, 0.01, 0.13), (-0.11, -0.142, 1.22), None, mat=toon("#C9D0D6", metallic=1.0, rough=0.15, name="gt99_tape"), bevel=0, outline=0, coll=coll))
    _kit(coll, r, name, ps)
    if look != "vest":
        _gats_on(coll, r, name, "painted")
    return r


def _board_man(coll, name, x, y, yaw, seed, img):
    r = _look99(coll, name, x, y, yaw, seed, "board")
    ps = [box(f"{name}_bf", (0.72, 0.02, 1.13), (0, -0.27, 0.93), "#EEF0F0", bevel=0.003, outline=0.003, coll=coll, rot=(-0.07, 0, 0.0)), box(f"{name}_bk", (0.72, 0.02, 1.13), (0, 0.23, 0.93), "#DDE0E2", bevel=0.003, outline=0.003, coll=coll, rot=(0.07, 0, 0)),
          _pic(coll, f"{name}_pic", img, 0.71, 1.115, (0, -0.2825, 0.93), rot=(HP - 0.07, 0, 0))]
    for sx in (1, -1):
        ps.append(box(f"{name}_sp{sx}", (0.05, 0.5, 0.01), (sx * 0.12, -0.02, 1.47), "#D7D4CA", bevel=0, outline=0.001, coll=coll))
    return _kit(coll, r, name, ps)


def _helper(coll, name, x, y, yaw, seed, target, on, energy=520, size=34):
    """One of the helpers in the dark, holding a small lamp on the model."""
    r = person(coll, name, x, y, yaw=yaw, seed=seed, top="#ECEAE4", leg_mat=toon("#1A1C20", name="gt99_hl"), prop="lamp")
    _kit(coll, r, name, _face(coll, name, 0.84))
    a = math.radians(yaw)
    px, py, pz = x + 0.42 * math.sin(a), y - 0.42 * math.cos(a), 1.62
    d = math.atan2(target[1] - py, target[0] - px)
    cylinder(f"{name}_can", 0.055, 0.13, (px, py, pz), "#1A1B1D", rot=(0, HP, d), outline=0.003, coll=coll)
    cylinder(f"{name}_len", 0.05, 0.012, (px + 0.07 * math.cos(d), py + 0.07 * math.sin(d), pz), None, mat=toon("#FFF3D8", emission=9.0 if on else 0.2, name=f"gt99_lens{on}"), rot=(0, HP, d), outline=0, coll=coll)
    box(f"{name}_grip", (0.03, 0.03, 0.12), (px, py, pz - 0.1), "#1A1B1D", bevel=0.006, outline=0.001, coll=coll)
    if on:
        _spot(coll, f"{name}_beam", (px + 0.1 * math.cos(d), py + 0.1 * math.sin(d), pz), target, energy=energy, color=(1.0, 0.93, 0.8), size_deg=size, blend=0.45)


def gt_show(coll, opts):
    dark = opts.get("rack") == "lights_down"
    w, y0, y1, h = 7.4, -5.5, 4.0, 3.7
    st, bu = _img("stone"), _img("burl")
    stone = toon("#1B2026", pattern=("img:" + st) if st else "concrete", rough=0.16, scale=0.3, name="gt_stone")
    burl = toon("#6A2418", pattern=("img:" + bu) if bu else "wood", rough=0.25, scale=0.9, name="gt_burl")
    ebony = toon("#23262A", pattern="wood", scale=2.0, rough=0.35, contrast=0.3, name="gt_ebony")
    salmon = toon("#8E4A38", pattern="plaster", rough=0.85, contrast=0.2, name="gt_salmon")
    _shell(coll, w, y0, y1, h, stone, salmon, toon("#1C1A19", pattern="plaster", rough=0.95, name="gt_showceil"))
    for k in range(8):  # slab joints
        box(f"jx{k}", (w, 0.006, 0.002), (0, y0 + 0.9 + k * 1.2, 0.0015), "#0A0C0F", bevel=0, outline=0, coll=coll)
        box(f"jy{k}", (0.006, y1 - y0, 0.002), (-3.6 + k * 1.05, (y0 + y1) / 2, 0.0015), "#0A0C0F", bevel=0, outline=0, coll=coll)
    # back wall, left to right: burl pilaster, open black doorway with a pale marble sill, green silk curtain, burl pilaster, empty bookcase
    yb = y1 - 0.05
    box("void", (1.75, 0.02, 2.75), (-0.95, yb + 0.01, 1.4), "#050506", bevel=0, outline=0, coll=coll)
    box("sill", (1.95, 0.42, 0.06), (-0.95, yb - 0.17, 0.03), None, mat=toon("#B9B7AF", pattern="concrete", rough=0.25, contrast=0.2, name="gt_marble"), bevel=0.008, outline=0.003, coll=coll)
    box("lintel", (2.3, 0.14, 0.3), (-0.95, yb - 0.05, 2.9), None, mat=ebony, bevel=0.02, outline=0.004, coll=coll)
    def pil(n, x, ww=0.36):
        box(f"{n}p", (ww, 0.12, 3.3), (x, yb - 0.05, 1.7), None, mat=burl, bevel=0.01, outline=0.003, coll=coll)
        for sx in (1, -1):
            box(f"{n}e{sx}", (0.05, 0.17, 3.3), (x + sx * ww / 2, yb - 0.06, 1.7), None, mat=ebony, bevel=0.012, outline=0.002, coll=coll)
            box(f"{n}g{sx}", (0.012, 0.18, 3.2), (x + sx * (ww / 2 - 0.035), yb - 0.065, 1.7), "#7D8288", bevel=0, outline=0, coll=coll)
        box(f"{n}b", (ww + 0.12, 0.2, 0.24), (x, yb - 0.08, 0.12), None, mat=toon("#8F9298", pattern="concrete", rough=0.3, name="gt_plinth"), bevel=0.01, outline=0.003, coll=coll)
        box(f"{n}m", (ww + 0.08, 0.19, 0.06), (x, yb - 0.07, 1.62), None, mat=ebony, bevel=0.01, outline=0.002, coll=coll)
        box(f"{n}c", (ww + 0.14, 0.22, 0.16), (x, yb - 0.08, 3.38), None, mat=ebony, bevel=0.02, outline=0.003, coll=coll)
    for n, x in (("p0", -3.45), ("p1", -2.1), ("p2", 0.62), ("p3", 2.75)):
        pil(n, x)
    silk = toon("#2F6B57", rough=0.22, name="gt_silk")
    for k in range(13):  # the green silk, pulled to the right of the doorway and puddling
        x = -0.42 + k * 0.066
        c = cylinder(f"silk{k}", 0.05 + 0.012 * math.sin(k * 2.1), 2.85, (x, yb - 0.3 + 0.035 * math.sin(k * 1.7), 1.43), None, mat=silk, outline=0.001, coll=coll, verts=14, r2=0.036)
        c.rotation_euler = (0, 0.035 * (6 - k) / 6, 0)
    cylinder("silkrod", 0.02, 2.0, (-0.95, yb - 0.3, 2.88), None, mat=ebony, rot=(0, HP, 0), outline=0.001, coll=coll)
    box("bcback", (1.6, 0.03, 3.1), (1.7, yb - 0.02, 1.6), None, mat=salmon, bevel=0, outline=0, coll=coll)
    for z in (0.35, 0.95, 1.45, 1.95, 2.45, 2.95):
        box(f"bcs{z}", (1.72, 0.36, 0.05), (1.7, yb - 0.2, z), None, mat=ebony, bevel=0.008, outline=0.003, coll=coll)
    for x in (0.86, 1.7, 2.54):
        box(f"bcp{x}", (0.05, 0.36, 3.2), (x, yb - 0.2, 1.65), None, mat=ebony, bevel=0.008, outline=0.003, coll=coll)
    box("bcbase", (1.72, 0.4, 0.34), (1.7, yb - 0.2, 0.17), None, mat=burl, bevel=0.01, outline=0.003, coll=coll)
    # right side: pale shutters, a peach curtain on a chain tieback, the tufted velvet sofa on chrome legs, black bookcases
    rx = w / 2 - 0.05
    for k in range(3):
        box(f"shu{k}", (0.05, 0.42, 2.9), (rx, 2.95 - k * 0.45, 1.6), "#B9C4B8", bevel=0.008, outline=0.003, coll=coll)
        for q in range(4):
            box(f"shq{k}{q}", (0.02, 0.28, 0.52), (rx - 0.035, 2.95 - k * 0.45, 0.6 + q * 0.68), "#CBD4C8", bevel=0.012, outline=0.002, coll=coll)
    vel = toon("#9A7E6A", pattern="fleece", rough=0.75, contrast=0.2, name="gt_velvet")
    for k in range(6):
        cylinder(f"pc{k}", 0.06, 3.0, (rx - 0.22 - 0.02 * math.sin(k * 2), 1.72 - k * 0.075, 1.6), "#C79A80", outline=0.001, coll=coll, verts=12, r2=0.045)
    for k in range(9):
        sphere(f"chn{k}", 0.018, (rx - 0.3, 1.8 - k * 0.06, 1.35 - 0.05 * math.sin(k / 8 * math.pi)), (1, 1, 1), "#2A2C2E", outline=0, coll=coll, segs=6)
    sx0, sy0 = 2.72, 1.3
    box("sf_base", (1.0, 2.3, 0.26), (sx0, sy0, 0.34), None, mat=vel, bevel=0.07, outline=0.004, coll=coll)
    for k in range(3):  # fat tufted cushions
        sphere(f"sf_c{k}", 0.42, (sx0 - 0.08, sy0 - 0.74 + k * 0.74, 0.52), (1.05, 0.92, 0.36), None, mat=vel, outline=0.004, coll=coll)
        sphere(f"sf_b{k}", 0.42, (sx0 + 0.36, sy0 - 0.74 + k * 0.74, 0.82), (0.5, 0.92, 0.82), None, mat=vel, outline=0.004, coll=coll)
        for (dy, dz) in ((-0.15, 0.1), (0.15, 0.1), (0, -0.05)):
            sphere(f"sf_t{k}{dy}{dz}", 0.018, (sx0 + 0.165, sy0 - 0.74 + k * 0.74 + dy, 0.86 + dz), (0.5, 1, 1), "#5E4A3C", outline=0, coll=coll, segs=8)
    sphere("sf_arm", 0.36, (sx0, sy0 - 1.2, 0.62), (1.2, 0.5, 0.72), None, mat=vel, outline=0.004, coll=coll)
    chrome = toon("#D5DADF", metallic=1.0, rough=0.08, name="gt_chrome")
    for a in (-0.42, 0.42):
        for b in (-1.05, -0.95, 0.95):
            cylinder(f"sf_l{a}{b}", 0.018, 0.22, (sx0 + a, sy0 + b, 0.11), None, mat=chrome, outline=0.001, coll=coll)
    for x_, yy0, n in ((w / 2 - 0.2, -2.6, 3), (-w / 2 + 0.2, -1.0, 4)):
        for k in range(n + 1):
            box(f"bk{x_}{k}", (0.36, 0.05, 3.2), (x_, yy0 + k * 0.95, 1.6), None, mat=ebony, bevel=0.008, outline=0.003, coll=coll)
        for z in (0.35, 0.95, 1.5, 2.05, 2.6, 3.15):
            box(f"bks{x_}{z}", (0.36, 0.95 * n, 0.045), (x_, yy0 + 0.475 * n, z), None, mat=ebony, bevel=0.006, outline=0.003, coll=coll)
    # bare bulbs on wires
    bulbs = ((-1.5, 1.9), (0.9, 2.2), (-0.1, 0.2), (2.0, -0.4), (-2.3, -0.7))
    for k, (x, y) in enumerate(bulbs):
        zb = 2.55 + 0.12 * (k % 3)
        _seg(coll, f"wire{k}", (x, y, h), (x, y, zb + 0.12), 0.005, toon("#0C0C0D", name="gt_wire"))
        cylinder(f"holder{k}", 0.022, 0.06, (x, y, zb + 0.09), "#1A1816", outline=0, coll=coll).visible_shadow = False
        bl = sphere(f"bulb{k}", 0.045, (x, y, zb), (1, 1, 1.25), None, mat=toon("#FFD9A0", emission=0.03 if dark else 14.0, name="gt_bulb"), outline=0, coll=coll)
        bl.visible_shadow = False
        if not dark:
            _point(coll, f"bl{k}", (x, y, zb), 62, (1.0, 0.8, 0.56), 0.045)
    # the cast, as photographed
    if dark:
        _look99(coll, "mw2", -1.15, 3.35, 4, 74, "vest")
        _helper(coll, "h1", -0.72, 1.35, 78, 81, (1.0, 1.75, 0.85), True, 300, 56)
        _helper(coll, "h2", 1.95, 1.0, 230 - 360, 82, (1.0, 1.75, 0.8), True, 170, 60)
        _helper(coll, "h3", -2.3, 2.4, 135, 83, (-1.15, 3.35, 1.1), True, 150)
        _spot(coll, "h1_fill", (-0.2, -1.2, 2.0), (-0.98, 1.0, 1.2), energy=60, color=(1.0, 0.9, 0.75), size_deg=30, blend=0.7)
    else:
        _look99(coll, "m1", -2.35, 2.5, 14, 91, "navy")
        _look99(coll, "m2", -1.85, 2.95, 8, 92, "white")
        _look99(coll, "m3", 1.0, 1.85, -8, 93, "trench")
        _look99(coll, "m4", -2.75, 1.4, 30, 94, "leather")
        _board_man(coll, "b1", 1.62, 2.95, -10, 95, "board1")
        _board_man(coll, "b2", 0.3, 3.0, 0, 96, "board2")
        _board_man(coll, "b3", 2.05, -1.35, -40, 97, "board3")
    # the public, standing in the dark along both walls
    rnd = random.Random(99)
    for k in range(9):
        sx = 1 if k % 2 else -1
        y = -2.9 + (k // 2) * 0.62
        if sx > 0 and y > -1.8 and not dark:
            continue
        person(coll, f"pub{k}", sx * rnd.uniform(2.35, 2.9), y, yaw=-sx * rnd.uniform(60, 110), seed=200 + k, top=rnd.choice(["#121317", "#1B1C22", "#26262B", "#1E1A18"]))
    lights(sky="#20242C", ambient=0.3 if dark else 0.2, sun_color="#FFE0B0", sun_energy=0.02, sun_angle=(60, 0, 20), fill=False)
    # the hard camera-side light seen in every photo; in the dark only a faint one so Dre still reads
    _spot(coll, "flash", (-0.9, -4.6, 2.3), (0.0, 1.0, 0.9), energy=230 if dark else 620, color=(1.0, 0.95, 0.88), size_deg=34 if dark else 50, blend=0.5)
    if dark:
        _spot(coll, "dre_lamp", (1.5, -2.6, 1.7), (0.0, 0.1, 1.2), energy=300, color=(1.0, 0.92, 0.78), size_deg=36, blend=0.5)
    return {"marks": {"center": (0, -0.6, 0), "host": (0.4, 0.1, 0), "door": (-0.95, 3.45, 0), "walk_end": (-0.75, 0.55, 0), "lamp_start": (1.05, 2.5, 0), "lamp_end": (1.0, 1.35, 0), "lamp_host": (0.1, 0.0, 0), "back": (-0.8, 2.6, 0), "sofa": (1.35, 0.4, -16), "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.8, 0), "entrance": (0, -3.4, 0)},
            "surfaces": {"sneakers": (-1.85, 2.8, 0.22), "bulb": bulbs[2] + (2.5,), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.0, -4.5, 1.7), "target": (0, 1.4, 1.3)}}


# ================================================================ 5. the Italian shoe workshop
def gt_italy(coll, opts):
    rnd = random.Random(2004)
    w, y0, y1, h = 8.4, -5.5, 4.4, 4.2
    plas = toon("#E6D3B4", pattern="plaster", rough=0.9, contrast=0.2, name="gi_plaster")
    _shell(coll, w, y0, y1, h, toon("#A85A3A", pattern="tiles", scale=1.1, rough=0.35, contrast=0.2, name="gi_cotto"), plas, toon("#E2D2B8", pattern="plaster", name="gi_ceil"))
    wood = toon("#9A6A3E", pattern="wood", scale=1.6, rough=0.45, name="gi_wood")
    beam = toon("#5E3E26", pattern="wood", scale=1.0, rough=0.8, contrast=0.4, name="gi_beam")
    iron = toon("#2C2E30", metallic=0.4, rough=0.5, name="gi_iron")
    brass = toon("#C79A4A", metallic=0.9, rough=0.3, name="gi_brass")
    green = toon("#3F5A4C", rough=0.4, name="gi_green")
    stone = toon("#B8A98C", pattern="concrete", rough=0.9, contrast=0.2, name="gi_stone")
    for k in range(7):
        box(f"beam{k}", (w, 0.2, 0.24), (0, -4.6 + k * 1.45, h - 0.12), None, mat=beam, bevel=0.015, outline=0.004, coll=coll)
    box("ridge", (0.28, y1 - y0, 0.3), (0, (y0 + y1) / 2, h - 0.36), None, mat=beam, bevel=0.015, outline=0.004, coll=coll)
    # two arched windows onto hills and cypresses (back wall, either side of the lit display)
    yb = y1 - 0.02
    for u, wx in enumerate((-3.0, 3.0)):
        plane(f"sky{u}", 1.3, 2.3, (wx, yb - 0.02, 2.05), (HP, 0, 0), mat=toon("#BFE0F4", emission=1.25, name="gi_sky"), coll=coll)
        cylinder(f"skya{u}", 0.65, 0.02, (wx, yb - 0.02, 3.2), None, mat=toon("#BFE0F4", emission=1.25, name="gi_sky"), rot=(HP, 0, 0), outline=0, coll=coll, verts=40)
        for k, (dx, hh, c, ww) in enumerate(((-0.3, 0.5, "#8FA66A", 0.7), (0.28, 0.42, "#7C9A5C", 0.75), (0.0, 0.26, "#9DB277", 1.0))):
            sphere(f"hill{u}{k}", 1.0, (wx + dx, yb - 0.035 - k * 0.004, 0.92), (ww * 0.58, 0.004, hh * 1.7), None, mat=toon(c, emission=0.85, name=f"gi_hill{k}"), outline=0, coll=coll)
        for k in range(5):
            sphere(f"cyp{u}{k}", 0.1, (wx - 0.5 + k * 0.23, yb - 0.055, 1.45 + 0.09 * (k % 2)), (0.45, 0.03, 2.3), None, mat=toon("#33502F", emission=0.6, name="gi_cyp"), outline=0, coll=coll)
        for q in (-0.65, 0, 0.65):
            box(f"wv{u}{q}", (0.05, 0.07, 2.35), (wx + q, yb - 0.08, 2.05), None, mat=green, bevel=0.005, outline=0.002, coll=coll)
        for z in (0.9, 1.65, 2.42, 3.2):
            box(f"wh{u}{z}", (1.35, 0.07, 0.045), (wx, yb - 0.08, z), None, mat=green, bevel=0.005, outline=0.002, coll=coll)
        for k in range(13):
            a = k * math.pi / 12
            box(f"arch{u}{k}", (0.2, 0.14, 0.22), (wx + 0.76 * math.cos(a), yb - 0.06, 3.2 + 0.76 * math.sin(a)), None, mat=stone, bevel=0.012, outline=0.003, coll=coll, rot=(0, HP - a, 0))
        for sx in (1, -1):
            for k in range(8):
                box(f"jam{u}{sx}{k}", (0.2, 0.14, 0.27), (wx + sx * 0.76, yb - 0.06, 1.03 + k * 0.285), None, mat=stone, bevel=0.012, outline=0.003, coll=coll)
        box(f"wsill{u}", (1.7, 0.3, 0.09), (wx, yb - 0.14, 0.84), None, mat=stone, bevel=0.012, outline=0.003, coll=coll)
        for k in range(3):
            cylinder(f"ger{u}{k}", 0.08, 0.13, (wx - 0.45 + k * 0.45, yb - 0.17, 0.95), "#B5603C", outline=0.002, coll=coll, r2=0.095)
            for q in range(8):
                sphere(f"gerl{u}{k}{q}", 0.05, (wx - 0.45 + k * 0.45 + rnd.uniform(-0.09, 0.09), yb - 0.17 + rnd.uniform(-0.05, 0.05), 1.06 + rnd.uniform(0, 0.13)), (1, 1, 0.8), ["#4F7A3E", "#C8372E", "#5E8A48"][q % 3], outline=0, coll=coll, segs=8)
    # the finished pairs: a tall walnut display between the windows, every niche lit
    dw, dz = 3.7, 3.0
    box("dsp", (dw, 0.08, dz), (0, yb - 0.05, 0.35 + dz / 2), "#3A2718", bevel=0, outline=0.003, coll=coll)
    for k in range(6):
        box(f"dv{k}", (0.05, 0.4, dz), (-dw / 2 + k * dw / 5, yb - 0.22, 0.35 + dz / 2), None, mat=wood, bevel=0.005, outline=0.003, coll=coll)
    rows = 6
    var = ["white", "black", "white", "painted", "black", "graffiti", "white", "vintage", "black", "white", "graffiti2"]
    for r_ in range(rows + 1):
        z = 0.35 + r_ * dz / rows
        box(f"dh{r_}", (dw + 0.05, 0.42, 0.045), (0, yb - 0.22, z), None, mat=wood, bevel=0.005, outline=0.003, coll=coll)
        if r_ < rows:
            for k in range(5):
                x = -dw / 2 + (k + 0.5) * dw / 5
                G.pair(coll, f"dp{r_}{k}", var[(r_ * 5 + k * 3) % len(var)], (x, yb - 0.25, z + 0.024), yaw=-68 if (k + r_) % 2 else 68, k=1.55, gap=0.05)
                box(f"dl{r_}{k}", (dw / 5 - 0.1, 0.02, 0.012), (x, yb - 0.4, z + dz / rows - 0.032), None, mat=toon("#FFE3B0", emission=4.5, name="gi_led"), bevel=0, outline=0, coll=coll)
    box("dcor", (dw + 0.3, 0.5, 0.12), (0, yb - 0.24, 3.42), None, mat=wood, bevel=0.03, outline=0.004, coll=coll)
    box("dbase", (dw + 0.1, 0.46, 0.34), (0, yb - 0.24, 0.17), None, mat=wood, bevel=0.01, outline=0.004, coll=coll)
    area_light("dspl", (0, yb - 1.5, 2.9), energy=150, size=2.6, color="#FFE2B4", rot=(math.radians(55), 0, 0))
    # hero table in front: a white and a black pair on oak blocks, tissue, a plain box, a shoe tree
    hx, hy = 1.15, 1.35
    box("ht", (1.7, 0.75, 0.07), (hx, hy, 0.88), None, mat=wood, bevel=0.012, outline=0.004, coll=coll)
    for sx in (-0.75, 0.75):
        for sy in (-0.28, 0.28):
            cylinder(f"htl{sx}{sy}", 0.035, 0.85, (hx + sx, hy + sy, 0.43), None, mat=wood, outline=0.002, coll=coll, r2=0.045)
    for k, (x, v) in enumerate(((-0.2, "white"), (0.21, "black"))):
        box(f"hb{k}", (0.39, 0.34, 0.09), (hx + x, hy - 0.03, 0.96), None, mat=toon("#C9A878", pattern="wood", scale=3, rough=0.5, name="gi_oak"), bevel=0.008, outline=0.003, coll=coll)
        G.single(coll, f"hs{k}a", v, (hx + x + 0.07, hy + 0.06, 1.005), (0, 0, -90), k=1.12)
        G.single(coll, f"hs{k}b", v, (hx + x + 0.05, hy - 0.12, 1.005), (0, 0, -80), k=1.12)
    for k in range(3):
        box(f"hbx{k}", (0.36, 0.26, 0.13), (hx + 0.72, hy + 0.14, 0.985 + k * 0.133), "#F4F1E8", bevel=0.005, outline=0.003, coll=coll, rot=(0, 0, 0.1 * k))
    # left: lasting bench with GATs on lasts, soles, thread, glue, tools
    lx, ly = -2.35, 1.35
    box("lb", (2.2, 0.8, 0.08), (lx, ly, 0.86), None, mat=wood, bevel=0.012, outline=0.004, coll=coll)
    for sx in (-0.95, 0.95):
        box(f"lbl{sx}", (0.1, 0.7, 0.82), (lx + sx, ly, 0.41), None, mat=beam, bevel=0.01, outline=0.003, coll=coll)
    box("lbs", (1.9, 0.6, 0.04), (lx, ly, 0.3), None, mat=beam, bevel=0.005, outline=0.002, coll=coll)
    for k in range(6):
        _last(coll, f"ll{k}", (lx - 0.9 + k * 0.24, ly + 0.22, 0.9), yaw=rnd.uniform(-10, 10), wood=rnd.choice(["#C79A66", "#B98650"]))
    for k in range(4):  # uppers without soles standing on their lasts
        G.single(coll, f"up{k}", ["white", "black"][k % 2], (lx - 0.75 + k * 0.3, ly - 0.1, 0.9), (0, 0, -25), k=1.05)
        cylinder(f"upc{k}", 0.034, 0.09, (lx - 0.75 + k * 0.3 + 0.0, ly - 0.08, 1.03), "#C79A66", outline=0.002, coll=coll)
    gum = toon("#B8763A", rough=0.45, name="gi_gum")
    for k in range(8):
        box(f"so{k}", (0.095, 0.27, 0.024), (lx + 0.6, ly - 0.08, 0.913 + k * 0.025), None, mat=gum, bevel=0.01, outline=0.002, coll=coll, rot=(0, 0, rnd.uniform(-0.12, 0.12)))
    for k in range(10):
        box(f"so2{k}", (0.095, 0.27, 0.024), (lx - 0.6 + (k // 5) * 0.3, ly - 0.05, 0.335 + (k % 5) * 0.025), None, mat=gum, bevel=0.01, outline=0.002, coll=coll)
    for k in range(5):
        cylinder(f"tc{k}", 0.038, 0.11, (lx + 0.8 + (k % 2) * 0.1, ly + 0.05 + (k // 2) * 0.1, 0.955), ["#EDE8D8", "#C7BFA8", "#1B1B1D", "#EDE8D8", "#A87A46"][k], outline=0.002, coll=coll, r2=0.018)
    for k in range(3):
        cylinder(f"gl{k}", 0.05, 0.1, (lx + 0.3 + k * 0.12, ly + 0.26, 0.95), ["#C8372E", "#E0B12A", "#D8D5CC"][k], outline=0.002, coll=coll)
    _seg(coll, "hm", (lx + 0.12, ly - 0.32, 0.92), (lx + 0.4, ly - 0.25, 0.92), 0.013, wood)
    box("hmh", (0.045, 0.11, 0.045), (lx + 0.42, ly - 0.245, 0.93), None, mat=iron, bevel=0.01, outline=0.002, coll=coll, rot=(0, 0, 0.25))
    for nm, x, yy, a, sd in (("cob1", lx - 0.35, ly + 0.75, 0, 301), ("cob2", 3.35, 0.65, 180, 302)):
        p = person(coll, nm, x, yy, yaw=a, seed=sd, top="#E9E2D2", seated=nm == "cob2")
        hip = 0.47 if nm == "cob2" else 0.84
        _kit(coll, p, nm, _face(coll, nm, hip, brow="#77716A") + [box(f"{nm}_ap", (0.27, 0.02, 0.62 if nm == "cob1" else 0.4), (0, -0.158, hip + 0.22), "#6B4326", bevel=0.01, outline=0.003, coll=coll)])
    # right: green flat-bed machine with an upper, hides on a rail, clicking press
    mx, my = 3.3, -0.05
    box("mt", (1.1, 0.6, 0.05), (mx, my, 0.8), None, mat=wood, bevel=0.008, outline=0.003, coll=coll)
    for sx in (-0.45, 0.45):
        _seg(coll, f"ml{sx}", (mx + sx, my - 0.22, 0), (mx + sx, my + 0.22, 0.78), 0.022, iron); _seg(coll, f"mk{sx}", (mx + sx, my + 0.22, 0), (mx + sx, my - 0.22, 0.78), 0.022, iron)
    box("mb", (0.52, 0.19, 0.07), (mx, my, 0.86), None, mat=green, bevel=0.015, outline=0.003, coll=coll)
    box("mp", (0.13, 0.15, 0.28), (mx + 0.19, my, 1.02), None, mat=green, bevel=0.035, outline=0.003, coll=coll)
    box("ma", (0.48, 0.13, 0.11), (mx, my, 1.16), None, mat=green, bevel=0.035, outline=0.003, coll=coll)
    box("mh", (0.1, 0.11, 0.2), (mx - 0.19, my, 1.07), None, mat=green, bevel=0.02, outline=0.003, coll=coll)
    cylinder("mw", 0.085, 0.03, (mx + 0.29, my, 1.14), None, mat=brass, rot=(0, HP, 0), outline=0.002, coll=coll)
    cylinder("mth", 0.024, 0.08, (mx + 0.06, my, 1.26), "#EDE8D8", outline=0.001, coll=coll)
    G.single(coll, "mup", "white", (mx - 0.36, my - 0.02, 0.83), (0, 0, 60), k=1.0)
    cylinder("hrail", 0.018, 2.4, (w / 2 - 0.35, 2.2, 2.3), None, mat=iron, rot=(HP, 0, 0), outline=0.001, coll=coll)
    for k in range(9):
        hm = toon(["#F2EFE6", "#BDBAB2", "#17171A", "#C8C4BA", "#A8703E", "#F2EFE6", "#2A2A2D", "#BDBAB2", "#7A4A2A"][k], pattern="leather", rough=0.5, name=f"gi_hide{k}")
        box(f"hide{k}", (0.5, 0.02, 1.35 + 0.15 * math.sin(k * 3)), (w / 2 - 0.36, 1.15 + k * 0.26, 1.6), None, mat=hm, bevel=0.008, outline=0.003, coll=coll, rot=(0, 0.03 * math.sin(k * 5), rnd.uniform(-0.1, 0.1)))
    for k in range(7):
        cylinder(f"roll{k}", 0.075, 1.1, (-w / 2 + 0.3 + (k % 3) * 0.16, 3.55 - (k // 3) * 0.18, 0.57), None, mat=toon(["#F2EFE6", "#BDBAB2", "#17171A", "#A8703E"][k % 4], pattern="leather", rough=0.5, name=f"gi_roll{k % 4}"), outline=0.003, coll=coll)
    # wall of lasts (left), racking trolley of drying pairs (right front), pattern cards, crucial tools
    for r_ in range(6):
        z = 0.95 + r_ * 0.38
        box(f"lsh{r_}", (0.26, 3.2, 0.03), (-w / 2 + 0.14, 0.4, z), None, mat=beam, bevel=0.004, outline=0.002, coll=coll)
        for k in range(12):
            _last(coll, f"wl{r_}{k}", (-w / 2 + 0.17, -1.05 + k * 0.265, z + 0.017), yaw=90, wood=rnd.choice(["#C79A66", "#B98650", "#D2AA78", "#8E6238"]))
    tx, ty = 3.45, -1.9
    for r_ in range(6):
        z = 0.2 + r_ * 0.3
        box(f"rk{r_}", (0.5, 1.2, 0.02), (tx, ty, z), None, mat=wood, bevel=0, outline=0.002, coll=coll)
        for k in range(4):
            G.pair(coll, f"rkp{r_}{k}", ["white", "white", "black", "white"][(k + r_) % 4], (tx, ty - 0.45 + k * 0.3, z + 0.012), yaw=-90, k=0.92)
    for sx in (-0.25, 0.25):
        for sy in (-0.6, 0.6):
            cylinder(f"rkl{sx}{sy}", 0.016, 1.95, (tx + sx, ty + sy, 1.02), None, mat=iron, outline=0.001, coll=coll)
            sphere(f"rkw{sx}{sy}", 0.04, (tx + sx, ty + sy, 0.04), (0.5, 1, 1), "#151515", outline=0, coll=coll, segs=10)
    kraft = toon("#C9A877", rough=0.95, name="gi_kraft")
    for k in range(12):
        box(f"pat{k}", (0.004, 0.22 + 0.06 * (k % 3), 0.14 + 0.05 * (k % 2)), (w / 2 - 0.02, -1.6 + (k % 6) * 0.36, 2.55 + (k // 6) * 0.35), None, mat=kraft, bevel=0.03, outline=0.002, coll=coll, rot=(rnd.uniform(-0.3, 0.3), 0, 0))
    for k, (x, y) in enumerate(((-2.35, 0.95), (1.15, 1.0), (3.2, -0.2), (-0.6, -0.7))):
        _seg(coll, f"pc{k}", (x, y, h - 0.2), (x, y, 2.75), 0.006, iron)
        cone(f"ps{k}", 0.24, 0.2, (x, y, 2.58), None, coll=coll, mat=toon("#2F4A3E", rough=0.3, name="gi_shade"))
        b = sphere(f"pb{k}", 0.055, (x, y, 2.56), (1, 1, 1), None, mat=toon("#FFE2AE", emission=8.0, name="gi_bulb"), outline=0, coll=coll); b.visible_shadow = False
        _spot(coll, f"pl{k}", (x, y, 2.52), (x, y, 0), energy=120, color=(1.0, 0.86, 0.64), size_deg=105, blend=0.8)
    for k in range(30):  # leather offcuts on the tiles
        box(f"off{k}", (rnd.uniform(0.03, 0.12), rnd.uniform(0.015, 0.05), 0.004), (rnd.uniform(-3.2, 3.0), rnd.uniform(-1.0, 1.0), 0.004), rnd.choice(["#F2EFE6", "#BDBAB2", "#1B1B1D", "#A8703E"]), bevel=0, outline=0.001, coll=coll, rot=(0, 0, rnd.uniform(0, 3)))
    lights(sky="#E9DCC4", ambient=0.32, sun_color="#FFE3B4", sun_energy=0.5, sun_angle=(52, 0, 35), fill=False)
    for u, wx in enumerate((-3.0, 3.0)):
        area_light(f"wl{u}", (wx, yb - 0.4, 2.3), energy=75, size=1.4, color="#FFF2DA", rot=(math.radians(-75), 0, 0))
    area_light("front_soft", (0.3, -4.3, 2.3), energy=215, size=3.5, color="#FFF1DC", rot=(math.radians(72), 0, 0))
    _spot(coll, "hero_t", (hx - 0.5, hy - 2.0, 2.8), (hx, hy, 1.0), energy=150, color=(1, 0.95, 0.86), size_deg=36, blend=0.6)
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_low", (0.7, -2.3, 1.1), (0, -0.55, 0.1), energy=130, color=(1, 0.96, 0.9), size_deg=30)
    return {"marks": {"center": (-0.15, -0.6, 0), "wall": (-0.35, 2.0, 0), "back": (-0.35, 2.5, 0), "bench": (-1.2, 0.35, 10), "table": (0.15, 0.6, -6), "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.8, 0), "entrance": (0, -3.4, 0)},
            "surfaces": {"hero": (hx + 0.0, hy - 0.05, 1.07), "display": (0, yb - 0.3, 1.9), "bench": (lx, ly, 0.95), "floor": (0.3, -0.5, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.1, -4.7, 1.8), "target": (0, 1.4, 1.35)}}
