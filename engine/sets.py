"""Environments ("sets"): cozy, detailed, warmly lit locations built from the prop library.

Each set returns a dict:
  marks:    name -> (x, y, yaw_degrees)   staging positions for actors (yaw 0 = facing camera / -Y)
  surfaces: name -> (x, y, z)             tabletop spots for hand props (phone on the desk...)
  props:    name -> root object           named set dressing the plan can target (desk, chair, door...)
  seats:    name -> (x, y, yaw_degrees)   where to sit
  camera:   default framing hints
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import props as P
from common import box, capsule, cone, cylinder, image_mat, plane, sphere, toon, torus
from look import area_light, lights, TIME_OF_DAY

SETS = ["bedroom", "living_room", "doorstep", "street", "warehouse", "qc_station", "store", "cafe", "office", "studio", "runway", "gig", "boutique", "wild",
        "archive_store", "dark_runway"]


def _place(obj, x, y, z=0.0, yaw=0.0):
    obj.location = (x, y, z)
    obj.rotation_euler = (0, 0, math.radians(yaw))
    return obj


_LAST_ROOM = {}


def _room(coll, w, d, h, wall, floor="#8A5A3A", floor_kind="planks", right_wall=True, ceiling=True, trim="#6E4A30"):
    _LAST_ROOM.clear()
    _LAST_ROOM.update({"bounds": (-w / 2 + 0.25, w / 2 - 0.25, -d / 2 - 2.5, d / 2 - 0.4, h - 0.2)})
    ext = 5.0  # walls/floor continue behind the camera so angled shots never see the void
    D = d + ext
    yc = (d / 2) - D / 2
    fl = plane("floor", w, D, (0, yc, 0), mat=toon(floor, pattern=floor_kind, scale=1.0, rough=0.5), coll=coll)
    wm = toon(wall, pattern="paint", contrast=0.22)
    back = plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=wm, coll=coll)
    left = plane("wall_left", D, h, (-w / 2, yc, h / 2), (math.pi / 2, 0, math.pi / 2), mat=wm, coll=coll)
    parts = [fl, back, left]
    if right_wall:
        parts.append(plane("wall_right", D, h, (w / 2, yc, h / 2), (math.pi / 2, 0, -math.pi / 2), mat=wm, coll=coll))
    if ceiling:
        parts.append(plane("ceiling", w, D, (0, yc, h), (math.pi, 0, 0), mat=toon("#E8C9A6", pattern="plaster"), coll=coll))
    tm = toon(trim, pattern="wood", scale=3)
    parts.append(box("trim_back", (w, 0.03, 0.1), (0, d / 2 - 0.015, 0.05), None, mat=tm, bevel=0.004, outline=0, coll=coll))
    parts.append(box("trim_left", (0.03, d, 0.1), (-w / 2 + 0.015, 0, 0.05), None, mat=tm, bevel=0.004, outline=0, coll=coll))
    if right_wall:
        parts.append(box("trim_right", (0.03, d, 0.1), (w / 2 - 0.015, 0, 0.05), None, mat=tm, bevel=0.004, outline=0, coll=coll))
    return parts


def _interior_light(window_dir=(55, 0, -140), warmth="#FFC48A", energy=3.0, tod="day"):
    t = TIME_OF_DAY.get(tod, TIME_OF_DAY["day"])
    sun = lights(sky=t["sky"], ambient=0.35, sun_color=warmth, sun_energy=energy, sun_angle=window_dir, fill=False)
    area_light("fill", (0.5, -3.5, 2.2), energy=320, size=4.0, color="#FFE2C4", rot=(math.radians(65), 0, 0))
    area_light("bounce", (0, 0.5, 2.7), energy=180, size=3.0, color="#FFB27A", rot=(0, 0, 0))
    return sun


def _screens(opts):
    return opts.get("screens") or {}


# ------------------------------------------------------------------------- sets

def bedroom(coll, opts):
    rnd = random.Random(opts.get("seed", 1))
    w, d, h = 4.4, 3.8, 2.7
    _room(coll, w, d, h, opts.get("wall", "#D98E5F"), "#9A6440")
    sc = _screens(opts)
    pr = {}
    pr["window"] = _place(P.window("window", 1.1, 1.2, coll=coll), 1.1, d / 2 - 0.02, 1.55)
    pr["desk"] = _place(P.desk("desk", coll=coll), -0.75, d / 2 - 0.36)
    pr["monitor"] = _place(P.monitor("monitor", sc.get("monitor") or sc.get("laptop"), coll=coll), -0.9, d / 2 - 0.3, 0.62)
    pr["keyboard"] = _place(P.keyboard("keyboard", coll=coll), -0.95, d / 2 - 0.55, 0.62)
    pr["lamp"] = _place(P.lamp("desk_lamp", coll=coll), -1.25, d / 2 - 0.25, 0.62)
    _place(P.pencil_cup("pencils", coll=coll), -0.35, d / 2 - 0.3, 0.62)
    pr["chair"] = _place(P.office_chair("chair", "#2B3A67", coll=coll), -0.85, d / 2 - 1.05, 0, 180)
    pr["bookshelf"] = _place(P.bookshelf("bookshelf", coll=coll, seed=rnd.randint(1, 99)), -w / 2 + 0.18, 0.3, 0, 90)
    pr["bed"] = _place(P.bed("bed", rnd.choice(["#3E5C8A", "#5E7A3A", "#8C2F39"]), coll=coll), w / 2 - 0.6, -0.2, 0, 0)
    pr["rug"] = _place(P.rug("rug", coll=coll), 0.1, -0.1)
    _place(P.plant("plant1", coll=coll, seed=2), w / 2 - 0.3, d / 2 - 0.3)
    _place(P.plant("plant2", coll=coll, size=0.6, seed=4), -0.2, d / 2 - 0.25, 0.62)
    pr["poster"] = _place(P.poster("poster", sc.get("poster"), "#2B3A67", coll=coll), -0.5, d / 2 - 0.01, 1.7)
    _place(P.poster("poster2", None, "#E0A33A", 0.35, 0.45, coll=coll, seed=7), -1.25, d / 2 - 0.01, 1.55)
    shelf = box("wallshelf", (0.9, 0.22, 0.03), (-0.9, d / 2 - 0.11, 2.05), None, mat=toon("#7A4A2A", pattern="wood"), bevel=0.004, outline=0, coll=coll)
    for i in range(6):
        box(f"shelfbook{i}", (0.04, 0.16, rnd.uniform(0.16, 0.24)), (-1.25 + i * 0.05, d / 2 - 0.11, 2.15), rnd.choice(["#C94F3D", "#3E6E8E", "#E0A33A", "#2F7D5B"]), bevel=0.003, outline=0, coll=coll)
    _place(P.plant("shelfplant", coll=coll, size=0.4, seed=8), -0.6, d / 2 - 0.11, 2.065)
    for k, (x, z, c) in enumerate(((0.35, 1.75, "#C94F3D"), (-2.05, 1.5, "#F2D06B"))):
        plane(f"bandposter{k}", 0.5, 0.7, (x, d / 2 - 0.012, z), (math.pi / 2, 0, 0), mat=toon(c, name=f"bandposter_mat{k}"), coll=coll)
        plane(f"bandposter_art{k}", 0.36, 0.36, (x, d / 2 - 0.014, z + 0.06), (math.pi / 2, 0, 0), mat=toon("#141418", name="poster_ink"), coll=coll)
    for k in range(14):  # fairy lights along the top of the back wall
        sphere(f"fairy{k}", 0.025, (-w / 2 + 0.3 + k * 0.3, d / 2 - 0.03, 2.4 - 0.06 * math.sin(k * 0.9)), (1, 1, 1), None, mat=toon("#FFE7B0", emission=3.0, name="fairy"), outline=0, coll=coll)
    # guitar on a stand by the bookshelf
    gb = box("guitar_body", (0.36, 0.1, 0.46), (-w / 2 + 0.55, -0.9, 0.42), "#1E1E24", bevel=0.1, outline=0.004, coll=coll)
    box("guitar_neck", (0.05, 0.03, 0.62), (-w / 2 + 0.55, -0.9, 0.95), "#3A2A1E", bevel=0.005, outline=0.003, coll=coll)
    box("guitar_guard", (0.14, 0.01, 0.16), (-w / 2 + 0.6, -0.95, 0.4), "#F4F1EA", bevel=0.02, outline=0, coll=coll)
    # record player on a low crate of vinyl
    box("crate", (0.5, 0.4, 0.38), (w / 2 - 0.45, d / 2 - 1.2, 0.19), None, mat=toon("#B98A55", pattern="wood"), bevel=0.006, outline=0.003, coll=coll)
    for k in range(8):
        box(f"vinyl{k}", (0.012, 0.32, 0.32), (w / 2 - 0.65 + k * 0.05, d / 2 - 1.2, 0.33), rnd.choice(["#141418", "#C94F3D", "#F4F1EA", "#2B3A67"]), bevel=0.002, outline=0, coll=coll)
    box("turntable", (0.42, 0.34, 0.08), (w / 2 - 0.45, d / 2 - 1.2, 0.62), "#2A2A33", bevel=0.01, outline=0.003, coll=coll)
    cylinder("platter", 0.13, 0.012, (w / 2 - 0.47, d / 2 - 1.2, 0.665), "#111114", outline=0, coll=coll)
    # sneakers kicked off by the bed, a leather jacket over the desk chair
    _place(P.sneaker("floor_shoe1", "#F4F1EA", "#1E1E24", coll=coll), 0.8, -1.0, 0, 30)
    _place(P.sneaker("floor_shoe2", "#F4F1EA", "#1E1E24", coll=coll), 0.95, -0.85, 0, 70)
    box("chair_jacket", (0.4, 0.12, 0.42), (-0.85, d / 2 - 0.85, 0.75), None, mat=toon("#17171C", pattern="leather"), bevel=0.05, outline=0.004, coll=coll)
    _interior_light((50, 0, 155), tod=opts.get("timeOfDay", "golden"))
    return {
        "marks": {"center": (0, -0.4, 0), "left": (-0.9, -0.5, 15), "right": (0.9, -0.5, -15), "desk": (-0.85, d / 2 - 1.15, 180),
                  "bed": (w / 2 - 1.3, -0.4, 0), "window": (1.1, d / 2 - 0.7, 180), "door": (-w / 2 + 0.6, -1.4, 60),
                  "entrance": (-w / 2 + 0.4, -1.6, 70), "front": (0, -1.2, 0), "bookshelf": (-w / 2 + 0.8, 0.3, -90)},
        "surfaces": {"desk": (-0.3, d / 2 - 0.45, 0.62), "desk_left": (-1.2, d / 2 - 0.5, 0.62), "bed": (w / 2 - 0.6, -0.4, 0.48), "floor": (0.2, -0.6, 0)},
        "seats": {"chair": (-0.85, d / 2 - 1.05, 180), "bed": (w / 2 - 1.05, -0.3, -90)},
        "props": pr,
        "camera": {"wide": (0.6, -3.2, 1.55), "target": (0, 0.3, 0.9)},
    }


def living_room(coll, opts):
    w, d, h = 5.0, 4.2, 2.8
    _room(coll, w, d, h, opts.get("wall", "#E2B07A"), "#8A5A3A")
    sc = _screens(opts)
    pr = {}
    pr["sofa"] = _place(P.sofa("sofa", opts.get("sofa", "#3E6E8E"), coll=coll), 0, d / 2 - 0.55)
    pr["coffee_table"] = _place(P.coffee_table("coffee_table", coll=coll), 0, d / 2 - 1.55)
    pr["rug"] = _place(P.rug("rug", "#C46A3C", coll=coll, w=2.6, d=1.8), 0, d / 2 - 1.5)
    pr["tv"] = _place(P.tv("tv", sc.get("tv"), coll=coll), -w / 2 + 0.05, 0.2, 1.0, 90)
    pr["window"] = _place(P.window("window", 1.2, 1.3, coll=coll), 1.6, d / 2 - 0.02, 1.6)
    pr["door"] = _place(P.door("door", coll=coll), w / 2 - 0.02, -0.6, 0, -90)
    pr["floor_lamp"] = _place(P.lamp("lamp", coll=coll), -1.25, d / 2 - 0.4, 0.0)
    _place(P.plant("plant1", coll=coll, size=1.4, seed=3), -1.6, d / 2 - 0.35)
    _place(P.plant("plant2", coll=coll, size=0.9, seed=5), w / 2 - 0.35, d / 2 - 0.35)
    _place(P.bookshelf("shelf", coll=coll, w=1.0, h=1.2, seed=11), -w / 2 + 0.2, -1.2, 0, 90)
    _place(P.mug("mug", coll=coll), 0.2, d / 2 - 1.5, 0.34)
    _place(P.poster("art", sc.get("poster"), "#81B29A", 0.8, 0.6, coll=coll), 0, d / 2 - 0.01, 1.75)
    _interior_light((55, 0, 160), tod=opts.get("timeOfDay", "golden"))
    return {
        "marks": {"center": (0, -0.3, 0), "left": (-1.0, -0.4, 15), "right": (1.0, -0.4, -15), "door": (w / 2 - 0.7, -0.6, -90),
                  "door_outside": (w / 2 + 0.8, -0.6, -90), "entrance": (w / 2 - 0.6, -0.6, -90), "sofa": (0, d / 2 - 1.2, 0),
                  "tv": (-w / 2 + 1.2, 0.2, -90), "window": (1.6, d / 2 - 0.8, 180), "front": (0, -1.4, 0)},
        "surfaces": {"coffee_table": (-0.2, d / 2 - 1.55, 0.34), "sofa": (0.5, d / 2 - 0.6, 0.45), "floor": (0.4, -0.8, 0)},
        "seats": {"sofa": (-0.4, d / 2 - 0.65, 0), "sofa_right": (0.45, d / 2 - 0.65, 0)},
        "props": pr,
        "camera": {"wide": (0, -3.6, 1.6), "target": (0, 0.6, 0.8)},
    }


def doorstep(coll, opts):
    t = opts.get("timeOfDay", "day")
    lights(**{k: v for k, v in TIME_OF_DAY.get(t, TIME_OF_DAY["day"]).items()})
    pr = {}
    plane("ground", 30, 30, mat=toon("#7FA650", pattern="fleece", scale=0.3, rough=0.9), coll=coll)
    plane("path", 1.4, 6, (0, -2.0, 0.005), mat=toon("#C9C2B5", pattern="tiles", scale=1.5), coll=coll)
    box("porch", (3.2, 1.6, 0.18), (0, 0.8, 0.09), None, mat=toon("#B9AFA3", pattern="concrete"), bevel=0.01, outline=0, coll=coll)
    wall = box("facade", (8, 0.3, 4.5), (0, 1.75, 2.25), None, mat=toon(opts.get("wall", "#E8D7BF"), pattern="siding", scale=1.0), bevel=0, outline=0, coll=coll)
    pr["door"] = _place(P.door("door", opts.get("door", "#2F7D5B"), coll=coll), 0, 1.58, 0.18)
    pr["window"] = _place(P.window("window", 1.0, 1.1, "#F1E6D2", "#FFE6B8", outside="none", coll=coll), 2.0, 1.58, 1.7)
    _place(P.window("window2", 1.0, 1.1, "#F1E6D2", "#FFE6B8", outside="none", coll=coll), -2.0, 1.58, 1.7)
    box("mat", (0.9, 0.55, 0.02), (0, 1.0, 0.19), None, mat=toon("#7A4A2A", pattern="canvas"), bevel=0.005, outline=0, coll=coll)
    _place(P.plant("pot1", coll=coll, size=1.3, seed=2), -0.9, 1.25, 0.18)
    _place(P.plant("pot2", coll=coll, size=1.3, seed=6), 0.9, 1.25, 0.18)
    sphere("porchlight", 0.07, (0.65, 1.58, 2.2), (1, 1, 1.3), None, mat=toon("#FFE7B0", emission=2.5, name="porchbulb"), outline=0, coll=coll)
    _place(P.tree("tree", coll=coll), -3.2, -1.0)
    _place(P.tree("tree2", coll=coll, seed=4), 3.6, -0.5)
    for i in range(6):
        sphere(f"bush{i}", 0.4, (-3.2 + i * 1.3 if abs(-3.2 + i * 1.3) > 1.0 else 3.5, 1.3, 0.3), (1.2, 0.8, 0.8), None, mat=toon("#5E8B3A", pattern="fleece", rough=0.9), outline=0, coll=coll)
    return {
        "marks": {"door": (0, 0.6, 0), "porch": (0, 0.5, 0), "center": (0, -0.4, 0), "left": (-1.0, -0.6, 20), "right": (1.0, -0.6, -20),
                  "street": (0, -4.0, 180), "entrance": (-4.0, -1.2, 90), "inside": (0, 2.4, 180), "front": (0, -1.3, 0)},
        "surfaces": {"doorstep": (0.0, 0.95, 0.2), "porch": (0.6, 0.6, 0.18), "floor": (0.4, -0.6, 0)},
        "seats": {}, "props": pr,
        "camera": {"wide": (0.4, -4.2, 1.5), "target": (0, 0.5, 1.0)},
    }


def street(coll, opts):
    t = opts.get("timeOfDay", "day")
    lights(**{k: v for k, v in TIME_OF_DAY.get(t, TIME_OF_DAY["day"]).items()})
    rnd = random.Random(opts.get("seed", 3))
    pr = {}
    plane("road", 40, 8, (0, -5.0, 0), mat=toon("#4A4A55", pattern="concrete", scale=0.5), coll=coll)
    box("sidewalk", (40, 3.2, 0.12), (0, 0.4, 0.06), None, mat=toon("#C9C2B5", pattern="tiles", scale=1.2), bevel=0.01, outline=0, coll=coll)
    for i in range(7):
        x = -12 + i * 4
        hgt = rnd.uniform(5, 9)
        col = rnd.choice(["#E2B07A", "#C46A3C", "#81B29A", "#E8D7BF", "#B9A2F2", "#D98E5F", "#6E8DB5"])
        box(f"bldg{i}", (3.9, 3, hgt), (x, 3.5, hgt / 2), None, mat=toon(col, pattern="bricks" if i % 2 else "plaster", scale=1.0), bevel=0, outline=0, coll=coll)
        for fy in range(int(hgt // 1.6)):
            for fx in range(2):
                plane(f"win{i}_{fy}_{fx}", 0.8, 0.9, (x - 0.9 + fx * 1.8, 1.99, 2.4 + fy * 1.6), (math.pi / 2, 0, 0), mat=toon(rnd.choice(["#FFE6B8", "#9EC9E2", "#2B3550"]), emission=0.8, name=f"wglow{rnd.randint(0, 2)}"), coll=coll)
    # the shop with the official logo sign
    box("shopfront", (3.6, 0.1, 2.3), (0, 1.97, 1.15), None, mat=toon("#1F1F27", rough=0.3), bevel=0.01, outline=0, coll=coll)
    plane("shopglass", 2.4, 1.6, (-0.4, 1.9, 1.1), (math.pi / 2, 0, 0), mat=toon("#FFE6B8", emission=1.0, name="shopglow"), coll=coll)
    board = _logo_board(coll, "shop_sign", opts, 1.6, 0.42, (0, 1.9, 2.75))
    if board:
        pr["sign"] = board
    # street-level shopfronts on the neighbours: glass, door, striped awning, a hanging sign
    for i in range(7):
        x = -12 + i * 4
        if abs(x) < 1:
            continue
        box(f"sfront{i}", (3.4, 0.08, 2.2), (x, 1.98, 1.22), "#1F1F27", bevel=0.01, outline=0, coll=coll)
        plane(f"sglass{i}", 2.0, 1.5, (x - 0.5, 1.93, 1.15), (math.pi / 2, 0, 0), mat=toon(rnd.choice(["#FFE6B8", "#CFE7F5", "#F7D6E0"]), emission=0.9, name=f"sglow{i % 3}"), coll=coll)
        box(f"sdoor{i}", (0.8, 0.06, 1.9), (x + 1.0, 1.93, 1.07), rnd.choice(["#2F7D5B", "#8C2F39", "#2B3A67", "#3A2A1E"]), bevel=0.01, outline=0, coll=coll)
        aw = box(f"awning{i}", (3.4, 0.9, 0.06), (x, 1.55, 2.55), None, mat=toon(rnd.choice(["#C94F3D", "#2B3A67", "#2F7D5B", "#1F1F27"]), pattern="stripes", scale=2.0), bevel=0.01, outline=0.004, coll=coll)
        aw.rotation_euler = (math.radians(-18), 0, 0)
        for k in range(3):
            cylinder(f"planter{i}{k}", 0.12, 0.25, (x - 1.2 + k * 1.2, 1.75, 0.25), "#6E4A30", outline=0, coll=coll)
            sphere(f"shrub{i}{k}", 0.17, (x - 1.2 + k * 1.2, 1.75, 0.45), (1, 1, 0.8), None, mat=toon("#4E8B3A", pattern="fleece", rough=0.9), outline=0, coll=coll)
    # crossing stripes, kerb, hydrant, bike rack, poster column, a scooter
    for k in range(7):
        plane(f"zebra{k}", 0.45, 2.6, (-2.2 + k * 0.75, -3.0, 0.006), mat=toon("#EDEDEF", rough=0.6, name="road_paint"), coll=coll)
    box("kerb", (40, 0.2, 0.14), (0, -1.15, 0.07), "#9A9AA2", bevel=0.01, outline=0, coll=coll)
    cylinder("hydrant", 0.09, 0.5, (-2.4, -0.8, 0.37), "#C94F3D", outline=0.004, coll=coll)
    sphere("hydrant_cap", 0.09, (-2.4, -0.8, 0.62), (1, 1, 0.7), "#C94F3D", outline=0.004, coll=coll)
    for k in range(3):
        bpy_r = box(f"bikerack{k}", (0.04, 0.5, 0.5), (-4.0 + k * 0.4, -0.7, 0.37), "#B0B0B8", bevel=0.02, outline=0, coll=coll)
    cylinder("column", 0.45, 2.6, (6.8, -0.2, 1.42), "#2F5A3A", outline=0.004, coll=coll)
    for k in range(4):
        pl = plane(f"colposter{k}", 0.6, 0.85, (6.8 + 0.46 * math.sin(k * 1.57 - 1.57), -0.2 - 0.46 * math.cos(k * 1.57 - 1.57), 1.6), (math.pi / 2, 0, k * 1.57 - 1.57),
                   mat=toon(["#F2D06B", "#E2552B", "#F4F1EA", "#6E8DB5"][k], name=f"colposter_mat{k}"), coll=coll)
    box("scooter_body", (0.35, 1.0, 0.35), (-3.0, 1.2, 0.5), "#E0A33A", bevel=0.08, outline=0.004, coll=coll)
    for k in (-1, 1):
        cylinder(f"scooter_wheel{k}", 0.17, 0.08, (-3.0, 1.2 + k * 0.45, 0.29), "#111114", rot=(0, math.pi / 2, 0), outline=0.003, coll=coll)
    # distant passers-by on the far pavement
    for k in range(6):
        x = rnd.choice([-1, 1]) * rnd.uniform(4.0, 9.0)
        person(coll, f"walker{k}", x, rnd.uniform(1.1, 1.6), yaw=rnd.choice([90, -90]), seed=700 + k)
        bpy.data.objects[f"walker{k}"].location.z = 0.12
    for i, x in enumerate((-5.5, 5.5)):
        _place(P.street_lamp(f"lamp{i}", coll=coll), x, -0.9, 0.12)
        _place(P.tree(f"tree{i}", coll=coll, seed=10 + i), x + 2.0, -0.6, 0.12)
    pr["bench"] = _place(P.bench("bench", coll=coll), 3.0, 1.2, 0.12)
    _place(P.trash_bin("bin", coll=coll), 4.2, 1.3, 0.12)
    return {
        "marks": {"center": (0, -0.2, 0), "left": (-1.2, -0.3, 20), "right": (1.2, -0.3, -20), "shop": (0, 1.2, 180), "entrance": (-6.0, -0.2, -90),
                  "exit": (6.0, -0.2, 90), "bench": (3.0, 0.8, 0), "front": (0, -1.0, 0)},
        "surfaces": {"bench": (3.4, 1.2, 0.54), "floor": (0.4, -0.4, 0.12)},
        "seats": {"bench": (3.0, 1.15, 0)},
        "props": pr, "floor_z": 0.12,
        "camera": {"wide": (0, -4.6, 1.6), "target": (0, 0.8, 1.2)},
    }


def warehouse(coll, opts, qc=False):
    w, d, h = 12.0, 10.0, 6.0
    _room(coll, w, d, h, opts.get("wall", "#C9C2B5"), "#9A9AA2", "concrete", ceiling=False, trim="#E2702B")
    pr = {}
    rnd = random.Random(opts.get("seed", 4))
    for i in range(3):
        _place(P.shelf_boxes(f"rack{i}", coll=coll, seed=i + 1), -3.5 + i * 3.5, d / 2 - 0.6)
    _place(P.shelf_boxes("rackL", coll=coll, seed=9), -w / 2 + 0.6, 0.5, 0, 90)
    pr["conveyor"] = _place(P.conveyor("conveyor", 4.0, coll=coll), 2.2, 0.4)
    for i in range(3):
        _place(P.package(f"belt_pkg{i}", (0.4, 0.32, 0.28), coll=coll, openable=False), 1.0 + i * 1.1, 0.4, 0.75, rnd.uniform(-15, 15))
    pr["pallet"] = _place(P.pallet("pallet", coll=coll), -2.6, -0.2, 0, 10)
    _place(P.pallet("pallet2", coll=coll, stacked=2, seed=12), 4.6, -1.5, 0, -8)
    # QC station
    pr["qc_table"] = _place(P.table("qc_table", "#E8E4DC", coll=coll, w=1.6, d=0.8, h=0.62, round_top=False), -0.4, -0.6)
    pr["ring_light"] = _place(P.ring_light("ring_light", coll=coll), -1.45, -0.4, 0, 20)
    pr["tripod"] = _place(P.camera_tripod("tripod", coll=coll), 0.7, -1.4, 0, -150)
    pr["scale"] = _place(P.scale("scale", coll=coll), -0.75, -0.55, 0.64)
    if opts.get("logo"):
        pr["sign"] = _place(P.logo_sign("wall_logo", opts["logo"], 2.0, 0.7, coll=coll), 0, d / 2 - 0.03, 4.3)
    for i in range(4):
        x = -4.5 + i * 3
        cylinder(f"hang{i}", 0.006, 1.2, (x, 0, h - 0.6), "#2A2A33", outline=0, coll=coll)
        cylinder(f"shade{i}", 0.08, 0.25, (x, 0, h - 1.3), None, mat=toon("#2B3A67"), r2=0.35, outline=0, coll=coll)
        lt = bpy.data.lights.new(f"hl{i}", "SPOT")
        lt.energy = 450
        lt.spot_size = math.radians(85)
        lt.color = (1.0, 0.88, 0.7)
        lo = bpy.data.objects.new(f"hl{i}", lt)
        coll.objects.link(lo)
        lo.location = (x, 0, h - 1.4)
    lights(sky="#C9D6E2", ambient=0.35, sun_color="#FFE1B8", sun_energy=1.6, sun_angle=(50, 0, 140), fill=True)
    area_light("fill", (0, -6, 3), energy=600, size=6, color="#FFE8D0", rot=(math.radians(70), 0, 0))
    return {
        "marks": {"center": (0, -1.6, 0), "qc_table": (-0.4, -1.25, 0), "conveyor": (2.2, -0.35, 0), "pallet": (-2.6, -1.0, 0),
                  "shelf": (0, d / 2 - 1.4, 180), "left": (-1.4, -1.8, 20), "right": (1.4, -1.8, -20), "entrance": (-w / 2 + 1, -2.5, -90),
                  "dock": (w / 2 - 1.2, -2.0, 90), "front": (0, -2.6, 0)},
        "surfaces": {"qc_table": (-0.2, -0.6, 0.64), "conveyor": (2.8, 0.4, 0.75), "scale": (-0.75, -0.55, 0.7), "floor": (0.4, -1.5, 0)},
        "seats": {}, "props": pr,
        "camera": {"wide": (0.3, -5.2, 1.8), "target": (0, -0.4, 1.0)},
    }


def store(coll, opts):
    w, d, h = 6.0, 5.0, 3.0
    _room(coll, w, d, h, opts.get("wall", "#F1E6D2"), "#D9C7A0", "tiles")
    pr = {}
    pr["rack"] = _place(P.clothes_rack("rack", coll=coll), -1.6, 0.6, 0, 20)
    _place(P.clothes_rack("rack2", coll=coll, seed=12), 1.8, 0.2, 0, -25)
    pr["counter"] = _place(P.counter("counter", "#2B3A67", "#F1E6D2", coll=coll), 0.4, d / 2 - 0.8)
    _place(P.cash_register("register", coll=coll), 0.9, d / 2 - 0.8, 0.85)
    pr["mirror"] = _place(P.mirror("mirror", coll=coll), -w / 2 + 0.05, -0.5, 0, 90)
    # sneaker wall
    for row in range(3):
        box(f"wshelf{row}", (2.2, 0.3, 0.03), (-1.6, d / 2 - 0.15, 0.8 + row * 0.5), None, mat=toon("#7A4A2A", pattern="wood"), bevel=0.004, outline=0, coll=coll)
        for k in range(4):
            cols = ["#F4F1EA", "#E2552B", "#1E1E24", "#6E8DB5", "#C8D84A", "#F28BB0"]
            s = P.sneaker(f"shoe{row}{k}", cols[(row + k) % 6], cols[(row * 2 + k + 1) % 6], coll=coll)
            _place(s, -2.4 + k * 0.5, d / 2 - 0.15, 0.815 + row * 0.5, -70)
    board = _logo_board(coll, "store_logo", opts, 1.4, 0.5, (0.4, d / 2 - 0.02, 2.2))
    if board:
        pr["sign"] = board
    _place(P.table("display", "#2B2B33", coll=coll, w=1.0, d=0.6, h=0.72, round_top=False), 1.9, -1.2)
    for k in range(2):
        _place(P.jeans_folded(f"display_jeans{k}", coll=coll, label_dark=opts.get("sign_dark")), 1.7 + k * 0.42, -1.2, 0.74, (-5, 7)[k])
    mq = person(coll, "mannequin", 2.4, 1.6, yaw=-30, seed=4242, top="#141418")
    for o in mq.children:
        if "head" in o.name or "hair" in o.name:
            o.data.materials.clear()
            o.data.materials.append(toon("#F2F0EB", rough=0.3, name="mannequin_white"))
    _place(P.plant("plant1", coll=coll, size=1.5, seed=3), w / 2 - 0.4, d / 2 - 0.4)
    _place(P.rug("rug", "#2B3A67", "#F1E6D2", coll=coll, w=2.4, d=1.6), 0, -0.6)
    for i in range(3):
        cylinder(f"pend{i}", 0.12, 0.2, (-1.5 + i * 1.5, 0.2, h - 0.5), None, mat=toon("#FFE7B0", emission=2.0, name="pendant"), r2=0.2, outline=0, coll=coll)
    _interior_light((50, 0, 165), energy=2.2, tod="day")
    return {
        "marks": {"center": (0, -0.8, 0), "rack": (-1.6, -0.2, 20), "counter": (0.4, d / 2 - 1.5, 0), "behind_counter": (0.4, d / 2 - 0.3, 0),
                  "mirror": (-w / 2 + 0.9, -0.5, -90), "shelf": (-1.6, d / 2 - 0.9, 180), "entrance": (w / 2 - 0.5, -1.8, 90),
                  "left": (-1.0, -1.0, 15), "right": (1.0, -1.0, -15), "front": (0, -1.6, 0)},
        "surfaces": {"counter": (0.0, d / 2 - 0.8, 0.86), "floor": (0.4, -1.0, 0)},
        "seats": {}, "props": pr,
        "camera": {"wide": (0.2, -3.8, 1.6), "target": (0, 0.5, 1.0)},
    }


def cafe(coll, opts):
    w, d, h = 6.0, 5.0, 3.0
    _room(coll, w, d, h, opts.get("wall", "#C46A3C"), "#6E4A30", "planks")
    pr = {}
    pr["counter"] = _place(P.counter("counter", "#F1E6D2", "#6E4A30", coll=coll), -1.2, d / 2 - 0.8)
    pr["table"] = _place(P.table("table", "#8A5A3A", coll=coll), 0.6, -0.2)
    _place(P.table("table2", "#8A5A3A", coll=coll), 2.0, 1.0)
    for i, (x, y) in enumerate(((0.05, -0.2), (1.15, -0.2), (1.45, 1.0), (2.55, 1.0))):
        _place(P.stool(f"stool{i}", coll=coll), x, y)
    _place(P.mug("mug", coll=coll), 0.6, -0.2, 0.57)
    pr["menu"] = _place(P.poster("menu", (opts.get("screens") or {}).get("poster"), "#1F1F27", 1.2, 0.8, coll=coll), -1.2, d / 2 - 0.01, 2.1)
    pr["window"] = _place(P.window("window", 1.6, 1.3, coll=coll), 1.6, d / 2 - 0.02, 1.6)
    _place(P.plant("plant", coll=coll, size=1.3, seed=7), w / 2 - 0.4, d / 2 - 0.4)
    rnd = random.Random(opts.get("seed", 6))
    box("espresso", (0.5, 0.4, 0.42), (-1.7, d / 2 - 0.85, 1.07), None, mat=toon("#B0B0B8", metallic=0.7, rough=0.25), bevel=0.02, outline=0.004, coll=coll)
    for k in range(2):
        cylinder(f"grp{k}", 0.04, 0.08, (-1.82 + k * 0.24, d / 2 - 1.07, 0.98), "#2A2A33", outline=0, coll=coll)
    box("pastry_case", (0.9, 0.5, 0.35), (-0.6, d / 2 - 0.85, 1.04), None, mat=toon("#DDEFF5", rough=0.05, name="glass_case"), bevel=0.01, outline=0.003, coll=coll)
    for k in range(5):
        sphere(f"pastry{k}", 0.06, (-0.95 + k * 0.17, d / 2 - 0.85, 0.93), (1.3, 1, 0.6), rnd.choice(["#D9A05B", "#B5562E", "#F1D7A8"]), outline=0.003, coll=coll)
    box("chalkboard", (1.0, 0.04, 0.7), (-2.4, d / 2 - 0.02, 1.9), "#1F2622", bevel=0.01, outline=0, coll=coll)
    for k in range(5):
        plane(f"chalk{k}", rnd.uniform(0.4, 0.8), 0.03, (-2.4, d / 2 - 0.05, 2.1 - k * 0.11), (math.pi / 2, 0, 0), mat=toon("#EDEDEF", emission=0.4, name="chalk"), coll=coll)
    for k in range(3):
        x = -0.4 + k * 0.9
        cylinder(f"hangcord{k}", 0.004, 0.6, (x, 0.9, h - 0.3), "#2A2A33", outline=0, coll=coll)
        cylinder(f"hangpot{k}", 0.1, 0.14, (x, 0.9, h - 0.66), "#C9673F", outline=0, coll=coll)
        for j in range(5):
            sphere(f"vine{k}{j}", 0.05, (x + rnd.uniform(-0.12, 0.12), 0.9 + rnd.uniform(-0.1, 0.1), h - 0.72 - j * 0.09), (1, 1, 1.4), None, mat=toon("#4E8B3A", rough=0.6), outline=0, coll=coll)
    for k in range(4):
        box(f"frame{k}", (0.42, 0.03, 0.55), (-w / 2 + 0.02, -1.4 + k * 0.7, 1.7), "#2A1E16", bevel=0.005, outline=0, coll=coll, rot=(0, 0, math.pi / 2))
        plane(f"print{k}", 0.34, 0.46, (-w / 2 + 0.04, -1.4 + k * 0.7, 1.7), (math.pi / 2, 0, math.pi / 2), mat=toon(rnd.choice(["#81B29A", "#E0A33A", "#6E8DB5", "#F4F1EA"]), name=f"print_mat{k}"), coll=coll)
    for k, (x, y, yaw) in enumerate(((1.45, 1.0, 90), (2.55, 1.0, -90))):
        person(coll, f"patron{k}", x, y, yaw=yaw, seated=True, seed=60 + k)
        bpy.data.objects[f"patron{k}"].location.z = 0.28
    for i in range(3):
        cylinder(f"pend{i}", 0.1, 0.18, (-1.5 + i * 1.5, 0.0, h - 0.6), None, mat=toon("#FFE7B0", emission=2.2, name="pendant"), r2=0.18, outline=0, coll=coll)
    _interior_light((45, 0, 165), tod=opts.get("timeOfDay", "golden"))
    return {
        "marks": {"center": (0, -0.9, 0), "counter": (-1.2, d / 2 - 1.5, 0), "table": (0.6, -0.9, 0), "window": (1.6, d / 2 - 1.0, 180),
                  "entrance": (w / 2 - 0.5, -1.8, 90), "left": (-1.0, -1.0, 15), "right": (1.0, -1.0, -15), "front": (0, -1.6, 0)},
        "surfaces": {"table": (0.7, -0.25, 0.57), "counter": (-1.0, d / 2 - 0.8, 0.86), "floor": (0.3, -1.0, 0)},
        "seats": {"stool": (0.05, -0.2, 90), "stool2": (1.15, -0.2, -90)},
        "props": pr,
        "camera": {"wide": (0.3, -3.8, 1.6), "target": (0, 0.4, 0.9)},
    }


def office(coll, opts):
    w, d, h = 6.0, 5.0, 2.9
    _room(coll, w, d, h, opts.get("wall", "#E8D7BF"), "#8A8A95", "tiles")
    sc = _screens(opts)
    pr = {}
    for i, x in enumerate((-1.6, 0.4)):
        _place(P.desk(f"desk{i}", "#D9C7A0", coll=coll), x, d / 2 - 0.6)
        _place(P.monitor(f"monitor{i}", sc.get("monitor") if i == 0 else None, coll=coll), x - 0.15, d / 2 - 0.55, 0.62)
        _place(P.keyboard(f"kb{i}", coll=coll), x - 0.2, d / 2 - 0.8, 0.62)
        _place(P.office_chair(f"chair{i}", coll=coll), x - 0.1, d / 2 - 1.3, 0, 180)
    pr["desk"] = bpy.data.objects["desk0"]
    pr["chair"] = bpy.data.objects["chair0"]
    pr["whiteboard"] = box("whiteboard", (1.8, 0.04, 1.0), (w / 2 - 0.03, 0, 1.5), "#FAFAF7", bevel=0.01, outline=0, coll=coll)
    pr["whiteboard"].rotation_euler = (0, 0, math.pi / 2)
    if opts.get("logo"):
        pr["sign"] = _place(P.logo_sign("office_logo", opts["logo"], 1.2, 0.4, coll=coll), -0.6, d / 2 - 0.02, 2.0)
    _place(P.plant("plant", coll=coll, size=1.4, seed=9), -w / 2 + 0.4, d / 2 - 0.4)
    _place(P.window("window", 1.4, 1.2, coll=coll), -w / 2 + 0.02, 0.0, 1.5, 90)
    _interior_light((50, 0, -120), energy=2.4, tod="day")
    return {
        "marks": {"center": (0, -0.8, 0), "desk": (-1.7, d / 2 - 1.4, 180), "whiteboard": (w / 2 - 0.9, 0, 90), "left": (-1.0, -1.0, 15),
                  "right": (1.0, -1.0, -15), "entrance": (w / 2 - 0.5, -1.8, 90), "front": (0, -1.6, 0)},
        "surfaces": {"desk": (-1.3, d / 2 - 0.7, 0.62), "floor": (0.3, -1.0, 0)},
        "seats": {"chair": (-1.7, d / 2 - 1.3, 180)},
        "props": pr,
        "camera": {"wide": (0.3, -3.8, 1.6), "target": (0, 0.6, 0.9)},
    }


def studio(coll, opts):
    """Seamless coloured cyclorama: hooks, reveals, end cards."""
    n9 = opts.get("rack") == "number_nine_tribal"
    uc = opts.get("rack") == "undercover_68"
    color = opts.get("color", "#4B5236" if n9 else "#5A1A1C" if uc else "#FF8A4C")  # olive drab for camo, oxblood for the red yarn
    bm_floor = plane("cyc_floor", 30, 12, (0, 3, 0), mat=toon(color, pattern="paint", contrast=0.12), coll=coll)
    # curved backdrop: a quarter cylinder joining floor and wall
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=3.0, depth=30, location=(0, 6, 3.0), rotation=(0, math.pi / 2, 0))
    cyl = bpy.context.active_object
    cyl.name = "cyc_curve"
    for c in cyl.users_collection:
        c.objects.unlink(cyl)
    coll.objects.link(cyl)
    cyl.data.materials.append(toon(color, pattern="paint", contrast=0.12))
    for p in cyl.data.polygons:
        p.use_smooth = True
    plane("cyc_wall", 30, 12, (0, 9, 6), (math.pi / 2, 0, 0), mat=toon(color, pattern="paint", contrast=0.12), coll=coll)
    rnd = random.Random(opts.get("seed", 5))
    for i in range(10):
        sphere(f"blob{i}", rnd.uniform(0.08, 0.25), (rnd.uniform(-3, 3), rnd.uniform(2, 5), rnd.uniform(0.5, 3.5)), (1, 1, 1), rnd.choice(["#C9B88F", "#141416", "#6B4A28", "#E8E4DA"] if n9 else ["#C8211E", "#2F6FC0", "#E2B422", "#C9CCD2"] if uc else ["#FFD23F", "#F4F1EA", "#2B3A67", "#E2552B"]), outline=0.006, coll=coll)
    pr = {}
    board = _logo_board(coll, "studio_logo", opts, 1.4, 0.5, (0, 2.6, 2.2))
    if board:
        pr["sign"] = board
    # photo-shoot gear framing the backdrop: softboxes on stands, a C-stand flag, apple boxes, a camera on sticks
    for sx in (1, -1):
        x = sx * 2.4
        cylinder(f"sb_stand{sx}", 0.015, 1.9, (x, 0.6, 0.95), "#2A2A33", outline=0, coll=coll)
        for k in range(3):
            leg = cylinder(f"sb_leg{sx}{k}", 0.01, 0.5, (x + 0.18 * math.sin(k * 2.09), 0.6 + 0.18 * math.cos(k * 2.09), 0.2), "#2A2A33", outline=0, coll=coll)
            leg.rotation_euler = (0.5 * math.cos(k * 2.09), -0.5 * math.sin(k * 2.09), 0)
        sb = box(f"softbox{sx}", (0.75, 0.35, 0.95), (x, 0.6, 2.0), "#141418", bevel=0.02, outline=0.004, coll=coll)
        sb.rotation_euler = (0, 0, math.radians(sx * 30))
        face = plane(f"sb_face{sx}", 0.7, 0.9, (x - sx * 0.09, 0.44, 2.0), (math.pi / 2, 0, math.radians(sx * 30)), mat=toon("#FFFFFF", emission=3.5, name="softbox_face"), coll=coll)
    for k in range(3):
        box(f"applebox{k}", (0.5, 0.3, 0.2), (-1.6 + k * 0.05, 1.6, 0.1 + k * 0.2), None, mat=toon("#C9A06B", pattern="wood"), bevel=0.005, outline=0.003, coll=coll)
    cylinder("cstand", 0.012, 2.2, (1.7, 1.8, 1.1), "#B0B0B8", outline=0, coll=coll)
    box("flag", (0.6, 0.02, 0.45), (1.45, 1.8, 2.1), "#0E0E10", bevel=0, outline=0, coll=coll)
    _place(P.camera_tripod("studio_cam", coll=coll), -1.4, -2.0, 0, 200)
    lights(sky="#DDE3CC" if n9 else "#FFE2C4", ambient=0.5, sun_color="#FFF1DE", sun_energy=2.6, sun_angle=(50, 0, 25), fill=True)
    area_light("key", (-2.5, -3, 3.5), energy=500, size=3, color="#FFE8D0", rot=(math.radians(55), 0, math.radians(-35)))
    return {
        "marks": {"center": (0, 0, 0), "left": (-0.8, 0, 15), "right": (0.8, 0, -15), "front": (0, -0.8, 0), "entrance": (-3.5, 0, -90), "back": (0, 1.2, 0)},
        "surfaces": {"floor": (0.4, -0.3, 0)}, "seats": {}, "props": pr,
        "camera": {"wide": (0, -3.6, 1.4), "target": (0, 0.5, 0.9)},
    }


# ------------------------------------------------------------------------- shared dressing

SKIN = ["#8D5524", "#C68642", "#E0AC69", "#F1C27D", "#FFDBAC", "#5C3A21", "#A0522D"]
HAIR = ["#1A1410", "#2B1D14", "#4A3020", "#B5894B", "#0E0E10", "#6B4226"]


def person(coll, name, x, y, yaw=0.0, seated=False, seed=0, top=None, prop=None, scale=1.0, outfit=None, top_print=None, leg_print=None):
    """Cheap toon background figure (audience, crowd, photographers): never rigged, never speaks."""
    rnd = random.Random(seed)
    skin = rnd.choice(SKIN)
    top = top or rnd.choice(["#141418", "#1E1E24", "#2B2B33", "#3A3A44", "#F1E6D2", "#5A3626", "#2B3A67", "#7B2C3A"])
    legs = rnd.choice(["#141418", "#1E1E24", "#24252C", "#2E4A7A"])
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    hip = 0.47 if seated else 0.84
    torso_r = 0.22 if outfit == "puffer" else 0.15
    tmat = toon(top, rough=0.12, name=f"gloss_{top}") if outfit == "puffer" else None
    if outfit:
        legs = "#141418"
    if top_print:
        tmat = toon(top, pattern="img:" + top_print, rough=0.8, scale=1.6, name=f"print_{top_print}_p")
    lmat = toon(legs, pattern="img:" + leg_print, rough=0.75, scale=1.6, name=f"print_{leg_print}_p") if leg_print else None
    parts = [capsule(f"{name}_torso", torso_r, 0.34, (0, 0, hip + 0.5), None if tmat else top, mat=tmat, outline=0.006, coll=coll, r2=torso_r * 0.9),
             sphere(f"{name}_head", 0.125, (0, 0, hip + 0.72), (1, 1, 1.05), skin, outline=0.006, coll=coll),
             sphere(f"{name}_hair", 0.132, (0, 0.012, hip + 0.75), (1, 1, 0.9), rnd.choice(HAIR), outline=0, coll=coll, cut_below=-0.1)]
    for sx in (1, -1):
        parts.append(capsule(f"{name}_arm{sx}", 0.045, 0.4, (sx * 0.19, 0, hip + 0.45), None if top_print else top, mat=tmat if top_print else None, rot=(0, -sx * 0.12, 0) if not prop else (-2.0, -sx * 0.25, 0), outline=0.005, coll=coll))
        if seated:
            parts.append(capsule(f"{name}_thigh{sx}", 0.065, 0.34, (sx * 0.08, 0.05, hip + 0.02), legs, rot=(-math.pi / 2, 0, 0), outline=0.005, coll=coll))
            parts.append(capsule(f"{name}_shin{sx}", 0.055, 0.36, (sx * 0.08, -0.33, hip + 0.02), legs, outline=0.005, coll=coll))
        else:
            parts.append(capsule(f"{name}_leg{sx}", 0.065, 0.72, (sx * 0.085, 0, hip), None if lmat else legs, mat=lmat, outline=0.005, coll=coll, r2=0.055))
            parts.append(box(f"{name}_shoe{sx}", (0.09, 0.17, 0.06), (sx * 0.085, -0.03, 0.03), "#111114", bevel=0.02, outline=0.004, coll=coll))
            if outfit:  # black canvas high-tops on white soles
                parts.append(box(f"{name}_sole{sx}", (0.095, 0.18, 0.022), (sx * 0.085, -0.03, 0.011), "#F2EFE6", bevel=0.008, outline=0.003, coll=coll))
    if outfit == "puffer":
        for k in range(3):
            q = torus(f"{name}_quilt{k}", torso_r * 1.0, 0.008, (0, 0, hip + 0.3 + k * 0.12), "#050506", coll=coll, outline=0)
            parts.append(q)
        parts.append(cylinder(f"{name}_collar", 0.1, 0.1, (0, 0, hip + 0.6), None, mat=tmat, outline=0.004, coll=coll))
    if prop == "camera":
        parts.append(box(f"{name}_cam", (0.15, 0.1, 0.1), (0, -0.3, hip + 0.68), "#111114", bevel=0.01, outline=0.004, coll=coll))
        parts.append(cylinder(f"{name}_lens", 0.04, 0.12, (0, -0.4, hip + 0.68), "#2A2A33", rot=(math.pi / 2, 0, 0), outline=0, coll=coll))
        parts.append(sphere(f"{name}_flash", 0.035, (0.05, -0.33, hip + 0.76), (1, 0.4, 0.7), None, mat=toon("#FFFFFF", emission=6.0, name="flashbulb"), outline=0, coll=coll))
    elif prop == "phone_up":
        parts.append(box(f"{name}_phone", (0.07, 0.01, 0.13), (0.12, -0.32, hip + 0.9), None, mat=toon("#CFE7F5", emission=1.6, name="crowdphone"), bevel=0.004, outline=0, coll=coll))
    for o in parts:
        o.parent = root
    root.location = (x, y, 0)
    root.rotation_euler = (0, 0, math.radians(yaw))
    root.scale = (scale, scale, scale)
    return root


def _spot(coll, name, loc, target, energy=900, color=(1, 1, 1), size_deg=28, blend=0.4):
    lt = bpy.data.lights.new(name, "SPOT")
    lt.energy = energy
    lt.color = color
    lt.spot_size = math.radians(size_deg)
    lt.spot_blend = blend
    lo = bpy.data.objects.new(name, lt)
    coll.objects.link(lo)
    lo.location = loc
    d = (Vector(target) - Vector(loc))
    lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return lo


def _logo_board(coll, name, opts, width, height, loc, yaw=0.0, backing="#0E0E10"):
    """The scene's signage (sign_light on a dark board), else the brand logo when the video is branded."""
    img = opts.get("sign_light")
    if img:
        return _place(P.logo_sign(name, img, width, height, backing=backing, coll=coll, glow=True), loc[0], loc[1], loc[2], yaw)
    if opts.get("logo"):
        return _place(P.logo_sign(name, opts["logo"], width, height, coll=coll), loc[0], loc[1], loc[2], yaw)
    return None


# ------------------------------------------------------------------------- fashion sets

def runway(coll, opts):
    """Fashion-show venue: black box, glossy white catwalk, packed front rows, photographer pit, truss, logo wall."""
    rnd = random.Random(opts.get("seed", 11))
    w, d, h = 12.0, 14.0, 7.0
    venue = toon("#0D0D10", pattern="concrete", scale=0.6, rough=0.7)
    plane("floor", w + 10, d + 10, (0, 0, 0), mat=venue, coll=coll)
    plane("back_wall", w + 10, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=toon("#08080A", rough=0.9), coll=coll)
    for sx in (1, -1):
        plane(f"side_wall{sx}", d + 10, h, (sx * (w / 2 + 2), 0, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=toon("#0A0A0C", rough=0.9), coll=coll)
    # catwalk: glossy white strip flush with the floor, light strips along both edges
    L = d - 1.0
    plane("catwalk", 1.8, L, (0, 0.5, 0.004), mat=toon("#EDEDEF", rough=0.12, name="catwalk_gloss"), coll=coll)
    for sx in (1, -1):
        box(f"edge_led{sx}", (0.04, L, 0.02), (sx * 0.92, 0.5, 0.01), None, mat=toon("#FFFFFF", emission=4.0, name="led_strip"), bevel=0, outline=0, coll=coll)
    # backdrop: tall light panel with the logo, the exit opening below it
    box("backdrop", (6.0, 0.15, 4.6), (0, d / 2 - 0.3, 2.3 + 0.9), None, mat=toon("#E9E9EC", emission=0.9, name="backdrop_glow"), bevel=0, outline=0, coll=coll)
    box("exit", (1.6, 0.2, 2.4), (0, d / 2 - 0.35, 1.2), "#050506", bevel=0, outline=0, coll=coll)
    pr = {}
    img = opts.get("sign_dark")
    if img:
        # repeated across the backdrop so one is always clear of the speaker's head
        for i, x in enumerate((-2.0, 0.0, 2.0)):
            o = P.image_panel(f"backdrop_logo{i}", img, width=1.75, height=0.6, loc=(x, d / 2 - 0.4, 4.6 if i == 1 else 3.3), emission=0.0, coll=coll)
        pr["sign"] = bpy.data.objects["backdrop_logo1"]
    elif opts.get("logo"):
        pr["sign"] = _place(P.logo_sign("backdrop_logo", opts["logo"], 2.4, 0.9, coll=coll), 0, d / 2 - 0.4, 4.4)
    # front rows: two rows of benches each side, packed with guests
    k = 0
    for sx in (1, -1):
        for row in range(2):
            x = sx * (1.55 + row * 0.75)
            box(f"bench{sx}{row}", (0.45, L - 2.0, 0.42 + row * 0.25), (x, 0.0, (0.42 + row * 0.25) / 2), "#1A1A1F", bevel=0.01, outline=0, coll=coll)
            y = -L / 2 + 1.6
            while y < L / 2 - 1.8:
                person(coll, f"guest{k}", x, y, yaw=-sx * 90, seated=True, seed=rnd.randint(0, 9999))
                bpy.data.objects[f"guest{k}"].location.z = row * 0.25
                y += rnd.uniform(0.55, 0.75)
                k += 1
    # photographer pit at the camera end
    for i in range(8):  # two clusters either side of the catwalk end, centre left clear for the camera
        sx = 1 if i % 2 else -1
        x = sx * (1.25 + (i // 2) * 0.42) + rnd.uniform(-0.06, 0.06)
        person(coll, f"photog{i}", x, -L / 2 + 0.2 - (i // 2 % 2) * 0.4, yaw=180 + sx * 25, seed=500 + i, prop="camera", top="#141418")
    if opts.get("rack") == "number_nine_tribal":
        _runway_show(coll, rnd, L, looks=N9_LOOKS)
    elif opts.get("rack") == "virginia_creeper" or opts.get("show"):
        _runway_show(coll, rnd, L)
    # lighting truss over the catwalk with spots raking it
    for sx in (1, -1):
        box(f"truss{sx}", (0.18, L, 0.18), (sx * 1.2, 0.5, h - 1.6), "#2A2A33", bevel=0.01, outline=0, coll=coll)
    for i in range(5):
        y = -L / 2 + 1.5 + i * (L - 3) / 4
        for sx in (1, -1):
            cylinder(f"can{i}{sx}", 0.09, 0.25, (sx * 1.2, y, h - 1.8), "#111114", outline=0, coll=coll)
            _spot(coll, f"spot{i}{sx}", (sx * 1.2, y, h - 1.9), (0, y + 0.6, 0.9), energy=700, size_deg=30)
    lights(sky="#0B0B10", ambient=0.12, sun_color="#E6ECFF", sun_energy=0.6, sun_angle=(60, 0, 20), fill=False)
    area_light("front_wash", (0, -L / 2 - 3.0, 3.2), energy=900, size=5, color="#F4F6FF", rot=(math.radians(68), 0, 0))
    return {
        "marks": {"center": (0, -0.5, 0), "runway_start": (0, L / 2 - 0.6, 0), "runway_mid": (0, 1.0, 0), "runway_end": (0, -L / 2 + 1.2, 0),
                  "back": (0, 2.5, 0), "front": (0, -2.2, 0), "left": (-0.55, 0.4, 10), "right": (0.55, 0.4, -10),
                  "entrance": (0, L / 2 - 0.2, 0), "exit": (0, L / 2 - 0.2, 180)},
        "surfaces": {"floor": (0.4, -1.0, 0)}, "seats": {}, "props": pr,
        "camera": {"wide": (0, -L / 2 - 1.5, 1.7), "target": (0, 1.0, 1.1)},
    }


def _n9(img):
    return P._logo_img(img)


# AW04 tribal heart camo looks: (outfit, top colour, top print, leg print)
N9_LOOKS = [("plain", "#151517", "n9-tribal-black", None), ("plain", "#C9B88F", "n9-tribal-tan", "n9-tribal-tan"),
            ("plain", "#151517", None, "n9-tribal-black"), ("plain", "#151517", "n9-tribal-grey", "n9-tribal-black"),
            ("plain", "#C9B88F", "n9-tribal-tan", None), ("plain", "#3A4030", "n9-tribal-green", "n9-tribal-tan")]


def _runway_show(coll, rnd, L, looks=None):
    """A live show: models walk out and back in two lanes, flashes pop, phones are up."""
    looks = looks or [("puffer", "#0E0E11"), (None, "#6E2230"), ("puffer", "#0E0E11"), (None, "#7A2238"), (None, "#8C7F55"), ("puffer", "#1A1A1D")]
    top_y, turn_y = L / 2 - 0.4, 2.6  # models stay upstage so the host can own the front of the catwalk
    cycle = 300
    for i, look in enumerate(looks):
        out, col = look[0], look[1]
        tp, lp = (look[2], look[3]) if len(look) > 2 else (None, None)
        m = person(coll, f"runway_model{i}", 0, top_y, yaw=0, seed=3000 + i, top=col, outfit=out or "plain",
                   top_print=_n9(tp) if tp else None, leg_print=_n9(lp) if lp else None)
        off = i * cycle // len(looks)
        for f, y, x, yaw in ((0, top_y, -0.32, 0), (cycle * 0.45, turn_y, -0.32, 0), (cycle * 0.5, turn_y, 0.32, 180), (cycle * 0.95, top_y, 0.32, 180), (cycle, top_y, -0.32, 0)):
            fr = f - off
            m.location = (x, y, 0)
            m.rotation_euler = (0, 0, math.radians(yaw))
            m.keyframe_insert("location", frame=fr)
            m.keyframe_insert("rotation_euler", frame=fr)
        act = m.animation_data.action
        try:
            curves = list(act.fcurves)
        except Exception:
            curves = [fc for layer in act.layers for strip in layer.strips for bag in getattr(strip, "channelbags", []) for fc in bag.fcurves]
        for fc in curves:
            fc.modifiers.new("CYCLES")
    # camera flashes: point lights flickering at random moments in the photographer pit
    for i in range(10):
        lt = bpy.data.lights.new(f"flash{i}", "POINT")
        lt.color = (0.95, 0.97, 1.0)
        lt.shadow_soft_size = 0.05
        lo = bpy.data.objects.new(f"flash{i}", lt)
        coll.objects.link(lo)
        sx = 1 if i % 2 else -1
        lo.location = (sx * (1.2 + (i // 2) * 0.4), -L / 2 + 0.1, 1.55)
        f = rnd.randint(0, 20)
        while f < 1200:
            lt.energy = 0
            lt.keyframe_insert("energy", frame=f)
            lt.energy = 1500
            lt.keyframe_insert("energy", frame=f + 1)
            lt.energy = 0
            lt.keyframe_insert("energy", frame=f + 3)
            f += rnd.randint(18, 70)
    # front row: some guests film on their phones
    for o in list(coll.objects):
        if o.name.startswith("guest") and o.type == "EMPTY" and rnd.random() < 0.3:
            ph = box(f"{o.name}_phone", (0.07, 0.01, 0.13), (0.1, -0.28, 0.47 + 0.85), None, mat=toon("#CFE7F5", emission=1.6, name="crowdphone"), bevel=0.004, outline=0, coll=coll)
            ph.parent = o


def gig(coll, opts):
    """Packed indie-rock club: low stage with amps, drums, mic stands and a band, coloured lights, crowd, flyers."""
    rnd = random.Random(opts.get("seed", 21))
    w, d, h = 9.0, 8.0, 4.0
    _room(coll, w, d, h, "#17151A", "#201C1E", "planks", trim="#0E0E10")
    pr = {}
    sy = d / 2 - 1.4
    box("stage", (w - 1.0, 2.6, 0.6), (0, sy, 0.3), None, mat=toon("#1A1714", pattern="planks"), bevel=0.01, outline=0, coll=coll)
    box("stage_lip", (w - 1.0, 0.06, 0.6), (0, sy - 1.3, 0.3), "#0B0B0C", bevel=0, outline=0, coll=coll)
    # amps and cabs
    for i, x in enumerate((-2.6, -1.9, 1.9, 2.6)):
        box(f"cab{i}", (0.65, 0.4, 0.75 + (i % 2) * 0.4), (x, sy + 0.8, 0.6 + (0.75 + (i % 2) * 0.4) / 2), "#121214", bevel=0.01, outline=0.004, coll=coll)
        plane(f"grille{i}", 0.55, 0.6, (x, sy + 0.59, 1.0 + (i % 2) * 0.2), (math.pi / 2, 0, 0), mat=toon("#2A2A30", pattern="canvas", scale=3), coll=coll)
        box(f"amphead{i}", (0.6, 0.3, 0.2), (x, sy + 0.8, 0.6 + 0.75 + (i % 2) * 0.4 + 0.1), "#0E0E10", bevel=0.01, outline=0.003, coll=coll)
    # drum kit on a riser
    box("riser", (1.8, 1.2, 0.25), (0, sy + 0.6, 0.725), "#141416", bevel=0.01, outline=0, coll=coll)
    cylinder("kick", 0.28, 0.4, (0, sy + 0.35, 1.13), "#F1E6D2", rot=(math.pi / 2, 0, 0), outline=0.004, coll=coll)
    for i, (x, z, r) in enumerate(((-0.45, 1.25, 0.16), (0.45, 1.25, 0.16), (-0.2, 1.45, 0.12), (0.25, 1.45, 0.12))):
        cylinder(f"drum{i}", r, 0.16, (x, sy + 0.45, z), "#7B2C3A", outline=0.003, coll=coll)
    for i, x in enumerate((-0.75, 0.75)):
        cylinder(f"cymstand{i}", 0.01, 1.1, (x, sy + 0.5, 1.4), "#B0B0B8", outline=0, coll=coll)
        cylinder(f"cym{i}", 0.22, 0.008, (x, sy + 0.5, 1.95), None, mat=toon("#C9A24A", metallic=0.8, rough=0.3, name="cymbal"), outline=0, coll=coll)
    # band: three figures in leather jackets and skinny black jeans, one on drums
    for i, (x, y) in enumerate(((-1.4, sy - 0.3), (1.3, sy - 0.2), (0, sy + 0.9))):
        b = person(coll, f"band{i}", x, y, yaw=0, seed=900 + i, top="#141418")
        b.location.z = 0.6 if i < 2 else 0.6
        if i < 2:
            cylinder(f"micstand{i}", 0.01, 1.5, (x, y - 0.35, 1.35), "#B0B0B8", outline=0, coll=coll)
            sphere(f"mic{i}", 0.03, (x, y - 0.32, 2.1), (1, 1.3, 1), "#2A2A33", outline=0, coll=coll)
            gtr = box(f"guitar{i}", (0.34, 0.06, 0.24), (x + 0.05, y - 0.2, 1.45), "#C94F3D" if i == 0 else "#F1E6D2", bevel=0.05, outline=0.004, coll=coll)
            gtr.rotation_euler = (0, 0.5, 0)
            neck = box(f"gneck{i}", (0.42, 0.03, 0.04), (x + 0.32, y - 0.2, 1.62), "#3A2A1E", bevel=0.005, outline=0, coll=coll)
            neck.rotation_euler = (0, 0.5, 0)
    # coloured stage lights and haze glow
    for i, (x, c) in enumerate(((-2.8, (1.0, 0.25, 0.35)), (-0.9, (0.35, 0.45, 1.0)), (0.9, (1.0, 0.6, 0.2)), (2.8, (0.6, 0.3, 1.0)))):
        cylinder(f"par{i}", 0.12, 0.28, (x, sy - 0.8, h - 0.4), "#111114", outline=0, coll=coll)
        _spot(coll, f"stagespot{i}", (x, sy - 0.8, h - 0.5), (x * 0.4, sy - 0.2, 0.9), energy=2600, color=c, size_deg=40)
    box("light_bar", (w - 1.4, 0.12, 0.12), (0, sy - 0.8, h - 0.25), "#1A1A1F", bevel=0.005, outline=0, coll=coll)
    # flyers and posters on the walls, a bar along the left wall
    for i in range(10):
        x = -w / 2 + 0.02
        y = -2.6 + i * 0.5 + rnd.uniform(-0.1, 0.1)
        pp = plane(f"flyer{i}", 0.34, 0.48, (x, y, 1.6 + rnd.uniform(-0.3, 0.4)), (math.pi / 2, rnd.uniform(-0.08, 0.08), math.pi / 2),
                   mat=toon(rnd.choice(["#E2552B", "#F2D06B", "#F4F1EA", "#6E8DB5", "#C94F3D", "#81B29A"]), name=f"flyer_mat{i % 6}"), coll=coll)
    box("bar", (0.6, 3.0, 1.05), (-w / 2 + 0.5, -1.6, 0.525), None, mat=toon("#3A2A1E", pattern="wood"), bevel=0.01, outline=0, coll=coll)
    for i in range(6):
        cylinder(f"bottle{i}", 0.03, 0.26, (-w / 2 + 0.2, -2.8 + i * 0.4, 1.5), rnd.choice(["#2F7D5B", "#8C2F39", "#C9A24A"]), outline=0, coll=coll)
    box("bar_shelf", (0.25, 3.0, 0.03), (-w / 2 + 0.2, -1.6, 1.36), "#2A1E16", bevel=0, outline=0, coll=coll)
    # crowd facing the stage, a few phones up
    k = 0
    for row in range(3):
        for i in range(9):
            x = -3.4 + i * 0.85 + rnd.uniform(-0.2, 0.2)
            y = sy - 1.9 - row * 0.8 + rnd.uniform(-0.15, 0.15)
            if abs(x) < 0.9 and row > 0:
                continue  # keep the middle lane open for the cast
            person(coll, f"fan{k}", x, y, yaw=180 + rnd.uniform(-15, 15), seed=1300 + k, prop="phone_up" if rnd.random() < 0.2 else None)
            k += 1
    for i, x in enumerate((-3.0, 3.0)):  # neon strips on the side walls
        box(f"neon{i}", (0.04, 5.0, 0.05), (x * 1.45, -0.5, 2.6), None, mat=toon(("#FF3D7F", "#3DD6FF")[i], emission=5.0, name=f"neon{i}"), bevel=0, outline=0, coll=coll)
    lights(sky="#1A1424", ambient=0.3, sun_color="#FFD8B0", sun_energy=0.6, sun_angle=(60, 0, 160), fill=False)
    area_light("fill", (0, -4.5, 2.6), energy=900, size=4, color="#FFC8E0", rot=(math.radians(70), 0, 0))
    area_light("stage_wash", (0, sy - 2.5, 3.6), energy=700, size=5, color="#FFB070", rot=(math.radians(35), 0, math.radians(180)))
    return {
        "marks": {"center": (0, -0.9, 0), "left": (-1.0, -1.0, 15), "right": (1.0, -1.0, -15), "front": (0, -1.8, 0),
                  "crowd": (0, sy - 2.2, 180), "bar": (-w / 2 + 1.3, -1.6, -90), "entrance": (w / 2 - 0.6, -2.6, 90)},
        "surfaces": {"bar": (-w / 2 + 0.6, -1.4, 1.06), "floor": (0.4, -1.4, 0)}, "seats": {}, "props": pr,
        "camera": {"wide": (0, -4.6, 1.7), "target": (0, 0.8, 1.2)},
    }


def boutique(coll, opts):
    """Luxury designer flagship: black lacquer walls, pale stone floor, long rails, plinths, track lights, logo wall."""
    w, d, h = 7.0, 6.0, 3.4
    _room(coll, w, d, h, "#0F0F12", "#D8D4CC", "tiles", trim="#0B0B0D")
    pr = {}
    # logo wall: the signage, lit, above a black console
    for i, x in enumerate((-1.7, 1.7)):
        board = _logo_board(coll, f"wall_logo{i}", opts, 1.9, 0.45, (x, d / 2 - 0.03, 2.2), backing="#0F0F12")
        if board:
            pr["sign"] = board
    box("console", (2.2, 0.45, 0.8), (0, d / 2 - 0.3, 0.4), "#121215", bevel=0.01, outline=0, coll=coll)
    # long wall rails, garments hung side-on
    for side, x in (("L", -w / 2 + 0.45), ("R", w / 2 - 0.45)):
        for j, y in enumerate((1.4, -0.2)):
            _place(P.clothes_rack(f"rail{side}{j}", coll=coll, seed=(31 if side == "L" else 37) + j,
                                  items={"virginia_creeper": P.RACK_VC, "number_nine_tribal": P.RACK_N9}.get(opts.get("rack"))), x, y, 0, 90)
        box(f"rail_light{side}", (0.06, 2.4, 0.03), (x + (0.25 if side == "L" else -0.25), 0.6, 2.2), None, mat=toon("#FFF6E8", emission=3.0, name="cove"), bevel=0, outline=0, coll=coll)
    pr["rack"] = bpy.data.objects["railL0"]
    # plinths with boots, a folded denim table, a leather bench
    for i, (x, y, ph) in enumerate(((-1.4, 1.2, 0.55), (-0.9, 1.6, 0.85), (1.2, 1.4, 0.7))):
        box(f"plinth{i}", (0.45, 0.45, ph), (x, y, ph / 2), "#F2F0EB", bevel=0.005, outline=0.003, coll=coll)
        if opts.get("rack") == "virginia_creeper":
            _place(P.hightops(f"plinth_shoes{i}", coll=coll), x, y, ph, 20 - i * 15)
        elif opts.get("rack") == "number_nine_tribal":
            _place(P.n9_slipons(f"plinth_shoes{i}", coll=coll), x, y, ph, 20 - i * 15)
        else:
            _place(P.chelsea_boots(f"plinth_boots{i}", coll=coll, label_light=opts.get("sign_light")), x, y, ph, 20 - i * 15)
    pr["table"] = _place(P.table("table", "#141417", coll=coll, w=1.4, d=0.7, h=0.75, round_top=False), 1.2, -0.2)
    for i in range(3):
        _place(P.jeans_folded(f"table_jeans{i}", coll=coll, label_dark=opts.get("sign_dark")), 0.75 + i * 0.45, -0.2, 0.77, (-6, 4, -2)[i])
    box("bench", (1.4, 0.45, 0.42), (-1.3, -1.2, 0.21), None, mat=toon("#1A1A1F", pattern="leather"), bevel=0.05, outline=0, coll=coll)
    pr["mirror"] = _place(P.mirror("mirror", coll=coll), w / 2 - 0.05, -1.4, 0, -90)
    # track lighting
    for row in (-0.6, 1.0):
        box(f"track{row}", (w - 1.0, 0.05, 0.04), (0, row, h - 0.05), "#1A1A1F", bevel=0, outline=0, coll=coll)
        for i in range(6):
            x = -2.6 + i * 1.05
            cylinder(f"tl{row}_{i}", 0.05, 0.14, (x, row, h - 0.15), "#E8E4DC", outline=0, coll=coll)
    for i, (x, y) in enumerate(((-1.4, 1.2), (-0.9, 1.6), (1.2, 1.4), (1.2, -0.2), (0, d / 2 - 0.4))):
        _spot(coll, f"accent{i}", (x, y - 0.6, h - 0.2), (x, y, 0.6), energy=260, color=(1.0, 0.93, 0.82), size_deg=32)
    _place(P.plant("plant", coll=coll, size=1.6, seed=13), w / 2 - 0.5, d / 2 - 0.5)
    _place(P.rug("rug", "#1A1A1F", "#2A2A30", coll=coll, w=2.6, d=1.8), 0, -0.6)
    _interior_light((50, 0, 165), warmth="#FFE8CC", energy=1.8, tod="day")
    return {
        "marks": {"center": (0, -0.8, 0), "rack": (-w / 2 + 1.2, 0.2, -70), "table": (1.2, -0.9, 0), "plinth": (-1.0, 0.6, 0),
                  "mirror": (w / 2 - 0.9, -1.4, 90), "bench": (-1.3, -1.6, 0), "left": (-1.0, -1.0, 15), "right": (1.0, -1.0, -15),
                  "front": (0, -1.6, 0), "entrance": (w / 2 - 0.6, -2.2, 90)},
        "surfaces": {"table": (1.2, -0.2, 0.77), "floor": (0.4, -1.0, 0)},
        "seats": {"bench": (-1.3, -1.2, 0)}, "props": pr,
        "camera": {"wide": (0.2, -4.2, 1.7), "target": (0, 0.6, 1.1)},
    }



def _print_mat(img, base="#2A2B30", k=1.0):
    path = P._logo_img(img)
    return toon(base, pattern="img:" + path + f"|{k}", rough=0.8, name=f"print_{img}_{k}") if path else toon(base, pattern="fleece")


def _folded(coll, name, mat, loc, yaw=0.0, n=1):
    """A neat stack of folded printed sweats/tees."""
    for j in range(n):
        o = box(f"{name}_{j}", (0.32, 0.26, 0.06), (loc[0], loc[1], loc[2] + 0.03 + j * 0.062), None, mat=mat, bevel=0.022, outline=0.003, coll=coll)
        o.rotation_euler = (0, 0, math.radians(yaw + (j % 2) * 3 - 1))


def archive_store(coll, opts):
    """Small archive boutique (after a real-shop look): whitewashed brick, a black built-in wall unit with
    warm-lit cubbies and tall hanging niches, a white display table on pale parquet, framed print, recessed spots."""
    rnd = random.Random(opts.get("seed", 41))
    uc = opts.get("rack") == "undercover_68"  # Undercover 68 yarn denim instead of Number Nine camo
    w, d, h = 6.4, 6.0, 3.2
    brick = toon("#E9E4DB", pattern="bricks", scale=1.2, rough=0.85)
    ext = 5.0
    D = d + ext
    yc = d / 2 - D / 2
    plane("floor", w, D, (0, yc, 0), mat=toon("#DCCBAE", pattern="planks", scale=1.6, rough=0.45), coll=coll)
    plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=brick, coll=coll)
    plane("wall_left", D, h, (-w / 2, yc, h / 2), (math.pi / 2, 0, math.pi / 2), mat=toon("#F2EFEA", pattern="paint", contrast=0.1), coll=coll)
    plane("wall_right", D, h, (w / 2, yc, h / 2), (math.pi / 2, 0, -math.pi / 2), mat=brick, coll=coll)
    plane("ceiling", w, D, (0, yc, h), (math.pi, 0, 0), mat=toon("#F4F2EE", pattern="plaster"), coll=coll)
    _LAST_ROOM.clear()
    _LAST_ROOM.update({"bounds": (-w / 2 + 0.25, w / 2 - 0.25, -d / 2 - 2.5, d / 2 - 0.4, h - 0.2)})
    box("crown", (w, 0.12, 0.1), (0, d / 2 - 0.06, h - 0.05), "#F4F2EE", bevel=0.01, outline=0, coll=coll)
    # ---- the black wall unit
    black = toon("#121214", rough=0.35, name="unit_black")
    glow = toon("#E8B878", emission=0.55, name="cubby_glow")
    UW, UH, UD = 4.6, 2.55, 0.5
    uy = d / 2 - UD / 2 - 0.02
    box("unit_back", (UW, 0.04, UH), (0, d / 2 - 0.04, UH / 2), None, mat=black, bevel=0, outline=0, coll=coll)
    box("unit_base", (UW, UD, 0.34), (0, uy, 0.17), None, mat=black, bevel=0.005, outline=0.003, coll=coll)
    for i in range(4):  # drawers with pulls
        x = -UW / 2 + (i + 0.5) * UW / 4
        box(f"drawer{i}", (UW / 4 - 0.04, 0.02, 0.26), (x, uy - UD / 2 - 0.005, 0.17), None, mat=black, bevel=0.004, outline=0.003, coll=coll)
        box(f"pull{i}", (0.18, 0.02, 0.015), (x, uy - UD / 2 - 0.02, 0.2), None, mat=toon("#B9BCC4", metallic=0.8, rough=0.3, name="pull_metal"), bevel=0.003, outline=0, coll=coll)
    cols = 5
    cw = UW / cols
    xs = [-UW / 2 + (i + 0.5) * cw for i in range(cols)]
    # verticals
    for i in range(cols + 1):
        box(f"unit_v{i}", (0.05, UD, UH - 0.34), (-UW / 2 + i * cw, uy, 0.34 + (UH - 0.34) / 2), None, mat=black, bevel=0.004, outline=0.003, coll=coll)
    box("unit_top", (UW + 0.06, UD + 0.02, 0.08), (0, uy, UH), None, mat=black, bevel=0.006, outline=0.003, coll=coll)
    # rows: lower cubbies (0.34-0.9), tall niche (0.9-2.0) in cols 1..3, upper cubbies (2.0-2.5); outer cols get shelves all the way
    shelves_outer = [0.34, 0.9, 1.45, 2.0, UH - 0.04]
    shelves_mid = [0.34, 0.9, 2.0, UH - 0.04]
    items = ["n9hoodie_black", "n9ls_grey", "n9cargo", "n9hoodie_tan", "n9ls_green"]
    for ci, x in enumerate(xs):
        zs = shelves_mid if ci in (1, 2, 3) else shelves_outer
        for zi, z in enumerate(zs[:-1]):
            top = zs[zi + 1]
            box(f"shelf{ci}_{zi}", (cw - 0.05, UD, 0.035), (x, uy, z), None, mat=black, bevel=0.003, outline=0, coll=coll)
            # warm backlight panel + top LED strip in every opening
            plane(f"backlight{ci}_{zi}", cw - 0.1, top - z - 0.06, (x, d / 2 - 0.065, (z + top) / 2), (math.pi / 2, 0, 0), mat=glow, coll=coll)
            box(f"led{ci}_{zi}", (cw - 0.1, 0.02, 0.012), (x, uy - UD / 2 + 0.05, top - 0.03), None, mat=toon("#FFE2B0", emission=2.0, name="led_warm"), bevel=0, outline=0, coll=coll)
            zz = z + 0.02
            tall = (top - z) > 0.8
            if tall:  # a hanging piece in each tall niche
                kind = items[ci % len(items)]
                rail = cylinder(f"rail{ci}", 0.01, cw - 0.12, (x, uy, top - 0.1), "#B9BCC4", rot=(0, math.pi / 2, 0), outline=0, coll=coll)
                if uc:  # two pairs of 68s per niche, every yarn colour but the red Dre wears
                    pair = (("blue", "navy"), ("yellow", "black"), ("orange", "silver"))[(ci - 1) % 3]
                    for j, colr in enumerate(pair):
                        g = P.uc68_jeans(f"niche{ci}_{j}", colr, coll=coll)
                        g["prop"] = False
                        g.scale = (0.9, 0.9, 0.9)
                        _place(g, x - 0.2 + j * 0.4, uy - 0.04 * j, top - 0.1 - g["hook_z"] * 0.9, 0)
                    continue
                if kind == "n9cargo":
                    g = P.n9_cargo(f"niche{ci}", coll=coll)
                elif kind.startswith("n9hoodie"):
                    g = P.n9_hoodie(f"niche{ci}", kind.split("_")[1], coll=coll)
                else:
                    g = P.n9_longsleeve(f"niche{ci}", kind.split("_")[1], coll=coll)
                g["prop"] = False
                g.scale = (0.92, 0.92, 0.92)
                _place(g, x, uy, top - 0.1 - g["hook_z"] * 0.92, 0)
                continue
            # small cubbies: folded camo, slip-ons, caps, a tote, boxes
            pick = (ci * 3 + zi) % 6
            if uc:  # folded indigo denim in three washes, yarn balls, boxes
                if pick in (0, 2, 4):
                    for j in range(3):
                        c = ("#2E4560", "#5B7491", "#8EA3B8")[(j + pick) % 3]
                        o = box(f"fold{ci}{zi}_{j}", (0.34, 0.26, 0.055), (x, uy - 0.02, zz + 0.03 + j * 0.057), None, mat=toon(c, pattern="denim", scale=1.6), bevel=0.02, outline=0.003, coll=coll)
                        o.rotation_euler = (0, 0, math.radians((j % 2) * 4 - 2))
                elif pick == 1:
                    for j, yc_ in enumerate(("#C8211E", "#2F6FC0", "#E2B422", "#1A1A1C", "#E07A1F", "#C9CCD2")):
                        _place(P.yarn_spool(f"spool{ci}{zi}{j}", yc_, coll=coll), x - 0.3 + (j % 3) * 0.3, uy - 0.08 + (j // 3) * 0.14, zz, j * 40)
                elif pick == 3:
                    _place(P.shoebox(f"box{ci}{zi}", "#141416", "#0E0E10", coll=coll), x, uy, zz, 0)
                    _place(P.shoebox(f"box{ci}{zi}b", "#141416", "#0E0E10", coll=coll), x, uy, zz + 0.13, 4)
                else:
                    fl = P.uc68_flat(f"cubby_flat{ci}{zi}", "red", coll=coll)
                    fl.scale = (0.5, 0.5, 0.5)
                    _place(fl, x, uy - 0.2, zz, 0)
                continue
            if pick == 0:
                _folded(coll, f"fold{ci}{zi}", _print_mat(["n9-tribal-black", "n9-tribal-tan", "n9-tribal-grey"][ci % 3], k=1.6), (x, uy - 0.02, zz), 0, n=2)
            elif pick == 1:
                _place(P.n9_slipons(f"cubby_shoes{ci}{zi}", coll=coll), x, uy - 0.03, zz, 15)
            elif pick == 2:
                for j in range(2):
                    c = sphere(f"cap{ci}{zi}{j}", 0.085, (x - 0.12 + j * 0.24, uy - 0.02, zz), (1, 1.1, 0.6), None, mat=_print_mat("n9-tribal-tan" if j else "n9-tribal-black", k=2.0), outline=0.003, coll=coll)
                    box(f"brim{ci}{zi}{j}", (0.13, 0.1, 0.012), (x - 0.12 + j * 0.24, uy - 0.13, zz + 0.01), "#151517", bevel=0.01, outline=0.002, coll=coll)
            elif pick == 3:
                _place(P.shoebox(f"box{ci}{zi}", "#141416", "#0E0E10", coll=coll), x, uy, zz, 0)
                _place(P.shoebox(f"box{ci}{zi}b", "#141416", "#0E0E10", coll=coll), x, uy, zz + 0.13, 4)
            elif pick == 4:
                _folded(coll, f"fold{ci}{zi}", _print_mat("n9-tribal-green", base="#4A5030", k=1.6), (x, uy - 0.02, zz), 0, n=3)
            else:
                _place(P.shopping_bag(f"tote{ci}{zi}", "#EDE9E0", coll=coll), x, uy - 0.02, zz, 0)
    # ---- framed print on the white wall + the logo on the brick above the unit
    pr = {}
    box("frame", (0.04, 0.9, 1.15), (-w / 2 + 0.03, 0.9, 1.7), "#141416", bevel=0.01, outline=0.004, coll=coll)
    if uc and P._logo_img("uc68-red-legs"):
        plane("frame_mat", 0.78, 1.02, (-w / 2 + 0.055, 0.9, 1.7), (math.pi / 2, 0, -math.pi / 2), mat=toon("#ECE9E2", rough=0.9), coll=coll)
        P.image_panel("frame_photo", P._logo_img("uc68-red"), height=0.92, loc=(-w / 2 + 0.06, 0.9, 1.7), rot=(math.pi / 2, 0, -math.pi / 2), emission=0.9, coll=coll)
    else:
        plane("frame_mat", 0.78, 1.02, (-w / 2 + 0.055, 0.9, 1.7), (math.pi / 2, 0, -math.pi / 2), mat=_print_mat("n9-tribal-black", k=1.0), coll=coll)
    img = opts.get("sign_dark")
    if img:
        o = P.image_panel("wall_logo", img, width=1.6, loc=(0, d / 2 - 0.02, UH + 0.32), emission=0.0, coll=coll)
        pr["sign"] = o
    # ---- white display table with folded camo and slip-ons, a woven basket
    tbl = toon("#F4F2EE", rough=0.4, name="table_white")
    box("disp_table", (1.5, 0.75, 0.78), (1.35, 0.4, 0.39), None, mat=tbl, bevel=0.01, outline=0.004, coll=coll)
    if uc:  # yarn balls and a loupe along the back edge; the front stays free for the jeans
        for j, yc_ in enumerate(("#C8211E", "#2F6FC0", "#E2B422")):
            _place(P.yarn_spool(f"tbl_spool{j}", yc_, coll=coll), 0.75 + j * 0.13, 0.68, 0.78, j * 50)
        lm = toon("#1A1A1C", rough=0.3, name="loupe_black")
        cylinder("loupe", 0.035, 0.05, (1.95, 0.66, 0.805), None, mat=lm, outline=0.002, coll=coll)
        cylinder("loupe_lens", 0.03, 0.004, (1.95, 0.66, 0.832), None, mat=toon("#CFE3F0", rough=0.05, name="lens_glass"), outline=0, coll=coll)
    else:
        _folded(coll, "tbl_fold_a", _print_mat("n9-tribal-black", k=1.6), (1.0, 0.4, 0.78), 8, n=3)
        _folded(coll, "tbl_fold_b", _print_mat("n9-tribal-tan", base="#C9B88F", k=1.6), (1.5, 0.45, 0.78), -6, n=2)
        _place(P.n9_slipons("tbl_shoes", coll=coll), 1.85, 0.35, 0.78, -25)
    cylinder("basket", 0.3, 0.32, (-1.9, 1.7, 0.16), None, mat=toon("#3B2E22", pattern="canvas", scale=2.5), r2=0.24, outline=0.004, coll=coll)
    for j in range(2):
        if uc:
            o = box(f"basket_denim{j}", (0.3, 0.22, 0.05), (-1.95 + j * 0.05, 1.7, 0.34 + j * 0.05), None, mat=toon(("#2E4560", "#5B7491")[j], pattern="denim", scale=1.6), bevel=0.02, outline=0.003, coll=coll)
            o.rotation_euler = (0.2, 0, 0.4 * j)
        else:
            sphere(f"basket_cap{j}", 0.1, (-1.95 + j * 0.12, 1.7, 0.36), (1, 1.1, 0.6), None, mat=_print_mat("n9-tribal-black", k=2.0), outline=0.003, coll=coll)
    _place(P.plant("plant", coll=coll, size=1.3, seed=17), w / 2 - 0.45, d / 2 - 0.45)
    # recessed downlights + accent spots on the unit
    for i in range(3):
        for j in range(2):
            cylinder(f"downlight{i}{j}", 0.07, 0.01, (-2 + i * 2, -0.6 + j * 1.8, h - 0.005), None, mat=toon("#FFFFFF", emission=6.0, name="downlight"), outline=0, coll=coll)
    for x in xs:
        _spot(coll, f"unit_spot{x:.1f}", (x, uy - 1.3, h - 0.1), (x, uy, 1.3), energy=220, color=(1.0, 0.92, 0.8), size_deg=34)
    _interior_light((55, 0, 160), warmth="#FFF0DC", energy=1.1, tod="day")
    return {
        "marks": {"center": (0, -0.9, 0), "rack": (0, 1.9, 0), "table": (1.35, -0.25, 0), "plinth": (0.6, -0.2, 0),
                  "left": (-1.0, -1.0, 15), "right": (1.0, -1.0, -15), "front": (0, -1.7, 0), "entrance": (-w / 2 + 0.6, -2.2, -90)},
        "surfaces": {"table": (1.35, 0.4, 0.78), "floor": (0.4, -1.0, 0)},
        "seats": {}, "props": pr,
        "camera": {"wide": (0.2, -4.4, 1.7), "target": (0, 0.8, 1.2)},
    }


def dark_runway(coll, opts):
    """An intimate, pitch-dark show space (mid-2000s Paris): a narrow pale concrete catwalk at floor level,
    guests packed shoulder to shoulder right along both edges, one hard white spot raking down the runway
    from high up stage-right, a faint beam in the haze, models walking out of the dark."""
    rnd = random.Random(opts.get("seed", 13))
    w, d, h = 12.0, 18.0, 8.0
    plane("floor", w + 10, d + 10, (0, 0, 0), mat=toon("#0A0A0C", rough=0.9), coll=coll)
    plane("back_wall", w + 10, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=toon("#050506", rough=1.0), coll=coll)
    for sx in (1, -1):
        plane(f"side_wall{sx}", d + 10, h, (sx * (w / 2 + 2), 0, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=toon("#060607", rough=1.0), coll=coll)
    L = d - 2.0
    cw = 1.5
    plane("catwalk", cw, L, (0, 0.5, 0.006), mat=toon("#5E5C59", pattern="concrete", scale=0.8, rough=0.6, name="catwalk_concrete"), coll=coll)
    for sx in (1, -1):
        box(f"edge{sx}", (0.03, L, 0.012), (sx * cw / 2, 0.5, 0.006), "#2A2A2C", bevel=0, outline=0, coll=coll)
    # guests: three tight rows each side, the first row's knees almost on the catwalk
    k = 0
    for sx in (1, -1):
        for row in range(3):
            x = sx * (cw / 2 + 0.45 + row * 0.62)
            bh = 0.42 + row * 0.28
            box(f"bench{sx}{row}", (0.5, L - 1.0, bh), (x, 0.3, bh / 2), "#0E0E10", bevel=0.01, outline=0, coll=coll)
            y = -L / 2 + 0.8
            while y < L / 2 - 1.2:
                person(coll, f"guest{k}", x, y, yaw=-sx * 90, seated=True, seed=rnd.randint(0, 9999),
                       top=rnd.choice(["#141418", "#1E1E24", "#2B2B33", "#3A3226", "#22262E", "#4A4038"]))
                bpy.data.objects[f"guest{k}"].location.z = row * 0.28
                y += rnd.uniform(0.46, 0.6)
                k += 1
    pr = {}
    img = opts.get("sign_light")
    if img:  # barely-there logo far upstage, lit only by spill
        pr["sign"] = P.image_panel("far_logo", img, width=1.4, loc=(0, d / 2 - 0.2, 3.2), emission=0.25, coll=coll)
    if opts.get("rack") == "number_nine_tribal":
        _runway_show(coll, rnd, L, looks=N9_LOOKS)
    # the one hard key light, high stage-right, raking down the catwalk toward the audience end
    key_at = (3.2, L / 2 - 1.0, h - 0.6)
    _spot(coll, "hard_key", key_at, (0, 0.5, 0.8), energy=2600, color=(0.96, 0.98, 1.0), size_deg=20, blend=0.15)
    # a second hard spot from the front-right picks out whoever is at the front of the catwalk
    _spot(coll, "hard_key2", (2.4, -L / 2 - 1.5, h - 1.5), (0, -2.6, 1.0), energy=1800, color=(0.96, 0.98, 1.0), size_deg=16, blend=0.3)
    lights(sky="#020203", ambient=0.04, sun_color="#AFC0FF", sun_energy=0.12, sun_angle=(60, 0, 20), fill=False)
    area_light("audience_spill", (0, -L / 2 - 2.5, 2.6), energy=420, size=4, color="#C8CCD8", rot=(math.radians(70), 0, 0))
    return {
        "marks": {"center": (0, -1.0, 0), "runway_start": (0, L / 2 - 0.8, 0), "runway_mid": (0, 1.2, 0), "runway_end": (0, -L / 2 + 1.4, 0),
                  "back": (0, 3.0, 0), "front": (0, -2.6, 0), "left": (-0.35, 0.2, 10), "right": (0.35, 0.2, -10),
                  "entrance": (0, L / 2 - 0.4, 0), "exit": (0, L / 2 - 0.4, 180)},
        "surfaces": {"floor": (0.4, -1.0, 0)}, "seats": {}, "props": pr,
        "camera": {"wide": (0, -L / 2 - 1.0, 1.6), "target": (0, 2.0, 1.2)},
    }


def _beam_mat():
    """Faint additive light shaft (haze in the spot)."""
    m = bpy.data.materials.new("beam_haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.9, 0.93, 1.0, 1)
    em.inputs["Strength"].default_value = 0.35
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(em.outputs[0], add.inputs[0])
    nt.links.new(tr.outputs[0], add.inputs[1])
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    m.use_backface_culling = False
    m.diffuse_color = (0.1, 0.1, 0.12, 0.05)
    return m



# ------------------------------------------------------------------------- outdoors

def _leaf_mesh(name, mat):
    """One Virginia creeper leaf: five toothed leaflets radiating from a point (palmately compound), facing -Y."""
    bm = bmesh.new()
    for k, ang in enumerate((-70, -35, 0, 35, 70)):
        L = 0.16 if k == 2 else (0.14 if k in (1, 3) else 0.11)
        a = math.radians(ang)
        ring = []
        n = 14
        for i in range(n):
            t = 2 * math.pi * i / n
            r = 1.0 + (0.12 if i % 2 else 0.0)  # serrated edge
            lx, lz = math.sin(t) * 0.36 * r, (math.cos(t) * 0.5 + 0.5) * r
            x = lx * math.cos(a) * L + lz * math.sin(a) * L
            z = -lx * math.sin(a) * L + lz * math.cos(a) * L
            ring.append(bm.verts.new((x, 0, z)))
        bm.faces.new(ring)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return me


CREEPER = ("#3E7A2E", "#5C8F2F", "#B8452A", "#8E1F2A", "#D9762B", "#6A1A24")


def creeper(coll, name, rnd, anchors, leaves=120, autumn=0.6, spread=0.35, face=(0, 0, 0)):
    """Virginia creeper covering a surface: wandering stems plus leaf clusters, green turning red.
    anchors: list of (x, y, z) points the vine grows over; face: rotation that turns the leaf toward the viewer."""
    meshes = []
    for k, c in enumerate(CREEPER):
        meshes.append(_leaf_mesh(f"{name}_leafmesh{k}", toon(c, rough=0.6, name=f"creeper_leaf{k}")))
    stem = toon("#4A2A1E", rough=0.8, name="creeper_stem")
    for i, (ax, ay, az) in enumerate(anchors):
        prev = Vector((ax, ay, az))
        for j in range(5):  # stems wander up and across
            nxt = prev + Vector((rnd.uniform(-spread, spread), 0, rnd.uniform(0.05, spread)))
            mid = (prev + nxt) / 2
            d = nxt - prev
            o = cylinder(f"{name}_stem{i}_{j}", 0.006, d.length, tuple(mid), None, mat=stem, outline=0, coll=coll)
            o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            prev = nxt
    for i in range(leaves):
        ax, ay, az = anchors[rnd.randrange(len(anchors))]
        x = ax + rnd.uniform(-spread * 1.6, spread * 1.6)
        z = az + rnd.uniform(-0.1, spread * 3.2)
        red = rnd.random() < autumn * min(1.0, 0.4 + (z - az) / 1.2)  # tips turn first
        mi = rnd.choice((2, 3, 4, 5)) if red else rnd.choice((0, 1))
        o = bpy.data.objects.new(f"{name}_leaf{i}", meshes[mi])
        coll.objects.link(o)
        o.location = (x, ay - 0.01 - rnd.uniform(0, 0.03), z)
        o.rotation_euler = (face[0] + rnd.uniform(-0.35, 0.2), rnd.uniform(-math.pi, math.pi) + face[1], face[2] + rnd.uniform(-0.3, 0.3))
        sc = rnd.uniform(0.8, 1.35)
        o.scale = (sc, sc, sc)


def wild(coll, opts):
    """Overgrown woodland edge: an old stone wall and big trees smothered in Virginia creeper (green turning red),
    ferns, rocks, a mossy log, mushrooms, a dirt trail and layered trees fading into the distance."""
    rnd = random.Random(opts.get("seed", 41))
    t = opts.get("timeOfDay", "sunset")
    tod = TIME_OF_DAY.get(t, TIME_OF_DAY["sunset"])
    lights(**{k: v for k, v in tod.items()})
    if t in ("sunset", "golden", "evening"):
        # painted sunset sky behind the tree line: bands from deep violet down to hot orange, and a low sun
        for k, (c, z, hgt) in enumerate((("#3E2A5C", 16, 12), ("#7A3E6A", 8.5, 4), ("#C9576A", 5.5, 3), ("#F08A4E", 3.0, 3), ("#FFC27A", 0.9, 1.9))):
            plane(f"sky{k}", 80, hgt, (0, 22, z), (math.pi / 2, 0, 0), mat=toon(c, emission=1.0, name=f"sky_band{k}"), coll=coll)
        sphere("sun", 1.4, (3.5, 21.5, 2.2), (1, 0.2, 1), None, mat=toon("#FFE2A8", emission=4.0, name="sun_disc"), outline=0, coll=coll)
        sphere("sun_glow", 3.0, (3.5, 21.8, 2.2), (1, 0.1, 1), None, mat=toon("#FFB070", emission=1.6, name="sun_glow"), outline=0, coll=coll)
    plane("ground", 60, 60, (0, 0, 0), mat=toon("#5E7F3A", pattern="fleece", scale=0.3, rough=0.95), coll=coll)
    trail = plane("trail", 1.3, 14, (0.9, -2.0, 0.004), mat=toon("#8A6A48", pattern="concrete", scale=0.8, rough=0.95), coll=coll)
    trail.rotation_euler = (0, 0, math.radians(12))
    pr = {}
    # old dry-stone wall behind the cast, smothered in creeper
    wall = box("wall", (6.5, 0.5, 1.5), (0, 2.2, 0.75), None, mat=toon("#6E6A60", rough=0.95), bevel=0.04, outline=0.004, coll=coll)
    stone_m = [toon(c, rough=0.9, name=f"stone{k}") for k, c in enumerate(("#9A958A", "#8A857A", "#A8A296", "#7E7A70", "#B0A898"))]
    for row in range(6):  # irregular dry-stone courses on the face
        x = -3.2 + rnd.uniform(0, 0.2)
        while x < 3.15:
            wdt = rnd.uniform(0.25, 0.5)
            box(f"stone{row}_{x:.2f}", (min(wdt, 3.2 - x) - 0.03, 0.06, 0.22), (x + wdt / 2, 1.93, 0.13 + row * 0.245 + rnd.uniform(-0.02, 0.02)), None,
                mat=stone_m[rnd.randrange(5)], bevel=0.035, outline=0.002, coll=coll)
            x += wdt
    for k in range(16):
        box(f"capstone{k}", (0.42, 0.55, 0.12), (-3.05 + k * 0.4, 2.2, 1.56 + rnd.uniform(-0.02, 0.03)), None, mat=toon(rnd.choice(["#7E796E", "#9A958A", "#6E6A60"]), rough=0.9), bevel=0.04, outline=0.003, coll=coll)
    pr["wall"] = wall
    creeper(coll, "wallvine", rnd, [(x, 1.88, rnd.uniform(0.1, 0.5)) for x in (-2.8, -2.0, -1.1, -0.3, 0.5, 1.3, 2.1, 2.9)], leaves=650, autumn=opts.get("autumn", 0.65), spread=0.4)
    # big trees: one right behind the wall wrapped in creeper, others framing the shot
    for i, (x, y, r, h) in enumerate(((-2.4, 3.2, 0.34, 7.0), (2.7, 3.0, 0.3, 6.5), (-4.6, 1.0, 0.26, 6.0), (4.8, 0.6, 0.28, 6.2), (0.6, 5.5, 0.25, 6.0))):
        cylinder(f"trunk{i}", r, h, (x, y, h / 2), None, mat=toon("#5A4130", pattern="wood", scale=2.5, rough=0.9), r2=r * 0.7, outline=0.005, coll=coll)
        for k in range(3):
            root = cylinder(f"root{i}{k}", r * 0.35, r * 2.2, (x + math.cos(k * 2.1) * r, y + math.sin(k * 2.1) * r, 0.08), None, mat=toon("#5A4130", pattern="wood"), outline=0, coll=coll)
            root.rotation_euler = (math.sin(k * 2.1) * 1.2, -math.cos(k * 2.1) * 1.2, 0)
        for k in range(5):
            sphere(f"canopy{i}{k}", rnd.uniform(1.1, 1.7), (x + rnd.uniform(-1.2, 1.2), y + rnd.uniform(-0.6, 0.8), h - 0.4 + rnd.uniform(-0.6, 0.6)), (1, 1, 0.8), None,
                   mat=toon(rnd.choice(["#3F6B2A", "#56802F", "#B8682A", "#9A3A24", "#D99A3A"]), pattern="fleece", scale=0.4, rough=0.9), outline=0, coll=coll)
        if i in (0, 1):
            creeper(coll, f"treevine{i}", rnd, [(x + dx, y - r - 0.02, z) for dx in (-0.15, 0.0, 0.15) for z in (0.2, 1.4, 2.6)], leaves=260, autumn=0.8, spread=0.2)
    # distant tree line in layers, fading into the haze
    for k in range(26):
        x = -14 + k * 1.1 + rnd.uniform(-0.3, 0.3)
        y = 8 + rnd.uniform(0, 4)
        hgt = rnd.uniform(3.5, 6.5)
        cylinder(f"far_trunk{k}", 0.12, hgt * 0.5, (x, y, hgt * 0.25), "#4A3A2E", outline=0, coll=coll)
        sphere(f"far_crown{k}", rnd.uniform(0.9, 1.5), (x, y, hgt * 0.6), (1, 1, 1.25), None,
               mat=toon(rnd.choice(["#4E7A3A", "#6B8F4A", "#B97A3A", "#A8452E", "#C9A04A"]), rough=0.9, name=f"far_leaf{k % 5}"), outline=0, coll=coll)
    # undergrowth: ferns, bushes, rocks, a mossy log, mushrooms, fallen leaves
    for k in range(14):
        x = rnd.choice([-1, 1]) * rnd.uniform(1.6, 4.5)
        y = rnd.uniform(-1.5, 1.9)
        for f in range(7):
            fr = box(f"fern{k}_{f}", (0.05, 0.36, 0.01), (x, y, 0.18), None, mat=toon("#4E8B3A", rough=0.8, name="fern"), bevel=0.004, outline=0, coll=coll)
            fr.rotation_euler = (0.7, 0, f * math.pi * 2 / 7)
    for k in range(9):
        x = rnd.choice([-1, 1]) * rnd.uniform(1.2, 4.0)
        sphere(f"bush{k}", rnd.uniform(0.3, 0.55), (x, rnd.uniform(0.6, 1.9), 0.25), (1.3, 1, 0.8), None, mat=toon(rnd.choice(["#4E7A2E", "#3E6A2A", "#7A8A3A"]), pattern="fleece", rough=0.9), outline=0.004, coll=coll)
    for k in range(10):
        sphere(f"rock{k}", rnd.uniform(0.08, 0.28), (rnd.uniform(-4, 4), rnd.uniform(-2.5, 1.8), 0.05), (1.3, 1, 0.65), None, mat=toon(rnd.choice(["#8A867C", "#6E6B63", "#A29E94"]), rough=0.9), outline=0.004, coll=coll)
    log = cylinder("log", 0.18, 2.2, (-2.6, -0.6, 0.18), None, mat=toon("#5A4130", pattern="wood", scale=3), rot=(0, math.pi / 2, math.radians(20)), outline=0.005, coll=coll)
    for k in range(6):
        sphere(f"moss{k}", 0.1, (-3.4 + k * 0.32, -0.9 + k * 0.11, 0.33), (1.4, 1, 0.5), None, mat=toon("#6E9A3A", pattern="fleece", rough=0.95), outline=0, coll=coll)
    for k in range(5):
        x, y = -2.0 + rnd.uniform(-0.6, 0.6), -0.2 + rnd.uniform(-0.3, 0.3)
        cylinder(f"mush_stem{k}", 0.015, 0.07, (x, y, 0.035), "#EDE6D6", outline=0, coll=coll)
        sphere(f"mush_cap{k}", 0.04, (x, y, 0.075), (1, 1, 0.55), "#B5562E", outline=0.003, coll=coll, cut_below=0)
    leaf_mats = [toon(c, rough=0.7, name=f"fallen{k}") for k, c in enumerate(("#B8452A", "#D9762B", "#8E1F2A", "#C9A04A"))]
    for k in range(140):
        pl = plane(f"fallen{k}", 0.07, 0.05, (rnd.uniform(-3.5, 3.5), rnd.uniform(-2.8, 1.9), 0.006 + k * 0.00002), (0, 0, rnd.uniform(0, 6.28)), mat=leaf_mats[k % 4], coll=coll)
    # warm low sun raking through
    warm = t in ("sunset", "evening")
    area_light("sunfill", (-3.5, -4.0, 2.4), energy=420 if warm else 650, size=5, color="#FFB27A" if warm else "#FFD9A8", rot=(math.radians(65), 0, math.radians(-35)))
    if warm:
        area_light("rim", (2.5, 6.0, 2.0), energy=500, size=4, color="#FF7A3A", rot=(math.radians(-70), 0, 0))
    return {
        "marks": {"center": (0, -0.4, 0), "wall": (-0.4, 1.35, 0), "vine": (-0.4, 1.35, 0), "tree": (-2.0, 2.2, -20), "left": (-1.0, -0.5, 15),
                  "right": (1.0, -0.5, -15), "front": (0, -1.4, 0), "trail": (1.1, -2.2, 0), "log": (-2.3, -0.2, 20), "entrance": (-4.5, -1.0, -90)},
        "surfaces": {"wall": (0.6, 2.0, 1.62), "log": (-2.4, -0.55, 0.36), "floor": (0.4, -0.6, 0)},
        "seats": {"log": (-2.2, -0.75, 0)}, "props": pr,
        "camera": {"wide": (0.2, -4.4, 1.5), "target": (0, 1.0, 1.0)},
    }


BUILD = {
    "bedroom": bedroom, "living_room": living_room, "doorstep": doorstep, "street": street,
    "warehouse": warehouse, "qc_station": lambda c, o: warehouse(c, o, qc=True), "store": store,
    "cafe": cafe, "office": office, "studio": studio, "runway": runway, "gig": gig, "boutique": boutique, "wild": wild,
    "archive_store": archive_store, "dark_runway": dark_runway,
}


def build(set_id, opts=None):
    opts = opts or {}
    _LAST_ROOM.clear()
    coll = bpy.data.collections.new(f"set_{set_id}")
    bpy.context.scene.collection.children.link(coll)
    fn = BUILD.get(set_id, bedroom)
    info = fn(coll, opts)
    info.setdefault("floor_z", 0.0)
    if _LAST_ROOM.get("bounds"):
        info.setdefault("bounds", _LAST_ROOM["bounds"])
    info["id"] = set_id if set_id in BUILD else "bedroom"
    info["collection"] = coll
    return info
