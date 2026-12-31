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
from common import glitter_mat, box, capsule, cone, cylinder, image_mat, plane, sphere, toon, torus
from look import area_light, lights, TIME_OF_DAY

SETS = ["bedroom", "living_room", "doorstep", "street", "warehouse", "qc_station", "store", "cafe", "office", "studio", "runway", "gig", "boutique", "wild",
        "archive_store", "dark_runway", "scab_hall", "stuffed_runway", "ura_harajuku", "atelier",
        "dior_ss06", "ds_backstage", "ds_pub_gig", "ds_photo_studio", "ds_paris_night",
        "ch_ss03", "ch_paint_shop", "ch_record_store", "ch_metro", "ch_archive_shop", "bg_garden", "uc_embroidery", "uc_guru_runway", "uc_tokyo_shop",
        "mm_atelier", "mm_archive", "mm_ss26",
        "ro_paris", "ro_la", "ro_wash", "ro_plinth", "ro_archive",
        "gt_gym", "gt_shop", "gt_studio", "gt_show", "gt_italy",
        "ac_school", "ac_show", "ac_workroom", "ac_newyork", "ac_shop",
        "cdg_skate", "cdg_paper", "cdg_met", "cdg_bedroom", "cdg_sneaker",
        "ar_tunnel", "ar_paris", "ar_newyork", "ar_court", "ar_locker",
        "gb_gym", "gb_workshop", "gb_show", "gb_store", "gb_palais",
        "rm_club", "rm_bowery", "rm_votivo", "rm_la", "rm_lido",
        "va_pool", "va_anaheim", "va_studio", "va_tunnel", "va_shoes", "dk_house", "dk_soles", "dk_station", "dk_silver", "dk_terrace", "bs_backstage", "bs_jungle", "bs_store", "bs_snow", "bs_surplus"]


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


def person(coll, name, x, y, yaw=0.0, seated=False, seed=0, top=None, prop=None, scale=1.0, outfit=None, top_print=None, leg_print=None, leg_mat=None):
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
    lmat = leg_mat or lmat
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



# ========================================================================= Undercover video sets

def _scab_model(coll, name, x, y, yaw, seed, finale=False):
    """A standing Scab-era model: black/white scab patchwork head to toe, braided hair with metal
    beads hanging like a veil; in the finale a see-through coloured chador over it all."""
    rnd = random.Random(seed)
    bw = P._logo_img("uc-scab-bw")
    person(coll, name, x, y, yaw=yaw, seed=seed, top="#1A1A1C", top_print=bw, leg_print=bw)
    hz = 0.84 + 0.72
    bead = toon("#C9CCD2", metallic=0.9, rough=0.25, name="bead_metal")
    fy = -math.cos(math.radians(yaw))  # the side the face looks toward
    fx = math.sin(math.radians(yaw))
    for k in range(9):  # bead strings falling over the face
        a = -0.6 + k * 0.15
        for j in range(5):
            sphere(f"{name}_bead{k}_{j}", 0.012, (x + fx * 0.12 + math.sin(a) * 0.12 * abs(fy), y + fy * 0.12 + math.sin(a) * 0.12 * abs(fx), hz + 0.08 - j * 0.045),
                   (1, 1, 1), None, mat=bead, outline=0, segs=8, coll=coll)
    if finale:
        col = rnd.choice(["#E8458B", "#3CB371", "#F28C28", "#2F6FC0", "#B44BD6"])
        m = toon(col, rough=0.3, name=f"chador_{col}")
        try:
            bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bsdf.inputs["Alpha"].default_value = 0.55
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
        cone(f"{name}_chador", 0.42, 1.75, (x, y, 0.9), None, coll=coll, outline=0.004, mat=m)
        sphere(f"{name}_hood", 0.17, (x, y, 1.62), (1, 1, 1.2), None, mat=m, outline=0.003, coll=coll)


def scab_hall(coll, opts):
    """Spring/Summer 2003 'Scab', Paris: held at the Union Centrale des Arts Decoratifs beside the
    Louvre. A long limestone hall with pilasters, tall arched windows into the night, coffered
    ceiling and dimmed chandeliers over parquet; a black runway between packed benches;
    black-and-white scab looks waiting at the top. rack 'scab_finale' puts them in coloured chadors."""
    rnd = random.Random(opts.get("seed", 303))
    w, d, h = 11.0, 22.0, 9.0
    stone = toon("#CFC6B5", pattern="plaster", rough=0.8, contrast=0.12, name="limestone")
    plane("floor", w, d, (0, 0, 0), mat=toon("#7A5A3A", pattern="planks", scale=3.0, rough=0.5, name="parquet"), coll=coll)
    plane("ceiling", w, d, (0, 0, h), (math.pi, 0, 0), mat=toon("#BDB3A0", pattern="plaster", name="ceiling_stone"), coll=coll)
    plane("back_wall", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=stone, coll=coll)
    plane("front_wall", w, h, (0, -d / 2, h / 2), (-math.pi / 2, 0, 0), mat=stone, coll=coll)
    night = toon("#0D1630", emission=0.35, name="night_glass")
    gold = toon("#B8954A", metallic=0.8, rough=0.35, name="gilt")
    for sx in (1, -1):
        plane(f"wall{sx}", d, h, (sx * w / 2, 0, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=stone, coll=coll)
        for i in range(7):  # pilasters with capitals, arched windows between them
            y = -d / 2 + 1.6 + i * 3.1
            box(f"pilaster{sx}{i}", (0.25, 0.55, h - 0.6), (sx * (w / 2 - 0.12), y, (h - 0.6) / 2), None, mat=stone, bevel=0.02, outline=0.004, coll=coll)
            box(f"capital{sx}{i}", (0.35, 0.75, 0.3), (sx * (w / 2 - 0.16), y, h - 0.75), None, mat=stone, bevel=0.04, outline=0.004, coll=coll)
            if i < 6:
                wy = y + 1.55
                box(f"window{sx}{i}", (0.06, 1.5, 3.4), (sx * (w / 2 - 0.03), wy, 4.6), None, mat=night, bevel=0, outline=0, coll=coll)
                cylinder(f"arch{sx}{i}", 0.75, 0.07, (sx * (w / 2 - 0.03), wy, 6.3), None, rot=(0, math.pi / 2, 0), mat=night, outline=0, coll=coll)
                for k in range(3):
                    box(f"mullion{sx}{i}{k}", (0.08, 0.04, 3.4), (sx * (w / 2 - 0.05), wy - 0.5 + k * 0.5, 4.6), "#3A3328", bevel=0, outline=0, coll=coll)
    for i in range(6):  # coffered ceiling beams
        box(f"beam{i}", (w, 0.35, 0.3), (0, -d / 2 + 2 + i * 3.6, h - 0.15), None, mat=toon("#AFA38D", name="coffer"), bevel=0.02, outline=0, coll=coll)
    bulb = toon("#FFD9A0", emission=2.5, name="bulb_dim")
    for i in range(3):  # dimmed chandeliers
        cz, cy = h - 2.2, -6 + i * 6
        cylinder(f"ch_rod{i}", 0.02, 1.8, (0, cy, h - 0.9), None, mat=gold, outline=0, coll=coll)
        torus(f"ch_ring{i}", 0.6, 0.03, (0, cy, cz), None, mat=gold, coll=coll, outline=0)
        for k in range(10):
            a = k * math.tau / 10
            sphere(f"ch_bulb{i}{k}", 0.05, (0.6 * math.cos(a), cy + 0.6 * math.sin(a), cz + 0.08), (1, 1, 1.3), None, mat=bulb, outline=0, segs=10, coll=coll)
    L = d - 4.0
    plane("runway", 1.8, L, (0, 0.5, 0.008), mat=toon("#111113", rough=0.7, name="runway_black"), coll=coll)
    k = 0
    for sx in (1, -1):
        for row in range(3):
            x = sx * (1.4 + row * 0.7)
            bh = 0.45 + row * 0.25
            box(f"bench{sx}{row}", (0.5, L - 1.0, bh), (x, 0.3, bh / 2), "#2A2420", bevel=0.01, outline=0, coll=coll)
            y = -L / 2 + 0.9
            while y < L / 2 - 1.2:
                if not (row == 0 and sx == 1 and -1.0 < y < 1.0):  # a gap on the front row for the host
                    person(coll, f"guest{k}", x, y, yaw=-sx * 90, seated=True, seed=rnd.randint(0, 9999),
                           top=rnd.choice(["#141418", "#F1EEE6", "#1E1E24", "#2B2B33", "#E9E4D8", "#7B2C3A"]))
                    bpy.data.objects[f"guest{k}"].location.z = row * 0.25
                y += rnd.uniform(0.48, 0.62)
                k += 1
    finale = opts.get("rack") == "scab_finale"
    for i in range(7 if finale else 5):  # looks waiting at the top of the runway
        _scab_model(coll, f"look{i}", -0.6 + (i % 3) * 0.6, L / 2 - 0.4 - (i // 3) * 0.8, 180, 900 + i, finale=finale)
    pr = {}
    sconce = toon("#FFD9A0", emission=4.0, name="sconce")
    for sx in (1, -1):
        for i in range(6):
            sphere(f"sconce{sx}{i}", 0.08, (sx * (w / 2 - 0.3), -d / 2 + 3.15 + i * 3.1, 2.8), (1, 1, 1.4), None, mat=sconce, outline=0, coll=coll)
    for i in range(4):
        _spot(coll, f"wash{i}", (0, -7 + i * 5, h - 0.4), (0, -7 + i * 5, 0), energy=1400 if finale else 900, color=(0.9, 0.94, 1.0), size_deg=40, blend=0.6)
    lights(sky="#0A0D16", ambient=0.3, sun_color="#FFD9A0", sun_energy=0.5, sun_angle=(60, 0, 30), fill=False)
    area_light("house", (0, -L / 2 - 1.5, 4.0), energy=1800, size=7, color="#FFE2BC", rot=(math.radians(70), 0, 0))
    for sx in (1, -1):  # warm washes grazing the limestone walls
        area_light(f"wallwash{sx}", (sx * (w / 2 - 1.6), 0, 6.5), energy=2600, size=14, color="#FFD8A8", rot=(0, sx * math.radians(35), 0))
    area_light("chandelier_glow", (0, 0, h - 2.6), energy=900, size=10, color="#FFD9A0", rot=(math.pi, 0, 0))
    return {
        "marks": {"center": (0, -1.0, 0), "runway_start": (0, L / 2 - 1.4, 0), "runway_mid": (0, 1.5, 0), "runway_end": (0, -L / 2 + 1.4, 0),
                  "back": (0, 3.0, 0), "front": (0, -3.0, 0), "host": (0.8, -3.6, -12), "left": (-1.0, -0.5, -20), "right": (1.0, -0.5, 20),
                  "entrance": (0, L / 2 - 0.4, 0), "exit": (0, L / 2 - 0.4, 180)},
        "surfaces": {"floor": (0.4, -1.0, 0)}, "seats": {}, "props": pr,
        "camera": {"wide": (0, -L / 2 - 1.0, 1.7), "target": (0, 2.0, 1.4)},
    }


def _plush(coll, name, loc, size, seed, kind=None):
    """A hand-stitched plush creature (after the felted 'stuffed' pieces of AW04): lumpy felt body,
    button eyes, a cross-stitched seam, little legs or a tail."""
    rnd = random.Random(seed)
    col = rnd.choice(["#C9B79C", "#8E6F5A", "#B23A3A", "#6D7F95", "#E6DCC8", "#4F5A3A", "#D98C5F"])
    m = toon(col, pattern="fleece", rough=0.95, scale=2.5, name=f"felt_{col}")
    kind = kind or rnd.choice(["fish", "blob", "beast"])
    x, y, z = loc
    if kind == "fish":
        sphere(f"{name}_body", size, (x, y, z + size), (1.6, 0.7, 0.9), None, mat=m, outline=0.006, coll=coll)
        cone(f"{name}_tail", size * 0.6, size * 0.8, (x + size * 1.8, y, z + size), None, rot=(0, -math.pi / 2, 0), coll=coll, mat=m)
        for sz in (1, -1):
            sphere(f"{name}_eye{sz}", size * 0.14, (x - size * 1.1, y - size * 0.55, z + size * (1.15 + 0.0 * sz)) if sz > 0 else (x - size * 1.1, y + size * 0.55, z + size * 1.15),
                   (1, 1, 1), "#141416", outline=0, segs=12, coll=coll)
    else:
        sphere(f"{name}_body", size, (x, y, z + size * 0.9), (1.0, 0.9, 1.1 if kind == "blob" else 0.85), None, mat=m, outline=0.006, coll=coll)
        if kind == "beast":
            for k in range(4):
                capsule(f"{name}_leg{k}", size * 0.18, size * 0.5, (x + (k % 2 - 0.5) * size, y + (k // 2 - 0.5) * size * 0.8, z + size * 0.4), None, mat=m, outline=0.004, coll=coll)
        for sx in (1, -1):
            sphere(f"{name}_eye{sx}", size * 0.13, (x + sx * size * 0.3, y - size * 0.82, z + size * 1.15), (1, 0.5, 1), "#141416", outline=0, segs=12, coll=coll)
    seam = toon("#F1E6D2", name="seam_thread")
    for t in range(6):
        box(f"{name}_st{t}", (size * 0.16, 0.004, 0.006), (x, y - size * 0.9, z + size * (0.45 + t * 0.12)), None, mat=seam, bevel=0, outline=0, coll=coll,
            rot=(0, 0.6 * (1 if t % 2 else -1), 0))


def stuffed_runway(coll, opts):
    """Autumn/Winter 2004 'but beautiful... part parasitic, part stuffed' (Paris). The staging isn't
    documented, so it is built from the collection: felted, stuffed creatures (the invitation was a
    plush fish by Anne-Valerie Dupond) crawl along a raw grey hall; a grey-felt runway edged with red
    yarn, folding chairs, warm overhead spots; models in black riders and red-yarn denim waiting."""
    rnd = random.Random(opts.get("seed", 404))
    w, d, h = 12.0, 20.0, 6.5
    plane("floor", w, d + 16, (0, -8, 0), mat=toon("#6E6B66", pattern="concrete", scale=0.7, rough=0.7, name="raw_concrete"), coll=coll)
    plane("ceiling", w, d + 16, (0, -8, h), (math.pi, 0, 0), mat=toon("#3A3936", name="raw_ceiling"), coll=coll)
    wall = toon("#B9B4AA", pattern="plaster", contrast=0.25, rough=0.9, name="raw_wall")
    plane("back_wall", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=wall, coll=coll)
    plane("front_wall", w, h, (0, -d / 2 - 8, h / 2), (-math.pi / 2, 0, 0), mat=wall, coll=coll)  # far back: push-ins start behind the audience end
    for sx in (1, -1):
        plane(f"wall{sx}", d + 16, h, (sx * w / 2, -8, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=wall, coll=coll)
        for i in range(5):
            cylinder(f"col{sx}{i}", 0.12, h, (sx * (w / 2 - 0.3), -8 + i * 4, h / 2), "#4A4A4E", outline=0.004, coll=coll)
        cylinder(f"duct{sx}", 0.3, d, (sx * 3.5, 0, h - 0.5), "#8A8C90", rot=(math.pi / 2, 0, 0), outline=0.004, coll=coll)
    L = d - 3.0
    plane("runway", 2.0, L, (0, 0.5, 0.012), mat=toon("#8C8780", pattern="fleece", scale=2.0, rough=1.0, name="grey_felt"), coll=coll)
    for sx in (1, -1):
        box(f"felt_edge{sx}", (0.05, L, 0.02), (sx * 1.0, 0.5, 0.014), "#B23A3A", bevel=0, outline=0, coll=coll)
    k = 0
    for sx in (1, -1):
        for row in range(2):
            x = sx * (1.7 + row * 0.75)
            y = -L / 2 + 1.0
            while y < L / 2 - 1.5:
                if not (row == 0 and sx == 1 and -1.0 < y < 1.0):
                    box(f"chair{k}", (0.42, 0.42, 0.05), (x, y, 0.45), "#2A2A2E", bevel=0.01, outline=0.003, coll=coll)
                    person(coll, f"guest{k}", x, y, yaw=-sx * 90, seated=True, seed=rnd.randint(0, 9999),
                           top=rnd.choice(["#141418", "#3A3226", "#4A4038", "#1E1E24", "#6B5A48", "#22262E"]))
                y += rnd.uniform(0.55, 0.7)
                k += 1
    for i in range(18):  # creatures along both runway edges
        sx = 1 if i % 2 else -1
        _plush(coll, f"plush{i}", (sx * rnd.uniform(1.15, 1.35), -L / 2 + 1.2 + i * (L - 2.5) / 18, 0), rnd.uniform(0.09, 0.16), 4000 + i)
    for i in range(6):  # fish perched along the ducts
        _plush(coll, f"duct_plush{i}", ((1 if i % 2 else -1) * 3.5, -6 + i * 2.4, h - 0.25), rnd.uniform(0.12, 0.2), 4100 + i, kind="fish")
    for i in range(7):  # a heap at the top of the runway
        _plush(coll, f"pile{i}", (rnd.uniform(-1.6, 1.6), L / 2 + 0.6 + rnd.uniform(0, 0.6), rnd.uniform(0, 0.25)), rnd.uniform(0.15, 0.3), 4200 + i)
    for i in range(4):  # models waiting: black riders, red yarn at the knee, a creature on the shoulder
        x, y = -0.75 + i * 0.5, L / 2 - 0.3
        person(coll, f"look{i}", x, y, yaw=180, seed=700 + i, top="#121214")
        box(f"look{i}_yarn", (0.14, 0.14, 0.025), (x + 0.085, y, 0.5), "#C8211E", bevel=0.005, outline=0, coll=coll)
        _plush(coll, f"look{i}_rider", (x - 0.18, y, 1.38), 0.08, 4300 + i, kind="beast")
    pr = {}
    for i in range(5):
        _spot(coll, f"spot{i}", (0, -8 + i * 4, h - 0.3), (0, -8 + i * 4, 0), energy=1100, color=(1.0, 0.95, 0.86), size_deg=36, blend=0.5)
    lights(sky="#1A1A1C", ambient=0.3, sun_color="#FFF0DC", sun_energy=0.5, sun_angle=(60, 0, 30), fill=False)
    area_light("house", (0, -L / 2 - 1.2, 3.2), energy=1400, size=6, color="#F2E8DA", rot=(math.radians(72), 0, 0))
    area_light("hall_glow", (0, 0, h - 0.6), energy=1600, size=12, color="#EDE4D6", rot=(math.pi, 0, 0))
    return {
        "marks": {"center": (0, -1.0, 0), "runway_start": (0, L / 2 - 1.2, 0), "runway_mid": (0, 1.2, 0), "runway_end": (0, -L / 2 + 1.4, 0),
                  "back": (0, 3.0, 0), "front": (0, -3.0, 0), "host": (0.8, -3.6, -12), "left": (-1.1, -0.5, -20), "right": (1.1, -0.5, 20),
                  "entrance": (0, L / 2 - 0.4, 0), "exit": (0, L / 2 - 0.4, 180)},
        "surfaces": {"floor": (0.4, -1.0, 0)}, "seats": {}, "props": pr,
        "camera": {"wide": (0, -L / 2 - 1.0, 1.7), "target": (0, 2.0, 1.3)},
    }


def _shopfront(coll, name, x, y, sx, width, rnd, lit, glow_col, uc_jeans=None):
    """A tiny two-storey Ura-Harajuku shop facing the lane (sx = +1 faces +x, -1 faces -x)."""
    wall_c = rnd.choice(["#D9D2C4", "#9FA6A8", "#C7B49A", "#6E7378", "#E6E0D4", "#4A4E55"])
    box(f"{name}_body", (0.3, width, 5.2), (x, y, 2.6), wall_c, bevel=0.01, outline=0.004, coll=coll)
    glass = toon(glow_col, emission=1.6 if lit else 0.3, name=f"shopglow_{glow_col}_{lit}")
    box(f"{name}_window", (0.04, width * 0.7, 1.7), (x + sx * 0.16, y, 1.35), None, mat=glass, bevel=0, outline=0.003, coll=coll)
    box(f"{name}_frame", (0.06, width * 0.74, 0.08), (x + sx * 0.17, y, 2.24), "#1A1A1C", bevel=0, outline=0, coll=coll)
    box(f"{name}_awning", (0.6, width * 0.95, 0.06), (x + sx * 0.4, y, 2.55), rnd.choice(["#1A1A1C", "#7B2C3A", "#2B3A67", "#3A4030"]), bevel=0.01, outline=0.003, coll=coll, rot=(0, -sx * 0.25, 0))
    box(f"{name}_board", (0.05, width * 0.6, 0.35), (x + sx * 0.17, y, 2.95), "#F1EEE6" if rnd.random() < 0.5 else "#141416", bevel=0.005, outline=0.003, coll=coll)
    box(f"{name}_upwin", (0.04, width * 0.5, 0.9), (x + sx * 0.16, y, 4.0), None,
        mat=toon("#FFE7B0", emission=1.0 if lit else 0.1, name=f"upwin_{lit}"), bevel=0, outline=0.002, coll=coll)
    for k in range(rnd.randint(3, 7)):  # stickers and flyers beside the window (no text)
        box(f"{name}_sticker{k}", (0.012, rnd.uniform(0.08, 0.22), rnd.uniform(0.06, 0.25)),
            (x + sx * 0.157, y + rnd.choice((-1, 1)) * width * rnd.uniform(0.38, 0.47), rnd.uniform(0.9, 2.1)),
            rnd.choice(["#E2552B", "#FFD23F", "#F4F1EA", "#2F6FC0", "#141416", "#C8211E", "#3CB371"]), bevel=0, outline=0, coll=coll)
    if uc_jeans:  # 68s hanging in the window
        for j, colr in enumerate(uc_jeans):
            g = P.uc68_jeans(f"{name}_jeans{j}", colr, coll=coll)
            g.scale = (0.8, 0.8, 0.8)
            _place(g, x + sx * 0.4, y - width * 0.28 + j * width * 0.28, 0.25, -90 * sx)
    else:
        for j in range(4):
            box(f"{name}_cloth{j}", (0.04, 0.22, 0.6), (x + sx * 0.12, y - width * 0.25 + j * width * 0.17, 1.35),
                rnd.choice(["#141416", "#2E4560", "#F1EEE6", "#7B2C3A", "#4F5A3A"]), bevel=0.01, outline=0, coll=coll)
    if rnd.random() < 0.6:
        cylinder(f"{name}_pot", 0.16, 0.3, (x + sx * 0.4, y + width * 0.4, 0.15), "#8A5A3A", outline=0.004, coll=coll)
        sphere(f"{name}_bush", 0.25, (x + sx * 0.4, y + width * 0.4, 0.5), (1, 1, 1.1), "#3F6B2E", outline=0.004, coll=coll)


def ura_harajuku(coll, opts):
    """A narrow Ura-Harajuku backstreet in Tokyo, where Undercover's first shop opened: tiny
    two-storey shops with glowing windows and stickered walls, vending machines, utility poles
    with sagging cables, red paper lanterns, parked bicycles, tiled paving. Night by default;
    with rack undercover_68 one window hangs red, blue and yellow 68s."""
    rnd = random.Random(opts.get("seed", 93))
    tod = opts.get("timeOfDay", "night")
    lit = tod in ("evening", "night", "sunset")
    L, W = 24.0, 4.0
    plane("road", W, L, (0, 0, 0), mat=toon("#5C5A57", pattern="tiles", scale=2.5, rough=0.6, name="lane_tiles"), coll=coll)
    for sx in (1, -1):
        box(f"gutter{sx}", (0.25, L, 0.04), (sx * (W / 2 - 0.12), 0, 0.02), "#3A3936", bevel=0, outline=0, coll=coll)
    cylinder("manhole", 0.35, 0.02, (0.4, -1.5, 0.01), "#2A2A2C", outline=0.003, coll=coll)
    uc = opts.get("rack") == "undercover_68"
    glows = ["#FFE7B0", "#FFD0A0", "#E9F1FF", "#FFC2C2", "#D9FFE0"]
    y = -L / 2 + 1.5
    i = 0
    while y < L / 2 - 1:
        wdt = rnd.uniform(2.2, 3.4)
        for sx in (1, -1):
            jeans = ("red", "blue", "yellow") if (uc and sx == 1 and y < 1.0 < y + wdt) else None
            _shopfront(coll, f"shop{i}{'a' if sx > 0 else 'b'}", sx * (W / 2 + 0.15), y + wdt / 2, -sx, wdt, rnd, lit, rnd.choice(glows), uc_jeans=jeans)
        y += wdt + 0.1
        i += 1
    for k, vy in enumerate((-4.2, -3.45)):  # vending machines
        vx = -W / 2 + 0.45
        box(f"vend{k}", (0.7, 0.75, 1.85), (vx, vy, 0.93), "#F1EEE6" if k else "#C8211E", bevel=0.02, outline=0.004, coll=coll)
        box(f"vend{k}_glow", (0.02, 0.6, 0.9), (vx + 0.36, vy, 1.2), None, mat=toon("#E9F4FF", emission=2.0 if lit else 0.6, name=f"vend_glow_{lit}"), bevel=0, outline=0, coll=coll)
        for r in range(3):
            for c in range(5):
                cylinder(f"vend{k}_can{r}{c}", 0.03, 0.11, (vx + 0.38, vy - 0.22 + c * 0.11, 1.0 + r * 0.25),
                         rnd.choice(["#C8211E", "#2F6FC0", "#E2B422", "#3CB371", "#141416", "#F4F1EA"]), outline=0, verts=8, coll=coll)
    px = W / 2 - 0.25
    for k, py in enumerate((-8, -1, 6)):  # utility poles
        cylinder(f"pole{k}", 0.13, 8.0, (px, py, 4.0), "#8C8A86", outline=0.004, coll=coll)
        box(f"pole{k}_arm", (0.9, 0.08, 0.08), (px - 0.3, py, 7.3), "#6E6C68", bevel=0, outline=0.002, coll=coll)
        cylinder(f"pole{k}_tx", 0.22, 0.6, (px - 0.15, py, 6.5), "#7A7C80", outline=0.003, coll=coll)
        for s in range(4):
            box(f"pole{k}_tag{s}", (0.02, 0.15, 0.22), (px - 0.14, py, 2.0 + s * 0.35), rnd.choice(["#E2552B", "#FFD23F", "#F4F1EA", "#2F6FC0"]), bevel=0, outline=0, coll=coll)
    for k, (y0, y1) in enumerate(((-8, -1), (-1, 6))):  # sagging cables
        for c in range(4):
            n = 10
            for t in range(n):
                a, b = t / n, (t + 1) / n
                za = 7.1 - c * 0.18 - 0.6 * math.sin(math.pi * a)
                zb = 7.1 - c * 0.18 - 0.6 * math.sin(math.pi * b)
                ya, yb = y0 + (y1 - y0) * a, y0 + (y1 - y0) * b
                cylinder(f"cable{k}{c}{t}", 0.012, math.hypot(yb - ya, zb - za) + 0.02, (px - 0.05 - c * 0.1, (ya + yb) / 2, (za + zb) / 2), "#141416",
                         rot=(-math.atan2(zb - za, yb - ya) + math.pi / 2, 0, 0), outline=0, verts=6, coll=coll)
    lan = toon("#E8433A", emission=2.4 if lit else 0.4, name=f"lantern_red_{lit}")
    for k in range(6):
        for sx in (1, -1):
            cylinder(f"lantern{k}{sx}", 0.14, 0.38, (sx * (W / 2 - 0.35), -9 + k * 3.4, 2.75), None, mat=lan, outline=0.003, coll=coll)
    for k, by in enumerate((-6.5, -6.0, 3.2)):  # parked bicycles
        bx = (W / 2 - 0.55) * (1 if k < 2 else -1)
        for wy in (-0.35, 0.35):
            torus(f"bike{k}_w{wy}", 0.3, 0.025, (bx, by + wy, 0.32), "#1A1A1C", rot=(0, math.pi / 2, 0), coll=coll, outline=0)
        box(f"bike{k}_frame", (0.04, 0.75, 0.05), (bx, by, 0.6), rnd.choice(["#C8211E", "#2F6FC0", "#9FA6A8", "#141416"]), bevel=0, outline=0.002, coll=coll)
        box(f"bike{k}_basket", (0.25, 0.25, 0.2), (bx, by - 0.45, 0.75), "#8C8A86", bevel=0.01, outline=0.002, coll=coll)
    for k, (cx, cy) in enumerate(((1.4, -7.2), (1.2, -6.8))):
        cone(f"tcone{k}", 0.15, 0.5, (cx, cy, 0.25), "#E2552B", coll=coll)
    pr = {}
    if lit:
        lights(sky="#0B1024", ambient=0.28, sun_color="#9FB2FF", sun_energy=0.4, sun_angle=(55, 0, 20), fill=False)
        area_light("shop_spill_r", (W / 2 - 0.4, 0, 2.2), energy=1400, size=12, color="#FFE2B8", rot=(0, math.radians(-90), 0))
        area_light("shop_spill_l", (-W / 2 + 0.4, 0, 2.2), energy=1200, size=12, color="#E8F0FF", rot=(0, math.radians(90), 0))
        area_light("front_fill", (0, -6, 2.4), energy=700, size=4, color="#FFD9B0", rot=(math.radians(70), 0, 0))
        area_light("sky_glow", (0, 0, 7.5), energy=900, size=14, color="#8FA2FF", rot=(math.pi, 0, 0))
    else:
        t = TIME_OF_DAY.get(tod, TIME_OF_DAY["day"])
        lights(sky=t["sky"], ambient=0.45, sun_color="#FFF4E0", sun_energy=2.6, sun_angle=(50, 0, 30), fill=True)
    return {
        "marks": {"center": (0, -1.0, 0), "left": (-0.8, -1.2, 10), "right": (0.8, -1.2, -10), "front": (0, -2.4, 0),
                  "shop": (1.0, 1.0, -90), "back": (0, 3.5, 0), "entrance": (0, -6.0, 0), "exit": (0, 6.0, 180)},
        "surfaces": {"floor": (0.4, -1.0, 0)}, "seats": {}, "props": pr,
        "camera": {"wide": (0, -7.0, 1.7), "target": (0, 1.5, 1.4)},
    }


def atelier(coll, opts):
    """A cramped early-90s Tokyo design workroom: plaster walls papered with punk gig flyers, a big
    cutting table covered in denim pieces and pattern paper, an industrial sewing machine, a dress
    form with a red-yarn 68 hanging beside it, a pegboard of tools, a thread rack in every yarn
    colour, fabric rolls, records and an amp, bare bulbs on cords and a window onto the city."""
    rnd = random.Random(opts.get("seed", 1990))
    tod = opts.get("timeOfDay", "evening")
    w, d, h = 5.6, 5.0, 2.9
    plane("floor", w, d + 3, (0, -1.5, 0), mat=toon("#6E655A", pattern="planks", scale=2.2, rough=0.7, name="worn_boards"), coll=coll)
    wall = toon("#D8CFBF", pattern="plaster", contrast=0.25, rough=0.9, name="atelier_plaster")
    plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=wall, coll=coll)
    plane("wall_left", d + 3, h, (-w / 2, -1.5, h / 2), (math.pi / 2, 0, math.pi / 2), mat=wall, coll=coll)
    plane("wall_right", d + 3, h, (w / 2, -1.5, h / 2), (math.pi / 2, 0, -math.pi / 2), mat=wall, coll=coll)
    plane("ceiling", w, d + 3, (0, -1.5, h), (math.pi, 0, 0), mat=toon("#CFC6B5", name="atelier_ceiling"), coll=coll)
    for k in range(34):  # punk flyers layered over the back wall (shapes only, no text)
        x = rnd.uniform(-w / 2 + 0.3, w / 2 - 0.3)
        z = rnd.uniform(1.2, h - 0.25)
        fw, fh = rnd.uniform(0.18, 0.4), rnd.uniform(0.25, 0.5)
        c = rnd.choice(["#F4F1EA", "#141416", "#E9E4D8", "#C8211E", "#FFD23F", "#E8DCC6"])
        box(f"flyer{k}", (fw, 0.004, fh), (x, d / 2 - 0.01 - k * 0.0006, z), c, bevel=0, outline=0.002, coll=coll, rot=(0, rnd.uniform(-0.12, 0.12), 0))
        ink = "#141416" if c != "#141416" else "#F4F1EA"
        box(f"flyer{k}_ink", (fw * 0.7, 0.005, fh * 0.3), (x, d / 2 - 0.03 - k * 0.0006, z + fh * 0.15), ink, bevel=0, outline=0, coll=coll)
        if rnd.random() < 0.5:
            sphere(f"flyer{k}_skull", fw * 0.18, (x, d / 2 - 0.03 - k * 0.0006, z - fh * 0.18), (1, 0.15, 1), ink, outline=0, segs=10, coll=coll)
    for k in range(10):
        box(f"lflyer{k}", (0.004, rnd.uniform(0.2, 0.4), rnd.uniform(0.25, 0.45)), (-w / 2 + 0.01, rnd.uniform(-1.5, 2.0), rnd.uniform(1.2, 2.5)),
            rnd.choice(["#F4F1EA", "#141416", "#C8211E", "#E9E4D8"]), bevel=0, outline=0.002, coll=coll)
    sky = {"night": "#0D1630", "evening": "#3A3F6A", "sunset": "#E48A5A"}.get(tod, "#BFD8F0")
    box("window", (0.04, 1.4, 1.1), (w / 2 - 0.02, 0.6, 1.7), None, mat=toon(sky, emission=0.9, name=f"atelier_sky_{tod}"), bevel=0, outline=0.003, coll=coll)
    for k in range(6):
        box(f"skyline{k}", (0.03, 0.2, rnd.uniform(0.2, 0.6)), (w / 2 - 0.035, 0.05 + k * 0.22, 1.35), "#1A1C24", bevel=0, outline=0, coll=coll)
    tbl = toon("#A8865E", pattern="planks", scale=3, rough=0.6, name="table_wood")
    box("cut_table", (2.2, 1.1, 0.06), (-0.6, 1.2, 0.9), None, mat=tbl, bevel=0.01, outline=0.004, coll=coll)
    for sx in (1, -1):
        for sy in (1, -1):
            box(f"cut_leg{sx}{sy}", (0.07, 0.07, 0.88), (-0.6 + sx * 1.0, 1.2 + sy * 0.48, 0.44), "#3A3328", bevel=0.005, outline=0.002, coll=coll)
    for k in range(8):
        c = rnd.choice(["#2E4560", "#5B7491", "#8EA3B8", "#3C5068", "#1B2638"])
        o = box(f"piece{k}", (rnd.uniform(0.2, 0.45), rnd.uniform(0.15, 0.35), 0.006), (-0.6 + rnd.uniform(-0.9, 0.9), 1.2 + rnd.uniform(-0.4, 0.4), 0.935 + k * 0.002),
                None, mat=toon(c, pattern="denim", scale=3), bevel=0, outline=0.002, coll=coll)
        o.rotation_euler = (0, 0, rnd.uniform(-0.6, 0.6))
    for k in range(3):
        o = box(f"pattern{k}", (0.55, 0.4, 0.003), (-1.1 + k * 0.5, 1.45, 0.952), "#EDE6D2", bevel=0, outline=0.002, coll=coll)
        o.rotation_euler = (0, 0, rnd.uniform(-0.3, 0.3))
    box("shears_a", (0.26, 0.025, 0.01), (0.1, 0.95, 0.96), "#9FA6A8", bevel=0.003, outline=0, coll=coll, rot=(0, 0, 0.2))
    box("shears_b", (0.26, 0.025, 0.01), (0.1, 0.95, 0.962), "#9FA6A8", bevel=0.003, outline=0, coll=coll, rot=(0, 0, -0.15))
    torus("tape", 0.06, 0.015, (0.35, 1.5, 0.96), "#FFD23F", coll=coll, outline=0)
    for j, yc_ in enumerate(("#C8211E", "#2F6FC0", "#E2B422", "#F1EEE6")):
        _place(P.yarn_spool(f"tbl_spool{j}", yc_, coll=coll), -1.45 + j * 0.13, 0.85, 0.93, j * 40)
    box("sew_desk", (1.3, 0.6, 0.05), (1.6, 1.9, 0.78), None, mat=tbl, bevel=0.01, outline=0.004, coll=coll)
    box("sew_desk_body", (1.25, 0.55, 0.7), (1.6, 1.9, 0.4), "#2F3A33", bevel=0.01, outline=0.003, coll=coll)
    mach = toon("#3E5A48", rough=0.35, name="machine_green")
    box("machine_base", (0.5, 0.2, 0.1), (1.6, 1.9, 0.86), None, mat=mach, bevel=0.02, outline=0.003, coll=coll)
    box("machine_pillar", (0.1, 0.18, 0.3), (1.8, 1.9, 1.05), None, mat=mach, bevel=0.02, outline=0.003, coll=coll)
    box("machine_arm", (0.48, 0.16, 0.12), (1.6, 1.9, 1.2), None, mat=mach, bevel=0.03, outline=0.003, coll=coll)
    box("machine_head", (0.08, 0.15, 0.22), (1.38, 1.9, 1.08), None, mat=mach, bevel=0.02, outline=0.003, coll=coll)
    cylinder("machine_wheel", 0.08, 0.04, (1.87, 1.9, 1.18), "#9FA6A8", rot=(0, math.pi / 2, 0), outline=0.002, coll=coll)
    cylinder("machine_spool", 0.02, 0.06, (1.7, 1.9, 1.3), "#C8211E", outline=0, coll=coll)
    cylinder("form_stand", 0.025, 1.0, (-2.1, 1.7, 0.5), "#3A3328", outline=0.002, coll=coll)
    sphere("form_torso", 0.22, (-2.1, 1.7, 1.25), (1, 0.75, 1.35), "#E9E0CC", outline=0.005, coll=coll)
    g = P.uc68_jeans("wall_jeans", "red", coll=coll)  # a finished red-yarn pair on a wall hook
    _place(g, -1.5, d / 2 - 0.12, 0.75, 0)
    box("pegboard", (1.4, 0.03, 0.9), (1.5, d / 2 - 0.05, 1.75), "#B79B72", bevel=0.005, outline=0.003, coll=coll)
    for k in range(12):
        box(f"tool{k}", (rnd.uniform(0.04, 0.08), 0.02, rnd.uniform(0.15, 0.3)), (0.9 + (k % 6) * 0.22, d / 2 - 0.08, 1.55 + (k // 6) * 0.4),
            rnd.choice(["#9FA6A8", "#141416", "#C8211E", "#3A3328"]), bevel=0.005, outline=0, coll=coll)
    for r in range(4):  # thread rack: every yarn colour
        for c in range(8):
            cylinder(f"thread{r}{c}", 0.022, 0.06, (-w / 2 + 0.06, -0.6 + c * 0.1, 1.3 + r * 0.16),
                     ["#C8211E", "#2F6FC0", "#1F2A5A", "#E2B422", "#141416", "#E07A1F", "#C9CCD2", "#F1EEE6"][c], rot=(0, math.pi / 2, 0), outline=0, verts=10, coll=coll)
    for k in range(5):
        cylinder(f"roll{k}", 0.09, 1.3, (-w / 2 + 0.25 + (k % 2) * 0.12, -1.6 + k * 0.22, 0.65), None,
                 mat=toon(rnd.choice(["#2E4560", "#141416", "#8EA3B8", "#7B2C3A", "#E9E4D8"]), pattern="denim" if k % 2 == 0 else "knit", scale=2), rot=(0.12, 0, 0), outline=0.003, coll=coll)
    box("amp", (0.55, 0.32, 0.5), (2.2, 0.8, 0.25), "#141416", bevel=0.02, outline=0.004, coll=coll)
    box("amp_grill", (0.47, 0.01, 0.3), (2.2, 0.635, 0.22), "#3A3328", bevel=0, outline=0, coll=coll)
    box("crate", (0.4, 0.35, 0.32), (2.2, 0.2, 0.16), "#8A6A40", bevel=0.01, outline=0.003, coll=coll)
    for k in range(8):
        box(f"record{k}", (0.32, 0.01, 0.32), (2.2, 0.08 + k * 0.03, 0.3), rnd.choice(["#141416", "#F4F1EA", "#C8211E", "#2B3A67"]), bevel=0, outline=0.001, coll=coll)
    bare = toon("#FFD9A0", emission=6.0, name="bare_bulb")
    for k, (bx, by) in enumerate(((-0.9, 1.1), (0.3, 1.3), (1.6, 1.8))):
        cylinder(f"cord{k}", 0.006, 0.8, (bx, by, h - 0.4), "#141416", outline=0, coll=coll)
        sphere(f"bulb{k}", 0.06, (bx, by, h - 0.85), (1, 1, 1.3), None, mat=bare, outline=0, coll=coll)
        _spot(coll, f"bulb_light{k}", (bx, by, h - 0.9), (bx, by, 0), energy=260, color=(1.0, 0.85, 0.65), size_deg=110, blend=0.9)
    pr = {}
    lights(sky="#1A1C24", ambient=0.25, sun_color="#FFD9A0", sun_energy=0.6, sun_angle=(55, 0, -120), fill=False)
    area_light("fill", (0.3, -3.2, 2.0), energy=650, size=4, color="#FFE2C4", rot=(math.radians(68), 0, 0))
    area_light("room_glow", (0, 0.5, h - 0.1), energy=500, size=5, color="#FFE0B8", rot=(math.pi, 0, 0))
    return {
        "marks": {"center": (0, -0.4, 0), "table": (-0.6, 0.45, 0), "desk": (1.6, 1.2, 0), "left": (-0.9, -0.6, 10), "right": (0.9, -0.6, -10),
                  "front": (0, -1.4, 0), "entrance": (-2.2, -2.5, 0)},
        "surfaces": {"table": (-0.6, 1.2, 0.95), "desk": (1.35, 1.85, 0.81), "floor": (0.3, -0.5, 0)},
        "seats": {}, "props": pr,
        "camera": {"wide": (0.2, -3.6, 1.6), "target": (0, 1.0, 1.1)},
    }



# ========================================================================= Dior Homme SS06 video sets

def _ds_img(name):
    return P._logo_img(name)


def _ds_kit(coll, root, name, look, hip=0.84):
    """Hang the SS06 details on a background figure (local coords, front = -y): skinny red
    suspenders, a porkpie hat, a skinny tie, a silver jacket sheen, glitter jeans."""
    parts = []
    red = toon("#C21F26", rough=0.4, name="ds_red")
    blk = toon("#0D0D0F", rough=0.5, name="ds_black")
    if "suspenders" in look:
        for sx in (1, -1):
            parts.append(box(f"{name}_brace{sx}", (0.022, 0.012, 0.36), (sx * 0.07, -0.148, hip + 0.38), None, mat=red, bevel=0, outline=0, coll=coll, rot=(0.12, 0, 0)))
            parts.append(box(f"{name}_braceb{sx}", (0.022, 0.012, 0.36), (sx * 0.07, 0.148, hip + 0.38), None, mat=red, bevel=0, outline=0, coll=coll, rot=(-0.12, 0, 0)))
    if "hat" in look:
        parts.append(cylinder(f"{name}_brim", 0.17, 0.012, (0, 0, hip + 0.85), None, mat=blk, outline=0.003, coll=coll))
        parts.append(cylinder(f"{name}_crown", 0.115, 0.09, (0, 0, hip + 0.9), None, mat=blk, outline=0.003, coll=coll))
        parts.append(cylinder(f"{name}_band", 0.117, 0.018, (0, 0, hip + 0.87), "#2A2A2E", outline=0, coll=coll))
    if "tie" in look:
        parts.append(box(f"{name}_tie", (0.03, 0.01, 0.3), (0, -0.152, hip + 0.42), "#F2F0EA" if "redshirt" in look else "#0D0D0F", bevel=0, outline=0, coll=coll))
    for o in parts:
        o.parent = root
    return parts


def _ds_model(coll, name, x, y, yaw, look, seed):
    tops = {"sleeveless": "#C9C7C0", "suit": "#141416", "redshirt": "#C21F26", "silver": "#C9CCD4", "leather": "#101012", "white": "#EDEBE4"}
    top = next((tops[k] for k in tops if k in look), "#141416")
    lm = glitter_mat("#232B3C", density=0.55) if "glitter" in look else None
    root = person(coll, name, x, y, yaw=yaw, seed=seed, top=top, leg_mat=lm, outfit=None)
    if "silver" in look:
        for o in root.children:
            if "_torso" in o.name or "_arm" in o.name:
                o.data.materials.clear()
                o.data.materials.append(toon("#C9CCD4", metallic=0.9, rough=0.25, name="ds_silver"))
    if "suit" in look or "redshirt" in look:
        for o in root.children:
            if "_arm" in o.name:
                o.data.materials.clear()
                o.data.materials.append(toon("#141416", name="ds_suit"))
    _ds_kit(coll, root, name, look)
    return root


DS_LOOKS = [("sleeveless", "suspenders", "hat"), ("redshirt", "tie", "suit"), ("suit", "tie"), ("silver",), ("leather", "glitter"),
            ("sleeveless", "suspenders"), ("white", "suspenders", "hat"), ("suit", "tie", "hat")]


def dior_ss06(coll, opts):
    """Dior Homme SS06 'The World Was a Mess But His Hair Was Perfect' (Paris, 2005), built from the
    show footage: a pitch-black hall with NO raised catwalk: models walk in lanes across a wide, pale
    polished-concrete floor that mirrors the light; pools from small round spots in an overhead grid;
    guests on low dark tiers down both sides, each step edged with a thin white light line (the rows of
    light bars that glow in the opening); a hazy, pale back wall of grey panels with one bright opening
    the models step out of; a hanging cluster of bare round bulbs; London kids standing at the far end."""
    rnd = random.Random(opts.get("seed", 2006))
    w, d, h = 16.0, 28.0, 8.5
    black = toon("#060607", rough=0.9, name="ds_black_void")
    floor = toon("#6C7178", pattern="concrete", scale=0.5, rough=0.22, contrast=0.12, name="ds_polished_concrete")
    plane("floor", w, d + 16, (0, -8, 0), mat=floor, coll=coll)
    plane("ceiling", w, d + 16, (0, -8, h), (math.pi, 0, 0), mat=black, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 16, h, (sx * w / 2, -8, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=black, coll=coll)
    plane("front_wall", w, h, (0, -d / 2 - 16, h / 2), (-math.pi / 2, 0, 0), mat=black, coll=coll)
    # back wall: grid of pale grey panels, lit and hazy, with the bright opening in the middle
    by = d / 2
    for r in range(5):
        for c in range(9):
            g = rnd.choice(["#7D8189", "#868A92", "#747880", "#8E9299", "#6E7279"])
            x = -w / 2 + 0.9 + c * 1.78
            if abs(x) < 1.4 and r < 2:
                continue  # the doorway
            box(f"panel{r}{c}", (1.72, 0.06, 1.6), (x, by, 0.82 + r * 1.66), g, bevel=0.01, outline=0, coll=coll)
    door = toon("#E4ECFF", emission=4.0, name="ds_door_glow")
    box("opening", (2.4, 0.05, 3.3), (0, by + 0.05, 1.65), None, mat=door, bevel=0, outline=0, coll=coll)
    # overhead grid of small round spots: black cans with bright lenses, pooling light in two lanes
    can = toon("#0A0A0B", metallic=0.5, rough=0.4, name="ds_can")
    lens = toon("#F4F7FF", emission=8.0, name="ds_lens")
    for k in range(7):
        y = -9 + k * 3.2
        for lx in (-1.4, 1.4):
            cylinder(f"can{k}{lx}", 0.12, 0.25, (lx, y, h - 0.4), None, mat=can, outline=0, coll=coll)
            cylinder(f"lens{k}{lx}", 0.08, 0.02, (lx, y, h - 0.53), None, mat=lens, outline=0, coll=coll)
            _spot(coll, f"pool{k}{lx}", (lx, y, h - 0.55), (lx, y, 0), energy=650, color=(0.92, 0.95, 1.0), size_deg=26, blend=0.35)
    # the hanging cluster of bare round bulbs (upstage left)
    bulb = toon("#FFF6E6", emission=6.0, name="ds_bulb")
    for i in range(5):
        for j in range(4):
            bx, bz = -4.6 + i * 0.32 + (j % 2) * 0.16, 5.2 - j * 0.34
            cylinder(f"bcord{i}{j}", 0.004, h - bz, (bx, by - 1.6, (h + bz) / 2), "#111112", outline=0, coll=coll)
            sphere(f"bulb{i}{j}", 0.07, (bx, by - 1.6, bz), (1, 1, 1), None, mat=bulb, outline=0, segs=12, coll=coll)
    # low tiers down both sides, dark guests, a thin white light line on every step edge
    edge = toon("#FFFFFF", emission=5.0, name="ds_edge_light")
    tier = toon("#0C0C0E", rough=0.8, name="ds_tier")
    k = 0
    for sx in (1, -1):
        for row in range(3):
            x = sx * (4.2 + row * 0.85)
            z = 0.22 + row * 0.38
            box(f"tier{sx}{row}", (0.85, d - 6, z), (x, 0, z / 2), None, mat=tier, bevel=0, outline=0, coll=coll)
            box(f"tierline{sx}{row}", (0.02, d - 6, 0.025), (x - sx * 0.42, 0, z + 0.005), None, mat=edge, bevel=0, outline=0, coll=coll)
            y = -d / 2 + 3.6
            while y < d / 2 - 3.5:
                g = person(coll, f"guest{k}", x, y, yaw=-sx * 90, seated=True, seed=rnd.randint(0, 9999),
                           top=rnd.choice(["#0E0E10", "#16161A", "#1E1E22", "#0E0E10", "#2A2A30", "#E9E6DE"]))
                g.location.z = z - 0.45
                y += rnd.uniform(0.5, 0.62)
                k += 1
    # the opening's light bars: rows of thin white strips lying across the dark floor near the entrance
    for i in range(6):
        box(f"floorbar{i}", (rnd.uniform(1.6, 3.4), 0.04, 0.012), (rnd.uniform(-2.2, 2.2), by - 3.0 - i * 1.1, 0.006), None, mat=edge, bevel=0, outline=0, coll=coll)
    # London kids standing in a clump at the far end, skinny black, messy hair
    for i in range(14):
        person(coll, f"kid{i}", rnd.uniform(-6.6, -3.6), rnd.uniform(by - 4.5, by - 1.2), yaw=rnd.uniform(-120, -60), seed=5000 + i,
               top=rnd.choice(["#0E0E10", "#1A1A1E", "#3A2A22", "#EDEBE4"]))
    # models: some stepping out of the opening, some waiting in its glow
    walkers = [(-1.4, by - 2.6, 0), (1.4, by - 5.0, 180), (0.0, by - 0.8, 0)]
    for i, (mx, my, yaw) in enumerate(walkers):
        _ds_model(coll, f"look{i}", mx, my, yaw, DS_LOOKS[(i + int(opts.get("seed", 0))) % len(DS_LOOKS)], 800 + i)
    pr = {}
    lights(sky="#020203", ambient=0.06, sun_color="#C8D4FF", sun_energy=0.15, sun_angle=(60, 0, 20), fill=False)
    area_light("back_haze", (0, by - 1.5, 4.5), energy=900, size=10, color="#C9D6FF", rot=(math.radians(-80), 0, 0))
    area_light("front_soft", (0, -d / 2 - 1.0, 3.2), energy=900, size=6, color="#E6ECFF", rot=(math.radians(72), 0, 0))
    return {
        "marks": {"center": (0, -1.0, 0), "runway_start": (-1.4, by - 2.2, 0), "runway_mid": (-1.4, 2.0, 0), "runway_end": (-1.4, -7.0, 0),
                  "lane2": (1.4, 3.0, 0), "back": (0, 4.0, 0), "front": (0, -4.0, 0), "host": (1.6, -5.2, -12), "left": (-2.4, -2.0, 0),
                  "right": (2.4, -2.0, 0), "entrance": (0, by - 0.8, 0), "exit": (0, by - 0.8, 180)},
        "surfaces": {"floor": (0.4, -1.0, 0)}, "seats": {}, "props": pr,
        "camera": {"wide": (0, -d / 2 + 1.0, 1.7), "target": (0, 4.0, 1.4)},
    }


def ds_backstage(coll, opts):
    """Backstage at the SS06 show: a long make-up counter under a mirror ringed with bare bulbs,
    Polaroids of every look taped along the glass, hairspray cans, combs, pomade tins, brushes and
    a hair dryer; rails of black suits with skinny ties; porkpie hats on a shelf; red suspenders
    hanging on hooks; a steamer; a look board of Polaroids; cables taped to the floor; models getting
    their hair done. rack 'glitter_hero' adds a hard spot from above to make glitter flash."""
    rnd = random.Random(opts.get("seed", 45))
    w, d, h = 7.0, 6.0, 3.2
    plane("floor", w, d + 4, (0, -2, 0), mat=toon("#3A3A3E", pattern="concrete", scale=0.8, rough=0.5, name="bs_floor"), coll=coll)
    wall = toon("#2A2A2E", pattern="plaster", contrast=0.15, name="bs_wall")
    plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=wall, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 4, h, (sx * w / 2, -2, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=wall, coll=coll)
    plane("ceiling", w, d + 4, (0, -2, h), (math.pi, 0, 0), mat=toon("#1A1A1C", name="bs_ceiling"), coll=coll)
    # make-up counter and the long mirror along the back wall
    cy = d / 2 - 0.35
    box("counter", (5.2, 0.6, 0.06), (0, cy, 0.85), "#EDEBE4", bevel=0.01, outline=0.003, coll=coll)
    box("counter_body", (5.2, 0.55, 0.82), (0, cy + 0.02, 0.41), "#1A1A1C", bevel=0.01, outline=0.003, coll=coll)
    box("mirror", (5.0, 0.02, 1.1), (0, d / 2 - 0.04, 1.55), None, mat=toon("#9FB0C0", metallic=1.0, rough=0.04, name="bs_mirror"), bevel=0, outline=0.003, coll=coll)
    bulb = toon("#FFF1D6", emission=7.0, name="bs_bulb")
    for i in range(17):  # bulbs along the top and both ends
        sphere(f"mbulb_t{i}", 0.045, (-2.45 + i * 0.306, d / 2 - 0.06, 2.15), (1, 1, 1), None, mat=bulb, outline=0, segs=10, coll=coll)
    for sx in (1, -1):
        for j in range(4):
            sphere(f"mbulb_{sx}{j}", 0.045, (sx * 2.55, d / 2 - 0.06, 1.1 + j * 0.3), (1, 1, 1), None, mat=bulb, outline=0, segs=10, coll=coll)
    for k in range(6):  # Polaroids of the looks taped along the mirror
        img = _ds_img(f"ds-polaroid{k}")
        if img:
            P.image_panel(f"pola{k}", img, width=0.16, loc=(-2.2 + k * 0.85 + rnd.uniform(-0.1, 0.1), d / 2 - 0.07, 1.98 - rnd.uniform(0, 0.1)), emission=0.15, coll=coll)
    # on the counter: hairspray cans, combs, pomade tins, brushes, a hair dryer, a coffee cup
    for k in range(7):
        x = -2.3 + k * 0.7 + rnd.uniform(-0.1, 0.1)
        cylinder(f"spray{k}", 0.035, 0.24, (x, cy - 0.1, 1.0), rnd.choice(["#C9CCD2", "#141416", "#B8954A"]), outline=0.002, coll=coll)
        cylinder(f"spray{k}_cap", 0.03, 0.04, (x, cy - 0.1, 1.14), "#F2F0EA", outline=0, coll=coll)
        box(f"comb{k}", (0.18, 0.03, 0.008), (x + 0.2, cy - 0.15, 0.89), "#141416", bevel=0.002, outline=0, coll=coll, rot=(0, 0, rnd.uniform(-0.5, 0.5)))
        cylinder(f"pomade{k}", 0.05, 0.04, (x + 0.25, cy + 0.05, 0.9), rnd.choice(["#C21F26", "#141416", "#E9E6DE"]), outline=0.002, coll=coll)
    box("dryer", (0.1, 0.24, 0.12), (1.6, cy - 0.05, 0.95), "#141416", bevel=0.03, outline=0.003, coll=coll)
    cylinder("cup", 0.045, 0.1, (-1.3, cy + 0.1, 0.93), "#F4F1EA", outline=0.002, coll=coll)
    for k in range(3):  # chairs at the counter
        box(f"chair{k}_seat", (0.45, 0.45, 0.06), (-1.6 + k * 1.6, cy - 0.75, 0.55), "#141416", bevel=0.01, outline=0.003, coll=coll)
        cylinder(f"chair{k}_post", 0.03, 0.52, (-1.6 + k * 1.6, cy - 0.75, 0.27), "#9FA6A8", outline=0, coll=coll)
    # models in the chairs having their hair done, hair stylists behind
    person(coll, "model_a", -1.6, cy - 0.75, yaw=180, seated=True, seed=301, top="#C21F26")
    person(coll, "model_b", 1.6, cy - 0.75, yaw=180, seated=True, seed=302, top="#EDEBE4")
    person(coll, "stylist_a", -1.25, cy - 1.15, yaw=200, seed=303, top="#0E0E10")
    # rails of black suits with skinny ties (left wall), red suspenders on hooks, hats on a shelf
    rail_x = -w / 2 + 0.6
    cylinder("rail", 0.02, 3.0, (rail_x, -0.6, 1.7), "#9FA6A8", rot=(math.pi / 2, 0, 0), outline=0.002, coll=coll)
    for sy in (-1, 1):
        cylinder(f"rail_leg{sy}", 0.02, 1.7, (rail_x, -0.6 + sy * 1.5, 0.85), "#9FA6A8", outline=0.002, coll=coll)
    for k in range(12):
        y = -2.0 + k * 0.24
        box(f"suit{k}", (0.42, 0.06, 0.8), (rail_x, y, 1.25), rnd.choice(["#141416", "#18181B", "#1E1E22", "#C9CCD4" if k == 7 else "#141416"]), bevel=0.02, outline=0.003, coll=coll, rot=(0, 0, math.pi / 2))
        box(f"suit{k}_tie", (0.025, 0.005, 0.32), (rail_x + 0.2, y, 1.4), "#F2F0EA" if k % 3 == 0 else "#C21F26", bevel=0, outline=0, coll=coll, rot=(0, 0, math.pi / 2))
    box("hat_shelf", (0.3, 2.2, 0.04), (w / 2 - 0.2, 0.3, 2.1), "#1A1A1C", bevel=0.005, outline=0.002, coll=coll)
    for k in range(6):
        y = -0.6 + k * 0.36
        cylinder(f"phat_brim{k}", 0.15, 0.012, (w / 2 - 0.22, y, 2.13), "#0D0D0F", outline=0.003, coll=coll)
        cylinder(f"phat_crown{k}", 0.1, 0.08, (w / 2 - 0.22, y, 2.18), "#0D0D0F", outline=0.003, coll=coll)
    for k in range(5):
        for sx in (-1, 1):
            box(f"brace{k}{sx}", (0.012, 0.025, 0.7), (w / 2 - 0.05, -1.6 + k * 0.25 + sx * 0.04, 1.3), "#C21F26", bevel=0, outline=0, coll=coll)
        cylinder(f"hook{k}", 0.01, 0.06, (w / 2 - 0.05, -1.6 + k * 0.25, 1.66), "#9FA6A8", rot=(0, math.pi / 2, 0), outline=0, coll=coll)
    # look board: a corkboard of Polaroids in order
    box("lookboard", (0.04, 1.6, 1.0), (w / 2 - 0.03, 1.8, 1.4), "#8A6A40", bevel=0.005, outline=0.003, coll=coll)
    for r in range(3):
        for c in range(5):
            img = _ds_img(f"ds-polaroid{(r * 5 + c) % 6}")
            if img:
                P.image_panel(f"lb{r}{c}", img, width=0.18, loc=(w / 2 - 0.06, 1.2 + c * 0.3, 1.72 - r * 0.32), rot=(math.pi / 2, 0, -math.pi / 2), emission=0.1, coll=coll)
    box("steamer", (0.3, 0.3, 0.5), (rail_x + 0.2, 1.4, 0.25), "#EDEBE4", bevel=0.03, outline=0.003, coll=coll)
    cylinder("steamer_pole", 0.015, 1.3, (rail_x + 0.2, 1.4, 1.1), "#9FA6A8", outline=0, coll=coll)
    for k in range(3):  # gaffer-taped cables across the floor
        box(f"cable{k}", (w - 1, 0.02, 0.01), (0, -1.5 + k * 0.9, 0.005), "#111112", bevel=0, outline=0, coll=coll, rot=(0, 0, rnd.uniform(-0.1, 0.1)))
        box(f"gaff{k}", (0.25, 0.06, 0.012), (rnd.uniform(-2, 2), -1.5 + k * 0.9, 0.006), "#2A2A2E", bevel=0, outline=0, coll=coll)
    pr = {}
    lights(sky="#101012", ambient=0.22, sun_color="#FFE6C4", sun_energy=0.4, sun_angle=(55, 0, 30), fill=False)
    area_light("mirror_glow", (0, d / 2 - 0.5, 2.1), energy=700, size=5, color="#FFE8C8", rot=(math.radians(-100), 0, 0))
    area_light("front_soft", (0.6, -3.0, 2.2), energy=600, size=3.5, color="#FFE6CC", rot=(math.radians(68), 0, 0))
    if opts.get("rack") == "glitter_hero":  # hard light straight above the centre mark: makes the glitter flash
        _spot(coll, "hero_top", (0.25, -0.9, 3.0), (0, -0.4, 0.35), energy=4200, color=(1.0, 0.97, 0.92), size_deg=30, blend=0.25)
        _spot(coll, "hero_side", (-1.8, -1.8, 1.4), (0, -0.4, 0.45), energy=900, color=(0.9, 0.95, 1.0), size_deg=22, blend=0.3)
    return {
        "marks": {"center": (0, -0.4, 0), "mirror": (0, cy - 1.05, 180), "rail": (rail_x + 0.9, -0.6, -90), "board": (w / 2 - 1.0, 1.6, 90),
                  "left": (-0.9, -0.6, 10), "right": (0.9, -0.6, -10), "front": (0, -1.5, 0), "entrance": (-2.0, -3.5, 0)},
        "surfaces": {"counter": (0.5, cy - 0.15, 0.88), "floor": (0.3, -0.5, 0)},
        "seats": {}, "props": pr,
        "camera": {"wide": (0.2, -4.0, 1.6), "target": (0, 1.0, 1.2)},
    }


def ds_pub_gig(coll, opts):
    """An East London pub back room on a gig night (the scene SS06 came from): oxblood walls and a
    nicotine-yellow ceiling with exposed pipes, fairy lights, a long bar with beer taps, optics and
    pint glasses, gig posters plastered everywhere, a low corner stage with a battered drum kit, two
    stacked amps, mic stands and a band of skinny kids, a packed crowd in skinny black jeans and
    tight blazers, a sticky patterned carpet, a merch table, a fruit machine glowing in the corner."""
    rnd = random.Random(opts.get("seed", 2005))
    w, d, h = 8.0, 9.0, 3.0
    plane("floor", w, d + 4, (0, -2, 0), mat=toon("#4A1F22", pattern="tiles", scale=4.0, rough=0.7, name="pub_carpet"), coll=coll)
    wall = toon("#5A1E22", pattern="plaster", contrast=0.2, rough=0.8, name="pub_oxblood")
    plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=wall, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 4, h, (sx * w / 2, -2, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=wall, coll=coll)
        box(f"dado{sx}", (0.04, d + 4, 1.0), (sx * (w / 2 - 0.02), -2, 0.5), "#2A1410", bevel=0, outline=0, coll=coll)
    plane("ceiling", w, d + 4, (0, -2, h), (math.pi, 0, 0), mat=toon("#C9B27A", pattern="plaster", name="pub_ceiling"), coll=coll)
    for k in range(3):
        cylinder(f"pipe{k}", 0.06, d + 4, (-2.5 + k * 2.4, -2, h - 0.15), "#7A6A50", rot=(math.pi / 2, 0, 0), outline=0.003, coll=coll)
    fairy = [toon(c, emission=5.0, name=f"fairy_{c}") for c in ("#FFD27A", "#FF8A8A", "#8AC8FF", "#FFF1C4")]
    for line in range(4):  # fairy lights sagging across the room
        x0 = -w / 2 + 0.6 + line * 2.2
        for t in range(24):
            yy = -4.5 + t * 0.4
            sphere(f"fairy{line}_{t}", 0.025, (x0 + 0.3 * math.sin(t * 0.7), yy, h - 0.25 - 0.18 * math.sin(math.pi * (t % 12) / 12)), (1, 1, 1), None, mat=fairy[t % 4], outline=0, segs=8, coll=coll)
    # posters plastered over the side walls
    for k in range(26):
        img = _ds_img(f"ds-poster{k % 5}")
        sx = 1 if k % 2 else -1
        if img:
            P.image_panel(f"poster{k}", img, width=0.42, loc=(sx * (w / 2 - 0.02), -4.0 + (k // 2) * 0.62 + rnd.uniform(-0.1, 0.1), 1.55 + rnd.uniform(-0.2, 0.5)),
                          rot=(math.pi / 2, 0, -sx * math.pi / 2), emission=0.1, coll=coll)
    # the bar along the right wall: taps, optics, glasses
    bx = w / 2 - 0.7
    box("bar", (0.6, 4.0, 1.05), (bx, -1.5, 0.52), None, mat=toon("#3A2214", pattern="wood", rough=0.4, name="pub_bar_wood"), bevel=0.02, outline=0.003, coll=coll)
    box("bar_top", (0.7, 4.1, 0.05), (bx, -1.5, 1.07), "#2A1810", bevel=0.01, outline=0.002, coll=coll)
    brass = toon("#C9A04A", metallic=0.9, rough=0.25, name="pub_brass")
    for k in range(5):
        cylinder(f"tap{k}", 0.02, 0.3, (bx - 0.15, -2.6 + k * 0.35, 1.25), None, mat=brass, outline=0, coll=coll)
        box(f"tap{k}_handle", (0.04, 0.04, 0.14), (bx - 0.15, -2.6 + k * 0.35, 1.45), rnd.choice(["#141416", "#C21F26", "#E9E6DE", "#2B3A67"]), bevel=0.01, outline=0, coll=coll)
    for k in range(10):
        cylinder(f"optic{k}", 0.04, 0.22, (w / 2 - 0.05, -3.2 + k * 0.32, 1.85), rnd.choice(["#C9A04A", "#7A3A1A", "#E9E6DE", "#3C6A3A"]), outline=0.002, coll=coll)
    glass = toon("#E8D9A8", rough=0.1, name="pub_pint")
    for k in range(7):
        cylinder(f"pint{k}", 0.04, 0.15, (bx - 0.2 + rnd.uniform(-0.05, 0.05), -3.2 + k * 0.5, 1.17), None, mat=glass, outline=0.002, coll=coll)
    # fruit machine glowing in the corner
    box("fruit", (0.6, 0.55, 1.7), (-w / 2 + 0.45, -4.2, 0.85), "#2B3A67", bevel=0.03, outline=0.004, coll=coll)
    box("fruit_screen", (0.02, 0.45, 0.55), (-w / 2 + 0.76, -4.2, 1.3), None, mat=toon("#FFC85A", emission=3.0, name="fruit_glow"), bevel=0, outline=0, coll=coll)
    # low corner stage at the back: drum kit, amps, mic stands, a band of skinny kids
    sy = d / 2 - 1.2
    box("stage", (4.2, 2.2, 0.35), (-0.6, sy, 0.175), "#1A1A1C", bevel=0.01, outline=0.004, coll=coll)
    for k in range(2):
        box(f"amp{k}", (0.7, 0.4, 0.6), (-2.3 + k * 3.4, sy + 0.7, 0.65), "#141416", bevel=0.02, outline=0.004, coll=coll)
        box(f"amp{k}_top", (0.7, 0.4, 0.35), (-2.3 + k * 3.4, sy + 0.7, 1.12), "#141416", bevel=0.02, outline=0.004, coll=coll)
        box(f"amp{k}_grill", (0.6, 0.01, 0.5), (-2.3 + k * 3.4, sy + 0.49, 0.65), "#3A3328", bevel=0, outline=0, coll=coll)
    for k, (dx, r) in enumerate(((0, 0.28), (0.45, 0.17), (-0.45, 0.17), (0.3, 0.14))):
        cylinder(f"drum{k}", r, 0.3 if k == 0 else 0.18, (-0.6 + dx, sy + 0.55, 0.55 if k == 0 else 0.85), "#E9E6DE" if k == 0 else "#7A1E22", rot=(math.pi / 2, 0, 0) if k == 0 else (0, 0, 0), outline=0.003, coll=coll)
    for k in range(2):
        cylinder(f"cymbal{k}", 0.2, 0.01, (-0.6 + (k - 0.5) * 1.0, sy + 0.45, 1.25), None, mat=brass, outline=0, coll=coll)
    for k, mx in enumerate((-1.8, -0.6, 0.6)):
        cylinder(f"mic{k}", 0.012, 1.45, (mx, sy - 0.6, 1.07), "#111112", outline=0, coll=coll)
        sphere(f"mic{k}_head", 0.03, (mx, sy - 0.65, 1.8), (1, 1, 1.4), "#9FA6A8", outline=0, coll=coll)
    for k, mx in enumerate((-1.8, 0.6, -0.6)):
        b = person(coll, f"band{k}", mx, sy - 0.2 + (0.6 if k == 2 else 0), yaw=0, seed=900 + k, top=rnd.choice(["#0E0E10", "#EDEBE4", "#1A1A1E"]))
        b.location.z = 0.35
        _ds_kit(coll, b, f"band{k}", ("hat",) if k == 0 else ())
    # stage lights: a red and a blue par on the ceiling bar
    _spot(coll, "par_red", (-2.0, sy - 1.6, h - 0.2), (-1.0, sy, 0.9), energy=900, color=(1.0, 0.25, 0.25), size_deg=40, blend=0.5)
    _spot(coll, "par_blue", (1.2, sy - 1.6, h - 0.2), (0.0, sy, 0.9), energy=800, color=(0.35, 0.5, 1.0), size_deg=40, blend=0.5)
    # packed crowd in front of the stage, facing it
    for i in range(28):
        x, y = rnd.uniform(-3.0, 2.2), rnd.uniform(-0.1, sy - 1.4)
        if abs(x) < 0.7 and y < 0.5:
            continue  # leave a gap for the host; the camera side stays clear
        person(coll, f"crowd{i}", x, y, yaw=180 + rnd.uniform(-25, 25), seed=6000 + i, top=rnd.choice(["#0E0E10", "#1A1A1E", "#2A2A30", "#EDEBE4", "#3A2A22"]))
    # merch table by the door
    box("merch", (1.2, 0.6, 0.75), (-2.6, -3.0, 0.375), "#1A1A1C", bevel=0.01, outline=0.003, coll=coll)
    for k in range(4):
        box(f"merch_tee{k}", (0.25, 0.3, 0.02), (-3.0 + k * 0.28, -3.0, 0.77), rnd.choice(["#141416", "#EDEBE4", "#C21F26"]), bevel=0.005, outline=0, coll=coll)
    pr = {}
    lights(sky="#120A08", ambient=0.22, sun_color="#FFC890", sun_energy=0.4, sun_angle=(60, 0, 30), fill=False)
    area_light("room_warm", (0, -1.5, h - 0.2), energy=900, size=6, color="#FFC890", rot=(math.pi, 0, 0))
    area_light("front_fill", (0.3, -4.5, 1.8), energy=500, size=3, color="#FFD8B0", rot=(math.radians(70), 0, 0))
    return {
        "marks": {"center": (0, -0.6, 0), "crowd": (0, -0.6, 180), "stage": (-0.6, sy - 0.9, 180), "bar": (bx - 0.6, -1.5, 90),
                  "left": (-0.8, -1.0, 10), "right": (0.8, -1.0, -10), "front": (0, -2.4, 0), "entrance": (-1.5, -4.5, 0)},
        "surfaces": {"bar": (bx, -1.5, 1.1), "floor": (0.3, -0.5, 0)},
        "seats": {}, "props": pr,
        "camera": {"wide": (0.2, -5.0, 1.6), "target": (-0.3, 1.5, 1.3)},
    }


def ds_photo_studio(coll, opts):
    """A photographer's black-and-white studio (Slimane shot the London scene himself): a curved
    white cyclorama under big softboxes; a long black wall pinned with contact sheets and large grainy
    prints of skinny musicians; a light table with loupe and negatives; a camera on a tripod and
    another on a stool; a red darkroom bulb over a doorway; stacked print boxes; a rolling stool."""
    rnd = random.Random(opts.get("seed", 7))
    w, d, h = 7.0, 6.0, 3.6
    plane("floor", w, d + 4, (0, -2, 0), mat=toon("#ECEBE6", rough=0.35, name="cyc_floor"), coll=coll)
    plane("ceiling", w, d + 4, (0, -2, h), (math.pi, 0, 0), mat=toon("#202022", name="studio_ceiling"), coll=coll)
    # the cyc: white back wall with a curved cove into the floor
    plane("cyc_back", 4.4, h, (1.2, d / 2, h / 2), (math.pi / 2, 0, 0), mat=toon("#F2F1EC", rough=0.6, name="cyc_white"), coll=coll)
    cylinder("cove", 0.5, 4.4, (1.2, d / 2 - 0.5, 0.5), None, mat=toon("#F2F1EC", name="cyc_white"), rot=(0, math.pi / 2, 0), outline=0, coll=coll)
    # the black wall of prints (left)
    bw = toon("#121214", rough=0.9, name="studio_black_wall")
    plane("wall_left", d + 4, h, (-w / 2, -2, h / 2), (math.pi / 2, 0, math.pi / 2), mat=bw, coll=coll)
    plane("wall_back_left", 2.6, h, (-w / 2 + 1.3, d / 2, h / 2), (math.pi / 2, 0, 0), mat=bw, coll=coll)
    plane("wall_right", d + 4, h, (w / 2, -2, h / 2), (math.pi / 2, 0, -math.pi / 2), mat=toon("#2A2A2C", name="studio_grey"), coll=coll)
    for k in range(18):  # contact sheets and big prints pinned in a loose grid on the black wall
        r, c = k // 6, k % 6
        name = f"ds-contact{k % 2}" if (r + c) % 3 else f"ds-print{k % 4}"
        img = _ds_img(name)
        if img:
            P.image_panel(f"wallprint{k}", img, width=0.55 if "contact" in name else 0.42, loc=(-w / 2 + 0.02, -2.4 + c * 0.75 + rnd.uniform(-0.05, 0.05), 2.65 - r * 0.72 + rnd.uniform(-0.04, 0.04)),
                          rot=(math.pi / 2, 0, -math.pi / 2), emission=0.12, coll=coll)
            box(f"pin{k}", (0.02, 0.02, 0.02), (-w / 2 + 0.03, -2.4 + c * 0.75, 2.65 - r * 0.72 + 0.27), "#C21F26", bevel=0.005, outline=0, coll=coll)
    for k in range(4):  # back-left wall: four big framed prints
        img = _ds_img(f"ds-print{k}")
        if img:
            box(f"frame{k}", (0.58, 0.03, 0.75), (-w / 2 + 0.4 + (k % 2) * 0.75 + 0.15, d / 2 - 0.03, 2.4 - (k // 2) * 0.95), "#0A0A0B", bevel=0.005, outline=0.002, coll=coll)
            P.image_panel(f"bigprint{k}", img, width=0.5, loc=(-w / 2 + 0.4 + (k % 2) * 0.75 + 0.15, d / 2 - 0.05, 2.4 - (k // 2) * 0.95), emission=0.15, coll=coll)
    # softboxes on stands
    for k, (sx, sy_) in enumerate(((-1.2, 1.9), (3.0, 1.5))):
        cylinder(f"stand{k}", 0.02, 2.0, (sx, sy_, 1.0), "#141416", outline=0, coll=coll)
        box(f"softbox{k}", (0.9, 0.25, 1.1), (sx, sy_, 2.3), "#141416", bevel=0.02, outline=0.003, coll=coll, rot=(0.25, 0, (1 if k else -1) * 0.5))
        box(f"softbox{k}_face", (0.82, 0.02, 1.02), (sx, sy_ - 0.13, 2.3), None, mat=toon("#FFFFFF", emission=2.5, name="softbox_face"), bevel=0, outline=0, coll=coll, rot=(0.25, 0, (1 if k else -1) * 0.5))
    # light table with negatives and a loupe
    box("lighttable", (1.3, 0.7, 0.05), (-2.6, 0.0, 0.92), None, mat=toon("#F4F7FF", emission=2.2, name="lighttable_glow"), bevel=0.01, outline=0.003, coll=coll)
    box("lighttable_body", (1.3, 0.7, 0.88), (-2.6, 0.0, 0.44), "#1A1A1C", bevel=0.01, outline=0.003, coll=coll)
    for k in range(5):
        box(f"neg{k}", (0.9, 0.05, 0.004), (-2.6, -0.25 + k * 0.12, 0.952), "#3A2A1A", bevel=0, outline=0, coll=coll, rot=(0, 0, rnd.uniform(-0.05, 0.05)))
    cylinder("loupe", 0.035, 0.06, (-2.2, 0.1, 0.98), "#141416", outline=0.002, coll=coll)
    # camera on a tripod facing the cyc, another on a stool
    tx, ty = 2.9, -0.6
    for sx in (-1, 0, 1):
        cylinder(f"tripod{sx}", 0.012, 1.4, (tx + sx * 0.18, ty + abs(sx) * 0.1, 0.65), "#141416", rot=(sx * 0.15, 0, 0), outline=0, coll=coll)
    box("camera_body", (0.16, 0.1, 0.11), (tx, ty, 1.42), "#141416", bevel=0.01, outline=0.003, coll=coll, rot=(0, 0, 0.6))
    cylinder("camera_lens", 0.04, 0.1, (tx - 0.06, ty + 0.08, 1.42), "#2A2A30", rot=(math.pi / 2, 0, 0.6), outline=0.002, coll=coll)
    cylinder("stool_seat", 0.18, 0.04, (-1.6, 1.4, 0.62), "#141416", outline=0.003, coll=coll)
    cylinder("stool_leg", 0.025, 0.6, (-1.6, 1.4, 0.3), "#9FA6A8", outline=0, coll=coll)
    box("stool_cam", (0.15, 0.09, 0.1), (-1.6, 1.4, 0.7), "#141416", bevel=0.01, outline=0.003, coll=coll)
    for k in range(4):  # stacked print boxes
        box(f"printbox{k}", (0.45, 0.35, 0.1), (-w / 2 + 0.4, 2.3, 0.05 + k * 0.105), rnd.choice(["#141416", "#E9E6DE", "#2A2A30"]), bevel=0.005, outline=0.002, coll=coll)
    # darkroom doorway with a red bulb (right wall)
    box("darkroom_door", (0.04, 0.9, 2.1), (w / 2 - 0.02, 1.6, 1.05), "#0A0A0B", bevel=0, outline=0.002, coll=coll)
    sphere("red_bulb", 0.07, (w / 2 - 0.1, 1.6, 2.35), (1, 1, 1.2), None, mat=toon("#FF2A1A", emission=8.0, name="darkroom_red"), outline=0, coll=coll)
    pr = {}
    lights(sky="#1A1A1C", ambient=0.22, sun_color="#FFFFFF", sun_energy=0.4, sun_angle=(55, 0, -30), fill=False)
    area_light("key_soft", (-1.2, 1.6, 2.4), energy=650, size=1.8, color="#FFFFFF", rot=(math.radians(60), 0, math.radians(-30)))
    area_light("cyc_wash", (1.2, d / 2 - 2.0, h - 0.2), energy=450, size=4, color="#FFFFFF", rot=(math.radians(-30), 0, 0))
    area_light("front_fill", (0.3, -3.5, 1.8), energy=500, size=3, color="#F4F4F4", rot=(math.radians(70), 0, 0))
    return {
        "marks": {"center": (0.6, 0.4, 0), "cyc": (1.2, 1.6, 0), "wall": (-2.4, -0.8, 90), "table": (-2.6, -0.6, 0),
                  "left": (-0.6, -0.4, 10), "right": (1.6, -0.4, -10), "front": (0.6, -1.4, 0), "entrance": (-1.5, -3.5, 0)},
        "surfaces": {"table": (-2.6, 0.0, 0.95), "floor": (0.3, -0.5, 0)},
        "seats": {}, "props": pr,
        "camera": {"wide": (0.3, -4.2, 1.6), "target": (0, 1.0, 1.3)},
    }


def _haussmann(coll, name, x0, length, sx, rnd, lit):
    """A run of Haussmann façades along one side of the street (front faces -sx direction)."""
    stone = toon("#D8CDB4", pattern="plaster", contrast=0.12, rough=0.8, name="hm_stone")
    iron = toon("#141416", metallic=0.4, rough=0.5, name="hm_iron")
    zinc = toon("#7E868E", metallic=0.5, rough=0.4, name="hm_zinc")
    win = toon("#FFD9A0", emission=2.2 if lit else 0.2, name=f"hm_window_{lit}")
    dark = toon("#1E2230", emission=0.15, name="hm_window_dark")
    fx = x0 - sx * 0.0
    box(f"{name}_mass", (1.2, length, 17.0), (fx + sx * 0.6, 0, 8.5), None, mat=stone, bevel=0, outline=0.003, coll=coll)
    face = fx - sx * 0.01
    for f in range(6):  # ground floor shops, then five storeys
        z = 1.6 + f * 2.75 if f else 1.5
        for b in range(int(length / 1.7)):
            y = -length / 2 + 0.85 + b * 1.7
            if f == 0:
                box(f"{name}_shop{b}", (0.06, 1.4, 2.4), (face, y, 1.3), None, mat=toon(rnd.choice(["#FFE2B0", "#FFD9A0", "#E9F1FF"]), emission=1.6 if lit else 0.3, name=f"hm_shop_{b % 3}_{lit}"), bevel=0, outline=0.002, coll=coll)
                continue
            box(f"{name}_w{f}{b}", (0.05, 0.75, 1.65), (face, y, z + 1.0), None, mat=win if rnd.random() < 0.45 else dark, bevel=0, outline=0.002, coll=coll)
            box(f"{name}_sill{f}{b}", (0.18, 0.95, 0.08), (face - sx * 0.05, y, z + 0.12), None, mat=stone, bevel=0.01, outline=0, coll=coll)
            if f in (2, 5) or rnd.random() < 0.25:  # wrought-iron balcony rails
                box(f"{name}_rail{f}{b}", (0.03, 1.1 if f not in (2, 5) else 1.7, 0.45), (face - sx * 0.3, y, z + 0.45), None, mat=iron, bevel=0, outline=0, coll=coll)
                for p_ in range(7):
                    box(f"{name}_bal{f}{b}{p_}", (0.02, 0.015, 0.42), (face - sx * 0.3, y - 0.5 + p_ * 0.16, z + 0.43), None, mat=iron, bevel=0, outline=0, coll=coll)
                box(f"{name}_ledge{f}{b}", (0.35, 1.2 if f not in (2, 5) else 1.7, 0.06), (face - sx * 0.17, y, z + 0.2), None, mat=stone, bevel=0, outline=0, coll=coll)
        box(f"{name}_cornice{f}", (0.25, length, 0.12), (face - sx * 0.1, 0, z + 2.5 if f else 2.75), None, mat=stone, bevel=0.02, outline=0, coll=coll)
    # mansard zinc roof with dormers and chimney pots
    box(f"{name}_roof", (1.6, length, 2.0), (fx + sx * 0.7, 0, 17.8), None, mat=zinc, bevel=0.1, outline=0.003, coll=coll, rot=(0, sx * 0.35, 0))
    for b in range(int(length / 3.4)):
        y = -length / 2 + 1.7 + b * 3.4
        box(f"{name}_dormer{b}", (0.6, 0.8, 0.9), (face + sx * 0.15, y, 17.6), None, mat=zinc, bevel=0.05, outline=0.002, coll=coll)
        box(f"{name}_dormer_w{b}", (0.03, 0.5, 0.55), (face - sx * 0.16, y, 17.55), None, mat=win if rnd.random() < 0.5 else dark, bevel=0, outline=0, coll=coll)
        for c_ in range(3):
            cylinder(f"{name}_pot{b}{c_}", 0.07, 0.4, (fx + sx * 0.9, y + 0.6 + c_ * 0.18, 19.0), "#B0533A", outline=0.002, coll=coll)


def ds_paris_night(coll, opts):
    """A Paris street at night (the Right Bank, where Dior lives): cream Haussmann façades with
    wrought-iron balconies, mansard zinc roofs with dormers and chimney pots; a corner café with a
    red awning, rattan chairs and round marble tables; wet cobbles mirroring the lamps; ornate lamp
    posts, a green advertising column, a Wallace drinking fountain, plane trees, a parked scooter and
    a boutique window of slim black suits."""
    rnd = random.Random(opts.get("seed", 75008))
    tod = opts.get("timeOfDay", "night")
    lit = tod in ("evening", "night", "sunset")
    L, W = 34.0, 9.0
    plane("street", W, L, (0, 0, 0), mat=toon("#3A3B40", pattern="tiles", scale=6.0, rough=0.12, contrast=0.3, name="wet_cobbles"), coll=coll)
    for sx in (1, -1):  # pavements and kerbs
        box(f"pavement{sx}", (2.2, L, 0.15), (sx * (W / 2 - 1.1), 0, 0.075), None, mat=toon("#8A8478", pattern="tiles", scale=2.0, rough=0.4, name="pavement"), bevel=0, outline=0.002, coll=coll)
        _haussmann(coll, f"hm{sx}", sx * W / 2, L, sx, rnd, lit)
    # café on the right: red awning, tables, rattan chairs, glowing front
    cx = W / 2 - 0.05
    box("awning", (1.6, 6.0, 0.08), (cx - 0.8, -1.0, 2.7), "#8A1C22", bevel=0.01, outline=0.003, coll=coll, rot=(0, 0.28, 0))
    box("awning_valance", (0.02, 6.0, 0.28), (cx - 1.58, -1.0, 2.38), "#8A1C22", bevel=0, outline=0.002, coll=coll)
    rattan = toon("#B8834A", pattern="canvas", scale=3.0, rough=0.7, name="rattan")
    for k in range(6):
        ty = -3.4 + k * 1.0
        cylinder(f"table{k}", 0.3, 0.03, (cx - 1.3, ty, 0.88), "#E9E4D8", outline=0.002, coll=coll)
        cylinder(f"table{k}_leg", 0.025, 0.72, (cx - 1.3, ty, 0.51), "#141416", outline=0, coll=coll)
        for side in (-1, 1):
            box(f"chair{k}{side}", (0.4, 0.4, 0.05), (cx - 1.3 + side * 0.45, ty, 0.6), None, mat=rattan, bevel=0.02, outline=0.002, coll=coll)
            box(f"chair{k}{side}_back", (0.05, 0.4, 0.45), (cx - 1.3 + side * 0.66, ty, 0.85), None, mat=rattan, bevel=0.02, outline=0.002, coll=coll)
        if k % 2 == 0:
            cylinder(f"glass{k}", 0.03, 0.1, (cx - 1.3, ty + 0.1, 0.95), "#C21F26", outline=0, coll=coll)
    # café patrons in silhouette
    for k in range(4):
        person(coll, f"patron{k}", cx - 1.3 + (0.45 if k % 2 else -0.45), -3.4 + k * 2.0, yaw=90 if k % 2 else -90, seated=True, seed=7500 + k)
    # boutique window on the left: slim black suits on forms, glowing
    bxw = -W / 2 + 0.05
    for k in range(3):
        y = 3.0 + k * 0.8
        cylinder(f"form{k}_pole", 0.015, 1.0, (bxw + 0.6, y, 0.65), "#9FA6A8", outline=0, coll=coll)
        capsule(f"form{k}_suit", 0.17, 0.6, (bxw + 0.6, y, 1.75), "#141416", outline=0.003, coll=coll, r2=0.13)
        box(f"form{k}_tie", (0.03, 0.01, 0.35), (bxw + 0.78, y, 1.55), "#F2F0EA", bevel=0, outline=0, coll=coll)
    # lamp posts, advertising column, Wallace fountain, plane trees, a scooter
    iron = toon("#1E2A22", metallic=0.4, rough=0.5, name="lamp_green")
    glow = toon("#FFDCA0", emission=7.0 if lit else 0.5, name=f"lamp_glow_{lit}")
    for k in range(5):
        for sx in (1, -1):
            lx, ly = sx * (W / 2 - 2.0), -12 + k * 6.0 + (sx > 0) * 3.0
            cylinder(f"lamp{k}{sx}", 0.07, 4.0, (lx, ly, 2.0), None, mat=iron, outline=0.003, coll=coll)
            cylinder(f"lamp{k}{sx}_base", 0.16, 0.6, (lx, ly, 0.3), None, mat=iron, outline=0.003, coll=coll)
            cone(f"lamp{k}{sx}_cap", 0.28, 0.3, (lx, ly, 4.55), None, coll=coll, mat=iron)
            box(f"lamp{k}{sx}_lantern", (0.3, 0.3, 0.45), (lx, ly, 4.2), None, mat=glow, bevel=0.03, outline=0.003, coll=coll)
            if lit:
                _spot(coll, f"lamp{k}{sx}_light", (lx, ly, 4.0), (lx - sx * 0.8, ly, 0), energy=1100, color=(1.0, 0.82, 0.55), size_deg=95, blend=0.8)
    cylinder("morris_column", 0.55, 3.0, (-W / 2 + 1.4, -5.5, 1.65), "#2E4A34", outline=0.004, coll=coll)
    cone("morris_dome", 0.62, 0.6, (-W / 2 + 1.4, -5.5, 3.45), "#2E4A34", coll=coll)
    for k in range(4):  # posters around the column (no text)
        img = _ds_img(f"ds-poster{k}")
        if img:
            a = k * math.pi / 2
            P.image_panel(f"col_poster{k}", img, width=0.5, loc=(-W / 2 + 1.4 + 0.56 * math.cos(a), -5.5 + 0.56 * math.sin(a), 1.9), rot=(math.pi / 2, 0, a + math.pi / 2), emission=0.2, coll=coll)
    cylinder("fountain_base", 0.3, 0.5, (W / 2 - 1.6, 4.5, 0.4), "#1E4A30", outline=0.003, coll=coll)
    for k in range(4):
        a = k * math.pi / 2
        capsule(f"fountain_fig{k}", 0.08, 0.9, (W / 2 - 1.6 + 0.2 * math.cos(a), 4.5 + 0.2 * math.sin(a), 1.6), "#1E4A30", outline=0.003, coll=coll)
    sphere("fountain_dome", 0.32, (W / 2 - 1.6, 4.5, 1.75), (1, 1, 0.6), "#1E4A30", outline=0.003, coll=coll)
    for k in range(4):
        tx, ty = (-W / 2 + 1.2, -9 + k * 6) if k % 2 else (W / 2 - 1.2, -12 + k * 6)
        cylinder(f"plane_tree{k}", 0.16, 4.2, (tx, ty, 2.1), "#8A7A60", outline=0.003, coll=coll)
        for j in range(4):
            sphere(f"plane_tree{k}_crown{j}", rnd.uniform(1.0, 1.4), (tx + rnd.uniform(-0.6, 0.6), ty + rnd.uniform(-0.6, 0.6), 4.8 + rnd.uniform(0, 0.8)), (1, 1, 0.8), "#3E5A2E", outline=0.003, coll=coll)
        cylinder(f"plane_tree{k}_grate", 0.6, 0.02, (tx, ty, 0.16), "#141416", outline=0, coll=coll)
    # scooter at the kerb
    sxp, syp = W / 2 - 2.6, 1.6
    for wy in (-0.45, 0.45):
        torus(f"scooter_w{wy}", 0.18, 0.06, (sxp, syp + wy, 0.24), "#141416", rot=(0, math.pi / 2, 0), coll=coll, outline=0)
    box("scooter_body", (0.35, 0.7, 0.35), (sxp, syp + 0.1, 0.5), "#E9E4D8", bevel=0.08, outline=0.003, coll=coll)
    box("scooter_shield", (0.35, 0.08, 0.55), (sxp, syp - 0.35, 0.75), "#E9E4D8", bevel=0.05, outline=0.003, coll=coll)
    box("scooter_seat", (0.25, 0.5, 0.08), (sxp, syp + 0.2, 0.72), "#3A2214", bevel=0.03, outline=0.002, coll=coll)
    cylinder("scooter_bar", 0.02, 0.6, (sxp, syp - 0.38, 1.05), "#9FA6A8", rot=(0, math.pi / 2, 0), outline=0, coll=coll)
    pr = {}
    if lit:
        lights(sky="#0A1024", ambient=0.22, sun_color="#9FB2FF", sun_energy=0.35, sun_angle=(55, 0, 20), fill=False)
        area_light("cafe_spill", (cx - 1.0, -1.0, 2.2), energy=900, size=5, color="#FFD39A", rot=(0, math.radians(-90), 0))
        area_light("front_fill", (0, -7, 2.4), energy=700, size=4, color="#FFD9B0", rot=(math.radians(72), 0, 0))
        area_light("sky_glow", (0, 0, 14), energy=1600, size=20, color="#7F93D8", rot=(math.pi, 0, 0))
        for sx in (1, -1):  # warm uplight from the shopfronts and lamps grazing each facade
            area_light(f"facade_wash{sx}", (sx * (W / 2 - 2.5), 0, 1.0), energy=5200, size=26, color="#FFC98A", rot=(0, sx * math.radians(-60), 0))
            area_light(f"facade_top{sx}", (-sx * 1.0, 0, 9.0), energy=3600, size=24, color="#AEBBE8", rot=(0, sx * math.radians(70), 0))
    else:
        t = TIME_OF_DAY.get(tod, TIME_OF_DAY["day"])
        lights(sky=t["sky"], ambient=0.45, sun_color="#FFF4E0", sun_energy=2.6, sun_angle=(50, 0, 30), fill=True)
    return {
        "marks": {"center": (0.6, -1.0, 0), "cafe": (cx - 2.1, -1.0, -60), "rail": (cx - 2.2, -0.2, -20), "window": (bxw + 1.4, 3.8, 90),
                  "left": (-0.6, -1.2, 10), "right": (1.4, -1.2, -10), "front": (0.6, -2.6, 0), "back": (0.6, 4.0, 0), "entrance": (0.6, -7.0, 0), "exit": (0.6, 7.0, 180)},
        "surfaces": {"floor": (0.4, -1.0, 0)}, "seats": {}, "props": pr,
        "camera": {"wide": (0.6, -8.0, 1.7), "target": (0.6, 1.5, 1.6)},
    }



# ------------------------------------------------------------------ Dior Homme SS03 clawmark jeans

CL_PAIRS = ["blackclaw", "blackwax", "bluewax", "blueclaw", "grey"]


def _cl(name):
    return P._logo_img(name)


def _glass_mat():
    key = "ch_glass"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.9, 0.96, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["Alpha"].default_value = 0.12
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
    m.diffuse_color = (0.85, 0.92, 0.95, 0.2)
    return m


def _jeans_card(coll, name, pair, h, loc, rot=(0, 0, 0)):
    """One of the real pairs (cut-out photo) as a hanging/lying card."""
    p = _cl(f"cl-{pair}")
    if not p:
        return None
    c, _ = P._photo_card(name, p, h, coll)
    c.location = loc
    c.rotation_euler = rot
    return c


def _ch_model(coll, name, x, y, yaw, look, seed):
    """SS03 'Follow Me' looks from the footage: slim black jackets over white shirts, long black
    scarves draped to the thigh, skinny black ties, dark sunglasses, a red jacket, a grey satin suit,
    a black leather jacket, a sleeveless black waistcoat."""
    tops = {"jacket": "#121214", "red": "#8E1E22", "satin": "#8A8C90", "leather": "#0D0D0F", "vest": "#141416", "shirt": "#EEECE6"}
    top = next((tops[k] for k in tops if k in look), "#121214")
    root = person(coll, name, x, y, yaw=yaw, seed=seed, top=top, outfit=None)
    parts = []
    hip = 0.84
    if "satin" in look:
        for o in root.children:
            if "_torso" in o.name or "_arm" in o.name or "_leg" in o.name:
                o.data.materials.clear()
                o.data.materials.append(toon("#8A8C90", metallic=0.55, rough=0.22, name="ch_satin"))
    if "vest" in look or "shirt" in look:
        for o in root.children:
            if "_arm" in o.name:
                o.data.materials.clear()
                o.data.materials.append(toon("#EEECE6", name="ch_shirt"))
    if "jacket" in look or "vest" in look or "red" in look:  # white shirt showing at the open front
        parts.append(box(f"{name}_shirtfront", (0.09, 0.01, 0.3), (0, -0.148, hip + 0.5), "#F2F0EA", bevel=0, outline=0, coll=coll))
    if "tie" in look:
        parts.append(box(f"{name}_tie", (0.026, 0.01, 0.3), (0, -0.155, hip + 0.48), "#0B0B0C", bevel=0, outline=0, coll=coll))
    if "scarf" in look:  # long thin black scarf round the neck, both ends hanging to the thigh
        sm = toon("#0A0A0B", rough=0.7, name="ch_scarf")
        parts.append(torus(f"{name}_scarfring", 0.1, 0.025, (0, 0, hip + 0.66), mat=sm, coll=coll, outline=0))
        for sx, ln in ((1, 0.62), (-1, 0.48)):
            parts.append(box(f"{name}_scarf{sx}", (0.06, 0.02, ln), (sx * 0.05, -0.158, hip + 0.64 - ln / 2), None, mat=sm, bevel=0.004, outline=0.002, coll=coll, rot=(0, sx * 0.05, 0)))
    if "shades" in look:
        sh = toon("#050506", rough=0.1, metallic=0.4, name="ch_shades")
        for sx in (1, -1):
            parts.append(box(f"{name}_lens{sx}", (0.07, 0.01, 0.035), (sx * 0.045, -0.12, hip + 0.74), None, mat=sh, bevel=0.006, outline=0, coll=coll))
        parts.append(box(f"{name}_bridge", (0.03, 0.01, 0.008), (0, -0.122, hip + 0.75), None, mat=sh, bevel=0, outline=0, coll=coll))
    for o in parts:
        o.parent = root
    return root


CH_LOOKS = [("jacket", "scarf", "shades"), ("shirt", "tie"), ("red", "jacket"), ("satin",), ("leather",), ("vest", "scarf"),
            ("jacket", "tie"), ("jacket", "scarf"), ("shirt", "tie", "shades")]


def ch_ss03(coll, opts):
    """Dior Homme SS03 'Follow Me' (Paris, 2002), built from the AP show footage: a long dark hall;
    a pale grey floor crossed by thin dark channels holding rows of tiny white lights that run across
    it in stepped chevrons (all you see when the show opens in the dark); a plain pale grey back wall
    the models walk out from; guests on low benches right at floor level along both sides; a
    lighting truss of par cans overhead. rack 'lights_down' = the dark opening (only the floor
    lights glowing); otherwise the lights are up."""
    rnd = random.Random(opts.get("seed", 2003))
    dark = opts.get("rack") == "lights_down"
    w, d, h = 14.0, 30.0, 8.0
    black = toon("#0A0A0C", rough=0.9, name="ch_black")
    floor = toon("#BFC2C6", pattern="concrete", scale=0.6, rough=0.45, contrast=0.08, name="ch_ss03_floor")
    plane("floor", w, d + 16, (0, -8, 0), mat=floor, coll=coll)
    plane("ceiling", w, d + 16, (0, -8, h), (math.pi, 0, 0), mat=black, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 16, h, (sx * w / 2, -8, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=toon("#2A2B2F", pattern="plaster", contrast=0.1, name="ch_side"), coll=coll)
    plane("front_wall", w, h, (0, -d / 2 - 16, h / 2), (-math.pi / 2, 0, 0), mat=black, coll=coll)
    by = d / 2
    plane("back_wall", w, h, (0, by, h / 2), (math.pi / 2, 0, 0), mat=toon("#B4B7BC", pattern="plaster", contrast=0.06, name="ch_backwall"), coll=coll)
    for sx in (1, -1):  # the walk-out gaps at either end of the back wall, dark behind
        box(f"exit{sx}", (1.4, 0.05, 3.2), (sx * 4.2, by - 0.03, 1.6), None, mat=black, bevel=0, outline=0, coll=coll)
    # the floor channels: thin dark grooves in stepped chevrons, each studded with tiny white lights
    led = toon("#FFFFFF", emission=9.0 if dark else 3.0, name="ch_led")
    groove = toon("#2C2E33", name="ch_groove")
    for r in range(12):
        y0 = -d / 2 + 3 + r * 2.1
        step = rnd.choice([0.5, 0.7, 0.9])
        pts = [(-4.2, y0), (-1.6, y0 + step), (0.0, y0 + step), (1.6, y0 + step * 2), (4.2, y0 + step * 2)] if r % 2 else \
              [(-4.2, y0 + step * 2), (-1.6, y0 + step), (0.0, y0 + step), (1.6, y0), (4.2, y0)]
        for i in range(len(pts) - 1):
            (x0, ya), (x1, yb) = pts[i], pts[i + 1]
            L = math.hypot(x1 - x0, yb - ya)
            ang = math.atan2(yb - ya, x1 - x0)
            box(f"groove{r}_{i}", (L, 0.035, 0.004), ((x0 + x1) / 2, (ya + yb) / 2, 0.002), None, mat=groove, bevel=0, outline=0, coll=coll, rot=(0, 0, ang))
            n = max(2, int(L / 0.16))
            for k in range(n):
                t = (k + 0.5) / n
                box(f"led{r}_{i}_{k}", (0.05, 0.022, 0.006), (x0 + (x1 - x0) * t, ya + (yb - ya) * t, 0.004), None, mat=led, bevel=0, outline=0, coll=coll, rot=(0, 0, ang))
    # lighting truss overhead: two chords with zig-zag bracing, par cans hanging off it
    tm = toon("#5A5C60", metallic=0.8, rough=0.35, name="ch_truss")
    lensm = toon("#FFF6E8", emission=0.2 if dark else 7.0, name="ch_parlens")
    for tx in (-2.6, 2.6):
        for dz in (0, 0.4):
            cylinder(f"chord{tx}{dz}", 0.025, d, (tx, 0, h - 1.2 + dz), None, rot=(math.pi / 2, 0, 0), mat=tm, outline=0, coll=coll, verts=8)
        for k in range(int(d / 0.5)):
            yy = -d / 2 + k * 0.5
            cylinder(f"brace{tx}{k}", 0.012, 0.47, (tx, yy + 0.25, h - 1.0), None, rot=(0.9 if k % 2 else -0.9, 0, 0), mat=tm, outline=0, coll=coll, verts=6)
        for k in range(9):
            yy = -d / 2 + 2 + k * 3.3
            cylinder(f"par{tx}{k}", 0.11, 0.3, (tx, yy, h - 1.45), "#0C0C0E", rot=(0.35, 0, 0), outline=0, coll=coll)
            cylinder(f"parlens{tx}{k}", 0.09, 0.01, (tx, yy - 0.05, h - 1.6), None, mat=lensm, rot=(0.35, 0, 0), outline=0, coll=coll)
            if not dark:
                _spot(coll, f"parspot{tx}{k}", (tx, yy, h - 1.6), (tx * 0.4, yy + 1.0, 0), energy=520, color=(1.0, 0.97, 0.92), size_deg=40, blend=0.5)
    # guests on low benches at floor level, two rows each side, right at the edge of the walk
    k = 0
    for sx in (1, -1):
        for row in range(2):
            x = sx * (4.7 + row * 0.75)
            box(f"bench{sx}{row}", (0.45, d - 5, 0.42), (x, -0.5, 0.21), "#141416", bevel=0.01, outline=0.002, coll=coll)
            y = -d / 2 + 3.0
            while y < d / 2 - 3.5:
                person(coll, f"guest{k}", x, y, yaw=-sx * 90, seated=True, seed=rnd.randint(0, 9999),
                       top=rnd.choice(["#0E0E10", "#16161A", "#26262C", "#E9E6DE", "#3A3A44", "#0E0E10"]),
                       prop="camera" if (row == 0 and rnd.random() < 0.08) else None)
                y += rnd.uniform(0.52, 0.66)
                k += 1
    # photographers banked at the camera end
    for i in range(9):
        person(coll, f"photog{i}", -3.0 + i * 0.75, -d / 2 + 0.8 + (i % 2) * 0.4, yaw=0, seed=7100 + i, top="#141416", prop="camera")
    # models: walking down, and one waiting at the back wall
    for i, (mx, my, yaw) in enumerate([(-1.1, by - 6.0, 0), (1.1, by - 2.6, 180), (4.2, by - 0.9, 20)]):
        _ch_model(coll, f"look{i}", mx, my, yaw, CH_LOOKS[(i + int(opts.get("seed", 0))) % len(CH_LOOKS)], 900 + i)
    if dark:
        lights(sky="#010102", ambient=0.035, sun_color="#9FB0FF", sun_energy=0.05, sun_angle=(60, 0, 20), fill=False)
        area_light("led_glow", (0, -2, 0.6), energy=120, size=8, color="#DDE6FF", rot=(math.pi, 0, 0))
        area_light("dim_front", (0, -d / 2 - 1.0, 2.6), energy=320, size=5, color="#C8D2FF", rot=(math.radians(75), 0, 0))
    else:
        lights(sky="#0C0C0E", ambient=0.2, sun_color="#FFF4E6", sun_energy=0.5, sun_angle=(55, 0, 20), fill=False)
        area_light("wall_wash", (0, by - 4.0, 6.5), energy=2600, size=10, color="#F2F2EE", rot=(math.radians(55), 0, 0))
        area_light("front_soft", (0, -d / 2 - 1.0, 3.2), energy=1100, size=7, color="#FFF2E2", rot=(math.radians(72), 0, 0))
    return {
        "marks": {"center": (0, -1.0, 0), "runway_start": (-1.1, by - 2.0, 0), "runway_mid": (-1.1, 2.0, 0), "runway_end": (-1.1, -7.0, 0),
                  "lane2": (1.1, 3.0, 0), "back": (0, 4.0, 0), "front": (0, -4.0, 0), "host": (1.7, -5.4, -12), "left": (-2.2, -2.0, 0),
                  "right": (2.2, -2.0, 0), "entrance": (-1.1, by - 0.8, 0), "exit": (1.1, by - 0.8, 180)},
        "surfaces": {"floor": (0.4, -1.0, 0)}, "seats": {}, "props": {},
        "camera": {"wide": (0, -d / 2 + 1.5, 1.7), "target": (0, 4.0, 1.3)},
    }


def ch_paint_shop(coll, opts):
    """A denim finishing workshop where the clawmarks get made: whitewashed brick, a concrete floor
    caked in black and blue splatter, fluorescent tubes, a long work table with a pair laid out,
    tins of black paint and wax with drips down the sides, brushes in jars, wire brushes and
    sandpaper blocks (the 'claws'), rags, a spray gun; a pinboard of sketches and swatches; a drying
    line of the real pairs on pegs; shelving of tins; a stained sink; a worker in an apron.
    rack 'jeans_hero' adds a hard light from above on the centre mark."""
    rnd = random.Random(opts.get("seed", 33))
    w, d, h = 8.0, 7.0, 3.6
    plane("floor", w, d + 4, (0, -2, 0), mat=toon("#6E6C68", pattern="concrete", scale=0.8, rough=0.8, contrast=0.25, name="ps_floor"), coll=coll)
    wall = toon("#DCD8CF", pattern="bricks", contrast=0.18, name="ps_brick")
    plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=wall, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 4, h, (sx * w / 2, -2, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=wall, coll=coll)
    plane("ceiling", w, d + 4, (0, -2, h), (math.pi, 0, 0), mat=toon("#3A3A3C", name="ps_ceil"), coll=coll)
    for k in range(5):  # exposed ceiling pipes
        cylinder(f"pipe{k}", 0.05, d + 4, (-3 + k * 1.5, -2, h - 0.15), "#6E6E70", rot=(math.pi / 2, 0, 0), outline=0, coll=coll, verts=10)
    for k in range(140):  # splatter all over the floor
        c = rnd.choice(["#0C0C0E", "#0C0C0E", "#0C0C0E", "#33507E", "#E9E6DE"])
        cylinder(f"splat{k}", rnd.uniform(0.015, 0.09), 0.002, (rnd.uniform(-3.6, 3.6), rnd.uniform(-3.5, 3.2), 0.001), c, outline=0, coll=coll, verts=10)
    box("dropcloth", (3.6, 2.2, 0.006), (0, 1.6, 0.003), None, mat=toon("#D9CFBC", pattern="canvas", rough=0.9, name="ps_cloth"), bevel=0, outline=0, coll=coll)
    tube = toon("#F4FAFF", emission=6.0, name="ps_tube")
    for k, (tx, ty) in enumerate(((-1.6, 1.4), (1.6, 1.4), (-1.6, -1.0), (1.6, -1.0))):
        box(f"trough{k}", (0.22, 1.3, 0.08), (tx, ty, h - 0.35), "#B9BCBE", bevel=0.01, outline=0.002, coll=coll)
        for j in (-1, 1):
            cylinder(f"tube{k}{j}", 0.018, 1.2, (tx + j * 0.05, ty, h - 0.4), None, mat=tube, rot=(math.pi / 2, 0, 0), outline=0, coll=coll, verts=8)
            cylinder(f"chain{k}{j}", 0.004, 0.3, (tx, ty + j * 0.55, h - 0.16), "#555555", outline=0, coll=coll, verts=4)
    # long work table with a pair laid out flat and the tools of the job
    ty = 1.6
    box("table_top", (3.2, 1.1, 0.06), (0, ty, 0.9), "#8A6A48", bevel=0.01, outline=0.003, coll=coll)
    for sx in (1, -1):
        for sy in (1, -1):
            box(f"tleg{sx}{sy}", (0.06, 0.06, 0.87), (sx * 1.5, ty + sy * 0.48, 0.435), "#3A3A3C", bevel=0.005, outline=0.002, coll=coll)
    box("table_shelf", (3.0, 1.0, 0.03), (0, ty, 0.25), "#6E5236", bevel=0.005, outline=0.002, coll=coll)
    _jeans_card(coll, "table_pair", "blackclaw", 0.95, (-0.35, ty + 0.05, 0.935), (-math.pi / 2, 0, math.pi / 2 + 0.1))
    tinm = toon("#AEB2B6", metallic=0.8, rough=0.35, name="ps_tin")
    for k in range(5):  # paint and wax tins, lids off, drips down the sides
        x, y = 0.55 + k * 0.2, ty + 0.3 - (k % 2) * 0.25
        cylinder(f"tin{k}", 0.075, 0.14, (x, y, 1.0), None, mat=tinm, outline=0.002, coll=coll)
        cylinder(f"tinpaint{k}", 0.068, 0.005, (x, y, 1.07), None, mat=toon("#33507E" if k == 3 else "#060607", rough=0.2 if k == 1 else 0.9, name=f"ps_paint{k}"), outline=0, coll=coll)
        for j in range(3):
            box(f"drip{k}{j}", (0.012, 0.004, rnd.uniform(0.04, 0.11)), (x + 0.075 * math.cos(j * 2.1), y + 0.075 * math.sin(j * 2.1), 1.02), "#060607", bevel=0, outline=0, coll=coll)
    for k in range(3):  # brush jars
        jx, jy = 1.35, ty - 0.35 + k * 0.18
        cylinder(f"jar{k}", 0.05, 0.14, (jx, jy, 1.0), None, mat=_glass_mat(), outline=0.002, coll=coll)
        for j in range(3):
            cylinder(f"brushh{k}{j}", 0.008, 0.26, (jx + rnd.uniform(-0.02, 0.02), jy + rnd.uniform(-0.02, 0.02), 1.12), "#B07A44", rot=(rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), 0), outline=0, coll=coll, verts=6)
    for k in range(4):  # wire brushes and sandpaper blocks: the claws
        bx, r = -1.3 + k * 0.28, rnd.uniform(-0.4, 0.4)
        box(f"wbrush{k}", (0.22, 0.05, 0.03), (bx, ty - 0.38, 0.96), "#7A4E2A", bevel=0.008, outline=0.002, coll=coll, rot=(0, 0, r))
        box(f"wbristle{k}", (0.14, 0.045, 0.02), (bx, ty - 0.38, 0.94), "#9DA2A6", bevel=0, outline=0, coll=coll, rot=(0, 0, r))
    for k in range(3):
        box(f"sandblock{k}", (0.12, 0.07, 0.04), (-1.4 + k * 0.15, ty + 0.4, 0.95), "#C9A66B", bevel=0.006, outline=0.002, coll=coll)
        box(f"rag{k}", (0.25, 0.2, 0.03), (0.9 + k * 0.3, ty - 0.2, 0.94), rnd.choice(["#E0D8C8", "#3A3A3C", "#BFB6A4"]), bevel=0.02, outline=0.002, coll=coll, rot=(0, 0, rnd.uniform(-1, 1)))
    box("spraygun_body", (0.06, 0.18, 0.08), (-0.9, ty + 0.35, 0.98), "#2F5E9E", bevel=0.02, outline=0.002, coll=coll)
    cylinder("spraygun_cup", 0.05, 0.12, (-0.9, ty + 0.38, 1.08), "#C9CCD0", outline=0.002, coll=coll)
    # pinboard: sketches, swatches, pins
    box("pinboard", (2.6, 0.04, 1.3), (-1.4, d / 2 - 0.03, 1.85), "#A07A4E", bevel=0.005, outline=0.003, coll=coll)
    for k in range(4):
        img = _cl(f"ch-sketch{k}")
        if img:
            P.image_panel(f"sketch{k}", img, height=0.5, loc=(-2.4 + k * 0.6, d / 2 - 0.06, 2.1 - (k % 2) * 0.12), emission=0.08, coll=coll)
    for k in range(8):
        box(f"swatch{k}", (0.13, 0.008, 0.13), (-2.5 + k * 0.29, d / 2 - 0.06, 1.42), rnd.choice(["#0C0C0E", "#33507E", "#1C2433", "#4A5A72"]), bevel=0, outline=0.002, coll=coll)
    for k in range(10):
        sphere(f"pin{k}", 0.012, (-2.6 + k * 0.26, d / 2 - 0.07, 2.36 - (k % 3) * 0.4), (1, 1, 1), rnd.choice(["#C21F26", "#2F5E9E", "#E8C43A"]), outline=0, segs=8, coll=coll)
    # drying line of the real pairs on pegs (right side)
    cylinder("dryline", 0.006, 3.4, (2.6, 0.6, 2.35), "#DDDDDD", rot=(math.pi / 2, 0, 0), outline=0, coll=coll, verts=6)
    for k, pair in enumerate(["blackwax", "bluewax", "blueclaw", "grey"]):
        y = -0.7 + k * 0.85
        _jeans_card(coll, f"dry{k}", pair, 1.1, (2.6, y, 1.22), (0, 0, -math.pi / 2 + 0.1))
        for j in (-1, 1):
            box(f"peg{k}{j}", (0.02, 0.012, 0.07), (2.6, y + j * 0.15, 2.33), "#C9A66B", bevel=0.004, outline=0, coll=coll)
    # shelving of tins and wax blocks (left wall)
    for r in range(4):
        z = 0.4 + r * 0.6
        box(f"shelf{r}", (0.4, 2.4, 0.03), (-w / 2 + 0.25, 0.4, z), "#6E6E70", bevel=0.004, outline=0.002, coll=coll)
        for k in range(7):
            y = -0.6 + k * 0.32
            if rnd.random() < 0.8:
                c = rnd.choice(["#AEB2B6", "#AEB2B6", "#2F5E9E", "#0C0C0E"])
                cylinder(f"stin{r}{k}", 0.09, 0.18, (-w / 2 + 0.25, y, z + 0.105), None, mat=toon(c, metallic=0.6 if c == "#AEB2B6" else 0.0, rough=0.4, name=f"ps_stin{c}"), outline=0.002, coll=coll)
                box(f"label{r}{k}", (0.005, 0.12, 0.06), (-w / 2 + 0.345, y, z + 0.1), rnd.choice(["#F2EFE6", "#E8C43A", "#C21F26"]), bevel=0, outline=0, coll=coll)
    for sy in (-1, 1):
        box(f"shelfpost{sy}", (0.04, 0.04, 2.4), (-w / 2 + 0.25, 0.4 + sy * 1.2, 1.2), "#4A4A4C", bevel=0, outline=0.002, coll=coll)
    box("sink", (0.9, 0.5, 0.35), (2.7, d / 2 - 0.3, 0.75), "#D8D8D2", bevel=0.03, outline=0.003, coll=coll)
    box("sink_stain", (0.6, 0.3, 0.01), (2.7, d / 2 - 0.3, 0.93), "#1C2433", bevel=0, outline=0, coll=coll)
    cylinder("tap", 0.015, 0.25, (2.7, d / 2 - 0.1, 1.05), "#B9BCBE", rot=(0.6, 0, 0), outline=0, coll=coll)
    cylinder("bucket", 0.16, 0.32, (1.8, d / 2 - 0.4, 0.16), "#2F5E9E", r2=0.19, outline=0.003, coll=coll)
    cylinder("fan", 0.3, 0.08, (2.7, d / 2 - 0.05, 2.7), "#9DA2A6", rot=(math.pi / 2, 0, 0), outline=0.003, coll=coll)
    box("stool", (0.35, 0.35, 0.05), (-0.8, 0.6, 0.65), "#3A3A3C", bevel=0.01, outline=0.002, coll=coll)
    cylinder("stool_leg", 0.025, 0.62, (-0.8, 0.6, 0.31), "#6E6E70", outline=0, coll=coll)
    wk = person(coll, "worker", 1.0, ty + 0.75, yaw=180, seed=411, top="#2B2B30")
    box("apron", (0.26, 0.01, 0.6), (0, -0.16, 1.09), "#5A4632", bevel=0, outline=0, coll=coll).parent = wk
    lights(sky="#B8C0C8", ambient=0.22, sun_color="#F4FAFF", sun_energy=0.4, sun_angle=(60, 0, 30), fill=False)
    area_light("tubes", (0, 0.2, h - 0.5), energy=420, size=4.5, color="#EEF6FF")
    area_light("front_soft", (0.4, -3.0, 2.1), energy=500, size=3.5, color="#FFF4E6", rot=(math.radians(70), 0, 0))
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_top", (0.3, -0.9, 3.2), (0, -0.4, 0.4), energy=3600, color=(1.0, 0.98, 0.95), size_deg=30, blend=0.25)
        _spot(coll, "hero_side", (-1.8, -1.6, 1.2), (0, -0.4, 0.5), energy=800, color=(0.92, 0.96, 1.0), size_deg=22, blend=0.3)
    return {
        "marks": {"center": (0, -0.4, 0), "table": (0.2, ty - 0.85, 0), "board": (-1.4, d / 2 - 1.1, 180), "rack": (1.7, 0.2, -70),
                  "left": (-0.9, -0.6, 10), "right": (0.9, -0.6, -10), "front": (0, -1.5, 0), "entrance": (-2.0, -3.5, 0)},
        "surfaces": {"table": (0.4, ty - 0.2, 0.93), "floor": (0.3, -0.5, 0)},
        "seats": {}, "props": {},
        "camera": {"wide": (0.2, -4.2, 1.6), "target": (0, 1.2, 1.2)},
    }


def ch_record_store(coll, opts):
    """A narrow Paris record shop in 2002-03: floor-to-ceiling wooden racks packed with CD spines,
    wooden browse bins with covers facing up, a vinyl crate, a listening station with headphones on
    hooks and silver CD players, a counter with a till, flyers and a CRT, a poster wall, warm track
    spots, a shop window to the street behind."""
    rnd = random.Random(opts.get("seed", 77))
    w, d, h = 6.0, 9.0, 3.2
    plane("floor", w, d + 4, (0, -2, 0), mat=toon("#6E4A30", pattern="planks", rough=0.6, name="rs_floor"), coll=coll)
    wall = toon("#2A2420", pattern="plaster", contrast=0.15, name="rs_wall")
    plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=wall, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 4, h, (sx * w / 2, -2, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=wall, coll=coll)
    plane("ceiling", w, d + 4, (0, -2, h), (math.pi, 0, 0), mat=toon("#1C1814", name="rs_ceil"), coll=coll)
    wood = toon("#8A5E36", pattern="wood", rough=0.55, name="rs_wood")
    spine_cols = ["#C21F26", "#F2EFE6", "#141416", "#2F5E9E", "#E8C43A", "#6E3A8E", "#2E8A6E", "#E07A2A", "#9DA2A6", "#F28AB0"]
    for sx in (1, -1):  # CD racks along both side walls, packed spines
        x = sx * (w / 2 - 0.18)
        box(f"rackback{sx}", (0.04, d - 1.5, 2.6), (sx * (w / 2 - 0.02), 0.5, 1.4), None, mat=wood, bevel=0, outline=0.002, coll=coll)
        for r in range(9):
            z = 0.2 + r * 0.29
            box(f"rshelf{sx}{r}", (0.32, d - 1.5, 0.02), (x, 0.5, z), None, mat=wood, bevel=0, outline=0.002, coll=coll)
            y, j = -d / 2 + 1.3, 0
            while y < d / 2 - 0.4:
                n = rnd.randint(6, 14)
                box(f"cds{sx}{r}_{j}", (0.14, n * 0.011, 0.142), (x - sx * 0.04, y + n * 0.0055, z + 0.081), rnd.choice(spine_cols), bevel=0, outline=0.001, coll=coll)
                y += n * 0.011 + 0.004
                j += 1
        for k in range(8):
            box(f"rpost{sx}{k}", (0.33, 0.03, 2.6), (x, -d / 2 + 1.25 + k * 1.05, 1.4), None, mat=wood, bevel=0, outline=0.002, coll=coll)
    for b, by_ in enumerate((-1.6, 0.6, 2.6)):  # open browse bins: rows of CD cases standing up, divider cards
        for sx in (1, -1):
            bx = sx * 0.6
            box(f"binfloor{b}{sx}", (0.9, 1.4, 0.04), (bx, by_, 0.76), None, mat=wood, bevel=0, outline=0.002, coll=coll)
            for side, (ox, oy, sz) in enumerate(((0, -0.7, (0.92, 0.03, 0.22)), (0, 0.7, (0.92, 0.03, 0.22)), (-0.46, 0, (0.03, 1.4, 0.22)), (0.46, 0, (0.03, 1.4, 0.22)))):
                box(f"binwall{b}{sx}{side}", sz, (bx + ox, by_ + oy, 0.87), None, mat=wood, bevel=0.004, outline=0.002, coll=coll)
            for sy in (1, -1):
                for lx_ in (1, -1):
                    box(f"binleg{b}{sx}{sy}{lx_}", (0.05, 0.05, 0.75), (bx + 0.42 * lx_, by_ + sy * 0.65, 0.375), None, mat=wood, bevel=0, outline=0.002, coll=coll)
            for col in range(3):
                cxx = bx - 0.3 + col * 0.3
                for row in range(10):
                    yy = by_ - 0.6 + row * 0.12
                    box(f"case{b}{sx}{col}{row}", (0.142, 0.012, 0.125), (cxx, yy, 0.84), rnd.choice(spine_cols), bevel=0, outline=0.001, coll=coll, rot=(-0.35, 0, 0))
                img = _cl(f"ch-cd{(b * 3 + col + (sx > 0) * 4) % 8}")
                if img:
                    P.image_panel(f"bincd{b}{sx}{col}", img, width=0.14, loc=(cxx, by_ - 0.615, 0.845), rot=(math.pi / 2 - 0.35, 0, 0), emission=0.15, coll=coll)
            box(f"divider{b}{sx}", (0.28, 0.004, 0.17), (bx - 0.3, by_ - 0.05, 0.9), rnd.choice(["#E8C43A", "#F2EFE6", "#C21F26"]), bevel=0, outline=0.001, coll=coll, rot=(-0.35, 0, 0))
    box("crate", (0.6, 0.45, 0.35), (-2.0, -2.8, 0.175), "#B08A5A", bevel=0.01, outline=0.003, coll=coll)
    for k in range(6):
        img = _cl(f"ch-cd{k}")
        if img:
            P.image_panel(f"lp{k}", img, width=0.31, loc=(-2.0, -2.95 + k * 0.05, 0.34), rot=(math.radians(80 - k * 4), 0, 0), emission=0.1, coll=coll)
    lx, ly = 1.6, d / 2 - 0.5  # listening station
    box("listen_counter", (2.0, 0.5, 0.06), (lx, ly, 1.05), None, mat=wood, bevel=0.01, outline=0.003, coll=coll)
    box("listen_body", (2.0, 0.45, 1.02), (lx, ly + 0.02, 0.51), "#141416", bevel=0.01, outline=0.003, coll=coll)
    silver = toon("#C9CCD0", metallic=0.8, rough=0.3, name="rs_silver")
    ledm = toon("#7CF0A8", emission=3.0, name="rs_led")
    for k in range(3):
        px = lx - 0.65 + k * 0.65
        box(f"player{k}", (0.42, 0.28, 0.07), (px, ly, 1.12), None, mat=silver, bevel=0.01, outline=0.002, coll=coll)
        box(f"playerled{k}", (0.12, 0.005, 0.02), (px + 0.08, ly - 0.141, 1.12), None, mat=ledm, bevel=0, outline=0, coll=coll)
        cylinder(f"hook{k}", 0.008, 0.12, (px, d / 2 - 0.06, 1.7), "#9DA2A6", rot=(math.pi / 2, 0, 0), outline=0, coll=coll)
        torus(f"hp_band{k}", 0.09, 0.012, (px, d / 2 - 0.12, 1.62), "#141416", rot=(math.pi / 2, 0, 0), coll=coll, outline=0)
        for sx in (1, -1):
            cylinder(f"hp_cup{k}{sx}", 0.045, 0.04, (px + sx * 0.09, d / 2 - 0.12, 1.55), "#1E1E22", rot=(0, math.pi / 2, 0), outline=0.002, coll=coll)
        img = _cl(f"ch-cd{k + 3}")
        if img:
            P.image_panel(f"nowplaying{k}", img, width=0.22, loc=(px, d / 2 - 0.03, 2.05), emission=0.3, coll=coll)
    cx, cy = -1.7, d / 2 - 0.8  # counter with till, flyers, a CRT
    box("counter", (1.8, 0.7, 1.0), (cx, cy, 0.5), "#1E1E22", bevel=0.01, outline=0.003, coll=coll)
    box("counter_top", (1.9, 0.78, 0.05), (cx, cy, 1.02), None, mat=wood, bevel=0.01, outline=0.003, coll=coll)
    box("till", (0.4, 0.35, 0.18), (cx - 0.4, cy, 1.14), "#2A2A2E", bevel=0.02, outline=0.002, coll=coll)
    box("crt", (0.42, 0.4, 0.36), (cx + 0.4, cy + 0.1, 1.23), "#D8D4C8", bevel=0.03, outline=0.003, coll=coll)
    box("crt_screen", (0.3, 0.005, 0.24), (cx + 0.4, cy - 0.105, 1.25), None, mat=toon("#5A8AC0", emission=1.5, name="rs_crt"), bevel=0, outline=0, coll=coll)
    for k in range(6):
        box(f"flyer{k}", (0.15, 0.21, 0.003), (cx - 0.05 + rnd.uniform(-0.05, 0.05), cy - 0.2, 1.05 + k * 0.004), rnd.choice(spine_cols), bevel=0, outline=0, coll=coll, rot=(0, 0, rnd.uniform(-0.3, 0.3)))
    person(coll, "clerk", cx, cy + 0.6, yaw=180, seed=512, top="#141416")
    for k in range(4):
        img = _cl(f"ch-poster{k}")
        if img:
            P.image_panel(f"poster{k}", img, height=0.75, loc=(-2.2 + k * 0.6, d / 2 - 0.03, 2.6), emission=0.15, coll=coll)
    box("window_glow", (4.0, 0.02, 2.0), (0, -d / 2 - 1.5, 1.5), None, mat=toon("#9FC0E8", emission=1.4, name="rs_window"), bevel=0, outline=0, coll=coll)
    for k in range(3):
        person(coll, f"browser{k}", (1.3 if k % 2 else -1.3), -2.2 + k * 2.0, yaw=rnd.choice([80, -80, 180]), seed=520 + k,
               top=rnd.choice(["#141416", "#2B3A67", "#5A3626", "#E9E6DE"]))
    box("track_rail", (0.05, d - 2, 0.04), (0, 0.5, h - 0.04), "#141416", bevel=0, outline=0, coll=coll)
    for k in range(6):
        yy = -2.8 + k * 1.3
        cylinder(f"track_can{k}", 0.06, 0.15, (0, yy, h - 0.12), "#141416", outline=0, coll=coll)
        _spot(coll, f"track{k}", (0, yy, h - 0.2), ((-1.8 if k % 2 else 1.8), yy, 1.0), energy=260, color=(1.0, 0.86, 0.66), size_deg=45, blend=0.6)
    lights(sky="#1A1612", ambient=0.3, sun_color="#FFE2C0", sun_energy=0.4, sun_angle=(55, 0, 30), fill=False)
    area_light("warm_fill", (0, -0.5, h - 0.3), energy=420, size=4, color="#FFD8A8")
    area_light("front_soft", (0.4, -4.0, 2.0), energy=520, size=3, color="#FFE6CC", rot=(math.radians(70), 0, 0))
    return {
        "marks": {"center": (0, -2.9, 0), "listening": (lx - 0.3, ly - 0.8, 0), "bins": (0, -2.9, 0), "counter": (cx + 0.2, cy - 0.85, 0),
                  "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -2.0, 0), "entrance": (0, -3.8, 0)},
        "surfaces": {"counter": (cx, cy - 0.2, 1.05), "floor": (0.3, -0.5, 0)},
        "seats": {}, "props": {},
        "camera": {"wide": (0.2, -5.0, 1.6), "target": (0, 2.0, 1.3)},
    }


def ch_metro(coll, opts):
    """A Paris Metro platform (Alma-Marceau, the stop for avenue Montaigne): a barrel vault of white
    bevelled tiles, a light band down the crown, blue enamel station plaques, big framed billboards
    on the far wall, a row of individual shell seats on a tiled bench, a see-through litter bag on its
    green ring, a line map, the platform edge stone, the track pit with rails and sleepers, and a blue
    and white train standing at the far side. People waiting."""
    rnd = random.Random(opts.get("seed", 1900))
    L, R = 34.0, 4.6
    tile = toon("#F1EFE8", pattern="tiles", rough=0.18, contrast=0.12, scale=0.6, name="mt_tile")
    cx = -1.6  # vault centre x: platform on +x, track and far wall on -x
    n = 18
    for i in range(n + 1):
        a0, a1 = math.pi * i / (n + 1), math.pi * (i + 1) / (n + 1)
        x0, z0 = cx + R * math.cos(a0), 1.2 + R * math.sin(a0) * 0.85
        x1, z1 = cx + R * math.cos(a1), 1.2 + R * math.sin(a1) * 0.85
        wdt = math.hypot(x1 - x0, z1 - z0)
        ang = math.atan2(z1 - z0, x1 - x0)
        plane(f"vault{i}", wdt + 0.02, L, ((x0 + x1) / 2, -4, (z0 + z1) / 2), (math.pi, -ang, 0), mat=tile, coll=coll)
    plane("wallv_p", L, 1.3, (cx + R, -4, 0.6), (math.pi / 2, 0, -math.pi / 2), mat=tile, coll=coll)
    plane("wallv_f", L, 2.4, (cx - R, -4, 0.1), (math.pi / 2, 0, math.pi / 2), mat=tile, coll=coll)
    plane("endwall", 2 * R, 7, (cx, L / 2 - 4, 2.5), (math.pi / 2, 0, 0), mat=tile, coll=coll)
    plane("endwall2", 2 * R, 7, (cx, -L / 2 - 4, 2.5), (-math.pi / 2, 0, 0), mat=tile, coll=coll)
    band = toon("#FFF9EC", emission=5.0, name="mt_band")
    ztop = 1.2 + R * 0.85
    box("lightband", (0.5, L - 2, 0.06), (cx, -4, ztop - 0.12), None, mat=band, bevel=0, outline=0, coll=coll)
    for sx in (1, -1):
        box(f"bandhousing{sx}", (0.06, L - 2, 0.15), (cx + sx * 0.28, -4, ztop - 0.14), "#2E5A8E", bevel=0, outline=0, coll=coll)
    # platform (x 0.4..3.0) with an edge stone; the track pit beyond
    plane("platform", 2.6, L, (1.7, -4, 0), mat=toon("#8F8C86", pattern="concrete", scale=0.7, rough=0.6, name="mt_platform"), coll=coll)
    box("edgestone", (0.3, L, 0.06), (0.55, -4, -0.02), "#D7D2C4", bevel=0.01, outline=0.002, coll=coll)
    box("pitwall", (0.05, L, 1.0), (0.4, -4, -0.5), "#3A3A3C", bevel=0, outline=0, coll=coll)
    plane("pitfloor", 6.0, L, (-2.6, -4, -1.0), mat=toon("#2A2826", pattern="concrete", scale=1.5, rough=0.9, name="mt_ballast"), coll=coll)
    railm = toon("#8E9196", metallic=0.9, rough=0.3, name="mt_rail")
    for rx in (-0.7, -2.1):
        box(f"rail{rx}", (0.07, L, 0.12), (rx, -4, -0.88), None, mat=railm, bevel=0, outline=0, coll=coll)
    for k in range(int(L / 0.7)):
        box(f"sleeper{k}", (2.2, 0.2, 0.08), (-1.4, -L / 2 - 4 + k * 0.7, -0.96), "#4A3A2C", bevel=0, outline=0, coll=coll)
    # the train standing at the far side: white with a blue band, lit windows, blue doors
    tx = -1.4
    body = toon("#F2F1EC", rough=0.35, name="mt_train_white")
    blue = toon("#2E5A8E", rough=0.35, name="mt_train_blue")
    win = toon("#1C2A36", rough=0.05, metallic=0.3, name="mt_window")
    lit = toon("#FFF2D6", emission=1.2, name="mt_window_lit")
    box("train_body", (2.4, 15, 2.4), (tx, 6.5, 0.5), None, mat=body, bevel=0.12, outline=0.004, coll=coll)
    box("train_stripe", (2.42, 15, 0.45), (tx, 6.5, -0.4), None, mat=blue, bevel=0.05, outline=0, coll=coll)
    for k in range(9):
        y = -0.4 + k * 1.6
        box(f"twin{k}", (0.02, 0.9, 0.7), (tx + 1.21, y, 0.95), None, mat=lit, bevel=0.02, outline=0.002, coll=coll)
        if k % 3 == 1:
            box(f"tdoor{k}", (0.02, 0.6, 1.75), (tx + 1.215, y + 0.8, 0.35), None, mat=blue, bevel=0.02, outline=0.002, coll=coll)
            box(f"tdoorwin{k}", (0.02, 0.4, 0.5), (tx + 1.225, y + 0.8, 0.9), None, mat=win, bevel=0.02, outline=0, coll=coll)
    box("train_cab", (2.3, 0.1, 2.2), (tx, -1.05, 0.5), None, mat=blue, bevel=0.1, outline=0.004, coll=coll)
    hl = toon("#FFF6E0", emission=6.0, name="mt_headlight")
    for sx in (1, -1):
        sphere(f"headlight{sx}", 0.09, (tx + sx * 0.7, -1.11, 0.1), (1, 0.4, 1), None, mat=hl, outline=0, segs=12, coll=coll)
    box("cabwin", (1.6, 0.02, 0.7), (tx, -1.11, 1.0), None, mat=win, bevel=0.03, outline=0.002, coll=coll)
    # far wall: billboards in dark frames with station plaques between
    fx = cx - R + 0.03
    st = _cl("ch-station")
    for k in range(4):
        y = -14 + k * 6.5
        img = _cl(f"ch-ad{k % 3}")
        box(f"adframe{k}", (0.05, 4.2, 2.9), (fx + 0.02, y, 2.0), "#3A2E26", bevel=0.02, outline=0.003, coll=coll)
        if img:
            P.image_panel(f"ad{k}", img, width=4.0, loc=(fx + 0.06, y, 2.0), rot=(math.pi / 2, 0, -math.pi / 2), emission=0.4, coll=coll)
        if st:
            P.image_panel(f"plaque_far{k}", st, width=1.8, loc=(fx + 0.06, y + 3.25, 2.3), rot=(math.pi / 2, 0, -math.pi / 2), emission=0.35, coll=coll)
    # platform wall: plaques, a line map, a timetable display, a litter ring
    wx = cx + R - 0.03
    for k in range(3):
        if st:
            P.image_panel(f"plaque{k}", st, width=1.6, loc=(wx - 0.05, -9 + k * 7, 2.3), rot=(math.pi / 2, 0, math.pi / 2), emission=0.35, coll=coll)
    box("mapframe", (0.04, 1.2, 0.9), (wx - 0.03, -2.5, 1.6), "#2E5A8E", bevel=0.01, outline=0.003, coll=coll)
    box("mapface", (0.01, 1.1, 0.8), (wx - 0.06, -2.5, 1.6), "#F2F1EC", bevel=0, outline=0, coll=coll)
    for k in range(6):
        box(f"mapline{k}", (0.005, rnd.uniform(0.5, 1.0), 0.015), (wx - 0.07, -2.5 + rnd.uniform(-0.2, 0.2), 1.3 + k * 0.1), rnd.choice(["#C21F26", "#2E8A6E", "#E8C43A", "#6E3A8E", "#2F5E9E", "#E07A2A"]), bevel=0, outline=0, coll=coll, rot=(rnd.uniform(-0.4, 0.4), 0, 0))
    box("timetable", (0.15, 0.9, 0.3), (1.2, -3.0, 2.6), "#141416", bevel=0.01, outline=0.003, coll=coll)
    om = toon("#FFB030", emission=4.0, name="mt_orange")
    for k in range(2):
        box(f"tt_text{k}", (0.005, 0.6, 0.05), (1.12, -3.0, 2.66 - k * 0.11), None, mat=om, bevel=0, outline=0, coll=coll)
    cylinder("tt_pole", 0.02, 0.6, (1.2, -3.0, 3.0), "#3A3A3C", outline=0, coll=coll)
    torus("litter_ring", 0.17, 0.012, (wx - 0.3, 1.5, 0.95), "#2E8A6E", coll=coll, outline=0)
    cylinder("litter_bag", 0.16, 0.6, (wx - 0.3, 1.5, 0.64), None, mat=toon("#CFE7D8", rough=0.2, name="mt_bag"), r2=0.12, outline=0.002, coll=coll)
    cylinder("litter_post", 0.02, 0.95, (wx - 0.1, 1.5, 0.48), "#2E8A6E", outline=0, coll=coll)
    # tiled bench with a row of individual shell seats
    box("bench_base", (0.45, 4.0, 0.42), (wx - 0.3, 4.5, 0.21), None, mat=tile, bevel=0.02, outline=0.003, coll=coll)
    seat_cols = ["#D2452A", "#E8C43A", "#2E8A6E", "#2F5E9E", "#D2452A"]
    for k in range(5):
        y = 2.9 + k * 0.8
        box(f"seat{k}", (0.42, 0.45, 0.06), (wx - 0.32, y, 0.46), seat_cols[k], bevel=0.03, outline=0.003, coll=coll)
        box(f"seatback{k}", (0.06, 0.45, 0.4), (wx - 0.12, y, 0.68), seat_cols[k], bevel=0.03, outline=0.003, coll=coll, rot=(0, 0.15, 0))
    for i, (px, py, yaw) in enumerate(((2.0, 6.0, -90), (1.4, -6.0, -110), (2.5, -10.0, 180), (1.6, 10.5, -70))):
        person(coll, f"commuter{i}", px, py, yaw=yaw, seed=930 + i, top=rnd.choice(["#2B2B33", "#5A3626", "#141416", "#7B2C3A", "#E9E6DE"]),
               prop="phone_up" if i == 1 else None)
    person(coll, "sitter", wx - 0.35, 4.1, yaw=-90, seated=True, seed=944, top="#2B3A67")
    lights(sky="#E6E2D8", ambient=0.4, sun_color="#FFF4E0", sun_energy=0.5, sun_angle=(60, 0, 20), fill=False)
    area_light("crown", (cx + 1.5, -2.0, 4.2), energy=1100, size=6, color="#FFF2DC")
    area_light("front_soft", (1.8, -7.0, 2.0), energy=650, size=3.5, color="#FFF0DE", rot=(math.radians(72), 0, 0))
    return {
        "marks": {"center": (1.8, -1.0, 0), "seats": (1.7, 3.4, 0), "edge": (1.15, 0.6, 20), "plaque": (1.9, -0.2, 0),
                  "left": (1.2, -1.2, 10), "right": (2.5, -1.2, -10), "front": (1.8, -2.5, 0), "entrance": (1.8, -6.0, 0)},
        "surfaces": {"floor": (1.8, -0.5, 0)}, "seats": {"bench": (wx - 0.32, 3.7, -90)}, "props": {},
        "camera": {"wide": (1.9, -6.5, 1.6), "target": (0.4, 3.0, 1.3)},
    }


def ch_archive_shop(coll, opts):
    """An archive resale shop for Hedi-era pieces: white walls, polished concrete, black steel rails
    of hanging jeans (the real pairs) and slim jackets, a glass display case with folded pairs, the
    inside care tag laid out next to a magnifier lamp, sunglasses on a tray, boots on a white plinth,
    framed black-and-white runway prints, a long mirror, a fitting-room curtain, a bench and a rug,
    track lights."""
    rnd = random.Random(opts.get("seed", 88))
    w, d, h = 7.0, 7.0, 3.3
    plane("floor", w, d + 4, (0, -2, 0), mat=toon("#9A9894", pattern="concrete", scale=0.6, rough=0.25, contrast=0.1, name="as_floor"), coll=coll)
    wall = toon("#EEEDE8", pattern="plaster", contrast=0.05, name="as_wall")
    plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=wall, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 4, h, (sx * w / 2, -2, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=wall, coll=coll)
    plane("ceiling", w, d + 4, (0, -2, h), (math.pi, 0, 0), mat=toon("#F4F3EE", name="as_ceil"), coll=coll)
    steel = toon("#141416", metallic=0.6, rough=0.35, name="as_steel")
    ry = d / 2 - 0.35
    cylinder("rail_back", 0.018, 4.6, (0, ry, 2.0), None, mat=steel, rot=(0, math.pi / 2, 0), outline=0.002, coll=coll)
    for sx in (1, -1):
        cylinder(f"rail_bracket{sx}", 0.015, 0.35, (sx * 2.2, ry + 0.17, 2.0), None, mat=steel, rot=(math.pi / 2, 0, 0), outline=0, coll=coll)
    x = -2.1
    for k in range(9):
        if k % 3 == 2:
            box(f"jacket{k}", (0.42, 0.08, 0.72), (x + 0.2, ry, 1.6), rnd.choice(["#121214", "#1A1A1E", "#8A8C90"]), bevel=0.03, outline=0.003, coll=coll)
        else:
            _jeans_card(coll, f"hang{k}", CL_PAIRS[k % 5], 1.15, (x + 0.22, ry, 0.8))
        cylinder(f"hanger{k}", 0.006, 0.12, (x + 0.22, ry, 1.96), None, mat=steel, outline=0, coll=coll)
        x += 0.5
    cylinder("rail_side", 0.018, 3.0, (-w / 2 + 0.4, 0.2, 1.9), None, mat=steel, rot=(math.pi / 2, 0, 0), outline=0.002, coll=coll)
    for sy in (-1, 1):
        cylinder(f"rail_side_leg{sy}", 0.015, 1.9, (-w / 2 + 0.4, 0.2 + sy * 1.5, 0.95), None, mat=steel, outline=0, coll=coll)
    for k in range(5):
        _jeans_card(coll, f"side{k}", CL_PAIRS[(k + 2) % 5], 1.1, (-w / 2 + 0.4, -1.0 + k * 0.6, 0.75), (0, 0, math.pi / 2))
    cx, cy = 1.5, 0.9  # glass display case
    box("case_base", (1.6, 0.7, 0.85), (cx, cy, 0.425), "#F2F1EC", bevel=0.01, outline=0.003, coll=coll)
    box("case_glass", (1.6, 0.7, 0.35), (cx, cy, 1.03), None, mat=_glass_mat(), bevel=0, outline=0.002, coll=coll)
    for sx in (1, -1):
        for sy in (1, -1):
            box(f"case_edge{sx}{sy}", (0.015, 0.015, 0.35), (cx + sx * 0.8, cy + sy * 0.35, 1.03), None, mat=steel, bevel=0, outline=0, coll=coll)
    for k, pair in enumerate(["blackwax", "bluewax"]):
        _jeans_card(coll, f"folded{k}", pair, 0.5, (cx - 0.45 + k * 0.55, cy - 0.12, 0.87), (-math.pi / 2, 0, 0))
    tag = _cl("ch-tag")
    if tag:
        P.image_panel("caretag", tag, height=0.2, loc=(cx + 0.55, cy - 0.05, 0.86), rot=(0, 0, 0.2), emission=0.25, coll=coll)
    cylinder("mag_base", 0.08, 0.03, (cx + 0.6, cy + 0.25, 1.22), None, mat=steel, outline=0.002, coll=coll)
    cylinder("mag_arm", 0.01, 0.45, (cx + 0.6, cy + 0.18, 1.42), None, mat=steel, rot=(0.6, 0, 0), outline=0, coll=coll)
    torus("mag_ring", 0.09, 0.012, (cx + 0.6, cy - 0.02, 1.6), None, mat=steel, rot=(0.9, 0, 0), coll=coll, outline=0)
    cylinder("mag_lens", 0.085, 0.006, (cx + 0.6, cy - 0.02, 1.6), None, mat=_glass_mat(), rot=(0.9, 0, 0), outline=0, coll=coll)
    box("sg_tray", (0.6, 0.2, 0.015), (cx - 0.37, cy + 0.2, 1.21), "#E9E6DE", bevel=0, outline=0.002, coll=coll)
    for k in range(3):
        box(f"sg{k}", (0.14, 0.05, 0.03), (cx - 0.55 + k * 0.18, cy + 0.2, 1.23), "#050506", bevel=0.01, outline=0.001, coll=coll)
    box("plinth", (0.5, 1.6, 0.4), (w / 2 - 0.4, -0.6, 0.2), "#F4F3EE", bevel=0.01, outline=0.003, coll=coll)
    for k in range(3):
        y = -1.15 + k * 0.55
        box(f"boot{k}", (0.11, 0.28, 0.08), (w / 2 - 0.4, y, 0.44), "#0B0B0C", bevel=0.03, outline=0.003, coll=coll)
        box(f"bootshaft{k}", (0.1, 0.12, 0.2), (w / 2 - 0.4, y + 0.07, 0.58), "#0B0B0C", bevel=0.03, outline=0.003, coll=coll)
    for k in range(3):
        img = _cl(f"ds-print{k}")
        fy = 0.45 + k * 0.75
        box(f"frame{k}", (0.04, 0.62, 0.82), (w / 2 - 0.03, fy, 2.1), "#0B0B0C", bevel=0.005, outline=0.002, coll=coll)
        if img:
            P.image_panel(f"print{k}", img, height=0.7, loc=(w / 2 - 0.06, fy, 2.1), rot=(math.pi / 2, 0, math.pi / 2), emission=0.12, coll=coll)
    box("mirror", (0.04, 0.8, 1.9), (-w / 2 + 0.05, 2.4, 1.05), None, mat=toon("#B8C6D0", metallic=1.0, rough=0.03, name="as_mirror"), bevel=0, outline=0.003, coll=coll)
    for k in range(7):
        box(f"curtain{k}", (0.09, 0.03, 2.2), (2.3 + k * 0.1, d / 2 - 0.15, 1.1), "#4A4A50", bevel=0.02, outline=0, coll=coll, rot=(0, 0, 0.3 * (k % 2)))
    box("bench", (1.2, 0.4, 0.06), (-1.2, -0.3, 0.45), "#B08A5A", bevel=0.01, outline=0.002, coll=coll)
    for sx in (1, -1):
        box(f"bench_leg{sx}", (0.05, 0.35, 0.42), (-1.2 + sx * 0.52, -0.3, 0.21), None, mat=steel, bevel=0, outline=0, coll=coll)
    box("rug", (2.4, 1.6, 0.01), (0, -0.6, 0.005), None, mat=toon("#3A3A40", pattern="knit", scale=2.0, name="as_rug"), bevel=0, outline=0, coll=coll)
    person(coll, "owner", 2.4, 2.2, yaw=200, seed=661, top="#141416")
    for k in range(6):
        tx_, ty_ = -2.0 + (k % 3) * 2.0, -0.6 + (k // 3) * 2.2
        cylinder(f"tcan{k}", 0.06, 0.16, (tx_, ty_, h - 0.12), "#141416", outline=0, coll=coll)
        _spot(coll, f"tspot{k}", (tx_, ty_, h - 0.2), (tx_ * 0.6, ty_ + 1.2, 0.8), energy=380, color=(1.0, 0.95, 0.88), size_deg=45, blend=0.6)
    lights(sky="#E8E6E0", ambient=0.45, sun_color="#FFF6EA", sun_energy=0.6, sun_angle=(60, 0, 30), fill=False)
    area_light("front_soft", (0.4, -3.6, 2.2), energy=550, size=3.5, color="#FFF2E2", rot=(math.radians(70), 0, 0))
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_top", (0.3, -0.9, 3.1), (0, -0.4, 0.4), energy=3000, color=(1.0, 0.98, 0.95), size_deg=30, blend=0.3)
    return {
        "marks": {"center": (0, -0.6, 0), "case": (cx - 0.1, cy - 0.85, 0), "rail": (-0.6, ry - 1.0, 180), "mirror": (-w / 2 + 1.0, 2.0, 90),
                  "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.8, 0), "entrance": (-1.5, -3.6, 0)},
        "surfaces": {"case": (cx, cy, 1.21), "floor": (0.3, -0.5, 0)},
        "seats": {"bench": (-1.2, -0.3, 0)}, "props": {},
        "camera": {"wide": (0.2, -4.4, 1.6), "target": (0, 1.4, 1.2)},
    }


# ========================================================================= Undercover bug jeans video sets

def _seg(coll, name, p, q, r, mat):
    """Thin rod from p to q (silk threads, twigs, bamboo ties)."""
    p, q = Vector(p), Vector(q)
    dv = q - p
    o = cylinder(name, r, max(dv.length, 1e-4), tuple((p + q) / 2), None, mat=mat, outline=0, coll=coll, verts=5)
    o.rotation_euler = dv.to_track_quat("Z", "Y").to_euler()
    return o


def _web(coll, name, c, r, rnd, yaw=0.0, spokes=14, rings=9, tilt=0.0):
    """An orb spider web in a vertical plane (facing -Y, turned by yaw): radial spokes and a spiral of
    capture silk, with a dew-bead sheen; plus a spider sitting at the hub."""
    silk = toon("#E8ECF2", emission=0.35, rough=0.2, name="bg_silk")
    cx, cy, cz = c
    def P(rr, a):
        x, z = rr * math.cos(a), rr * math.sin(a)
        return (cx + x * math.cos(yaw), cy + x * math.sin(yaw) + z * tilt, cz + z)
    angs = [2 * math.pi * i / spokes + rnd.uniform(-0.08, 0.08) for i in range(spokes)]
    for i, a in enumerate(angs):
        _seg(coll, f"{name}_spoke{i}", P(0.02, a), P(r * rnd.uniform(0.92, 1.05), a), 0.0022, silk)
    steps = spokes * rings
    prev = None
    for k in range(steps):  # spiral capture thread
        a = angs[k % spokes] + 2 * math.pi * (k // spokes)
        rr = r * (0.12 + 0.86 * k / steps)
        pt = P(rr, a)
        if prev:
            _seg(coll, f"{name}_spiral{k}", prev, pt, 0.0016, silk)
        prev = pt
    for k in range(18):  # dew beads
        a, rr = rnd.uniform(0, 6.28), rnd.uniform(0.2, 0.95) * r
        sphere(f"{name}_dew{k}", 0.006, P(rr, a), (1, 1, 1), None, mat=toon("#FFFFFF", emission=1.5, name="bg_dew"), outline=0, coll=coll, segs=6)
    _bug(coll, f"{name}_spider", "spider", (cx, cy - 0.01, cz), 1.6, yaw)


def _bug(coll, name, kind, loc, s=1.0, yaw=0.0, wall=False):
    """Little cartoon insects: ant, fly, spider, beetle. s=1 is about a 4 cm bug (slightly oversized so it reads)."""
    blk = toon("#0E0E10", rough=0.35, name="bg_bugblack")
    x, y, z = loc
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    root.location = loc
    root.rotation_euler = (math.pi / 2 if wall else 0, 0, yaw)
    def part(o):
        o.parent = root
        o.location = Vector(o.location) - Vector(loc)
        return o
    leg = toon("#151517", name="bg_bugleg")
    if kind == "ant":
        for k, (dy, r) in enumerate(((-0.018, 0.009), (0, 0.006), (0.015, 0.008))):
            part(sphere(f"{name}_b{k}", r * s, (x, y + dy * s, z + 0.008 * s), (0.85, 1.2, 0.8), None, mat=blk, outline=0, coll=coll, segs=8))
        for k in range(3):
            for sx in (-1, 1):
                part(_seg(coll, f"{name}_l{k}{sx}", (x, y + (k - 1) * 0.005 * s, z + 0.008 * s), (x + sx * 0.016 * s, y + (k - 1) * 0.012 * s, z), 0.0012 * s, leg))
    elif kind == "fly":
        part(sphere(f"{name}_b", 0.008 * s, (x, y, z), (0.9, 1.4, 0.9), None, mat=blk, outline=0, coll=coll, segs=8))
        part(sphere(f"{name}_h", 0.0065 * s, (x, y + 0.012 * s, z), (1, 1, 1), None, mat=toon("#8E1F1A", name="bg_flyeye"), outline=0, coll=coll, segs=8))
        wing = toon("#C9D3DE", emission=0.2, rough=0.1, name="bg_wing")
        for sx in (-1, 1):
            w = part(sphere(f"{name}_w{sx}", 0.011 * s, (x + sx * 0.011 * s, y - 0.004 * s, z + 0.006 * s), (1, 0.45, 0.08), None, mat=wing, outline=0, coll=coll, segs=8))
            w.rotation_euler = (0, sx * 0.25, sx * 0.4)
    elif kind == "spider":
        part(sphere(f"{name}_ab", 0.012 * s, (x, y, z - 0.008 * s), (1, 0.8, 1.2), None, mat=blk, outline=0, coll=coll, segs=10))
        part(sphere(f"{name}_ce", 0.007 * s, (x, y, z + 0.007 * s), (1, 0.8, 1), None, mat=blk, outline=0, coll=coll, segs=8))
        part(sphere(f"{name}_mark", 0.004 * s, (x, y - 0.0105 * s, z - 0.008 * s), (1, 0.3, 1.6), None, mat=toon("#B0261E", name="bg_spmark"), outline=0, coll=coll, segs=6))
        for k in range(4):
            for sx in (-1, 1):
                a = math.radians(-50 + k * 33)
                knee = (x + sx * 0.02 * s * math.cos(a), y, z + 0.007 * s + 0.02 * s * math.sin(a) + 0.008 * s)
                foot = (x + sx * 0.034 * s * math.cos(a), y, z + 0.007 * s + 0.034 * s * math.sin(a) - 0.01 * s)
                part(_seg(coll, f"{name}_l{k}{sx}a", (x, y, z + 0.007 * s), knee, 0.0013 * s, leg))
                part(_seg(coll, f"{name}_l{k}{sx}b", knee, foot, 0.0011 * s, leg))
    elif kind == "beetle":
        shell = toon("#1D3A2A", metallic=0.6, rough=0.25, name="bg_beetle")
        part(sphere(f"{name}_b", 0.016 * s, (x, y, z + 0.008 * s), (0.8, 1.15, 0.6), None, mat=shell, outline=0.001, coll=coll, segs=12))
        part(sphere(f"{name}_h", 0.007 * s, (x, y + 0.02 * s, z + 0.006 * s), (1, 0.8, 0.7), None, mat=blk, outline=0, coll=coll, segs=8))
        for k in range(3):
            for sx in (-1, 1):
                part(_seg(coll, f"{name}_l{k}{sx}", (x, y + (k - 1) * 0.008 * s, z + 0.005 * s), (x + sx * 0.02 * s, y + (k - 1) * 0.014 * s, z), 0.0013 * s, leg))
    return root


def bg_garden(coll, opts):
    """A Japanese temple garden at dusk, crawling with bugs (for the AW06 'Guru Guru' bug denim):
    a raked white-gravel sea with circular 'guru guru' ripples swirling round moss-capped rocks, a stepping-stone
    path with an ant trail across it, a big dewy orb web strung between bamboo posts with its spider, a second web
    in the maple, flies over the stone water basin, beetles on the rocks; a lit stone lantern, a stone basin with
    a bamboo spout, moss mounds, ferns and hostas, red and green Japanese maples, a clipped pine, a woven bamboo
    fence, and a temple veranda with glowing paper screens and a dark tiled eave behind."""
    rnd = random.Random(opts.get("seed", 66))
    lights(sky="#5E6B8E", ambient=0.42, sun_color="#FFB98A", sun_energy=1.4, sun_angle=(78, 0, -150), fill=False)
    # sky band behind everything: dusk violet down to a warm horizon
    for k, (c, z, hgt) in enumerate((("#3A3F66", 14, 12), ("#6E5E86", 7, 3), ("#C98A7A", 4.6, 2.2))):
        plane(f"bg_sky{k}", 60, hgt, (0, 16, z), (math.pi / 2, 0, 0), mat=toon(c, emission=0.9, name=f"bg_sky{k}"), coll=coll)
    moss = toon("#3A5424", pattern="fleece", scale=1.6, rough=0.95, contrast=0.45, name="bg_moss")
    plane("ground", 40, 40, (0, 0, 0), mat=moss, coll=coll)
    # raked gravel sea with straight rake lines, and concentric 'guru guru' rings around the rock islands
    gravel = toon("#B9B5AA", pattern="concrete", scale=6.0, rough=0.95, contrast=0.4, name="bg_gravel")
    gx, gy, gw, gd = 0.6, 0.9, 6.0, 3.2
    box("gravel", (gw, gd, 0.04), (gx, gy, 0.02), None, mat=gravel, bevel=0, outline=0, coll=coll)
    ridge = toon("#A8A398", rough=0.95, name="bg_ridge")
    islands = ((1.9, 1.3, 0.55), (-1.4, 1.7, 0.42))
    for k in range(16):  # straight raked lines, broken where the rings are
        yv = gy - gd / 2 + 0.1 + k * 0.2
        xs = [gx - gw / 2 + 0.05]
        cuts = sorted([(ix - (r + 0.62) * math.sqrt(max(0, 1 - ((yv - iy) / (r + 0.62)) ** 2)), ix + (r + 0.62) * math.sqrt(max(0, 1 - ((yv - iy) / (r + 0.62)) ** 2))) for ix, iy, r in islands if abs(yv - iy) < r + 0.62])
        segs, x0 = [], gx - gw / 2 + 0.05
        for a, b in cuts:
            segs.append((x0, a)); x0 = b
        segs.append((x0, gx + gw / 2 - 0.05))
        for j, (a, b) in enumerate(segs):
            if b - a > 0.05:
                cylinder(f"rake{k}_{j}", 0.018, b - a, ((a + b) / 2, yv, 0.04), None, mat=ridge, rot=(0, math.pi / 2, 0), outline=0, coll=coll, verts=6)
    for i, (ix, iy, r) in enumerate(islands):
        for j in range(5):
            torus(f"ring{i}_{j}", r + 0.08 + j * 0.12, 0.018, (ix, iy, 0.04), None, mat=ridge, outline=0, coll=coll, major_seg=48, minor_seg=6)
        stone = toon(rnd.choice(("#6E6B66", "#7E7A72")), pattern="concrete", scale=1.5, rough=0.9, name=f"bg_rock{i}")
        sphere(f"island{i}", r, (ix, iy, 0.12), (1.15, 0.9, 0.75), None, mat=stone, outline=0.006, coll=coll)
        sphere(f"island{i}b", r * 0.55, (ix + r * 0.7, iy - 0.1, 0.06), (1.2, 1, 0.6), None, mat=stone, outline=0.005, coll=coll)
        sphere(f"islandmoss{i}", r * 0.75, (ix - 0.05, iy, r * 0.62), (1.2, 1, 0.35), None, mat=moss, outline=0, coll=coll)
    # stepping-stone path out of the gravel toward camera, with an ant trail marching across it
    stone_m = [toon(c, pattern="concrete", scale=1.2, rough=0.9, name=f"bg_step{k}") for k, c in enumerate(("#8C8880", "#7A766E", "#9A958B"))]
    path = [(-0.9, -0.2), (-0.45, -0.75), (-0.95, -1.3), (-0.5, -1.85), (-0.9, -2.45), (-0.4, -3.0)]
    for k, (x, y) in enumerate(path):
        cylinder(f"step{k}", rnd.uniform(0.26, 0.32), 0.07, (x, y, 0.035), None, mat=stone_m[k % 3], outline=0.004, coll=coll, verts=9, bevel=0.02)
    for k in range(34):  # the ant trail: a wavy line across the stones and moss
        t = k / 33
        ax = -2.8 + t * 3.6
        ay = -1.45 + 0.25 * math.sin(t * 7.0) + t * 0.2
        on = any(math.hypot(ax - x, ay - y) < 0.3 for x, y in path)
        _bug(coll, f"ant{k}", "ant", (ax, ay, 0.072 if on else 0.012), 1.4, math.atan2(0.25 * 7 * math.cos(t * 7) / 3.6 + 0.05, 1) - math.pi / 2 + rnd.uniform(-0.3, 0.3))
    # a crumb the ants are carrying off, and their nest mound
    sphere("ant_nest", 0.16, (-2.9, -1.5, 0.0), (1.4, 1.2, 0.4), "#7A5E3E", outline=0.003, coll=coll)
    cylinder("nest_hole", 0.03, 0.02, (-2.9, -1.5, 0.06), "#1A120C", outline=0, coll=coll)
    # bamboo posts with the big orb web between them, front left of the path
    bam = toon("#B8A25E", rough=0.5, name="bg_bamboo")
    node = toon("#8A7638", name="bg_bnode")
    for k, (x, y) in enumerate(((-1.85, -0.75), (-0.85, -0.8))):
        cylinder(f"wpost{k}", 0.035, 2.1, (x, y, 1.05), None, mat=bam, outline=0.003, coll=coll)
        for j in range(5):
            cylinder(f"wpost{k}n{j}", 0.039, 0.025, (x, y, 0.35 + j * 0.4), None, mat=node, outline=0, coll=coll)
    _web(coll, "web_big", (-1.35, -0.78, 1.4), 0.45, rnd)
    for k, (p, q) in enumerate((((-1.82, -0.76, 1.8), (-1.62, -0.77, 1.7)), ((-0.88, -0.8, 1.85), (-1.08, -0.79, 1.72)), ((-1.35, -0.78, 0.95), (-1.35, -0.78, 0.15)))):
        _seg(coll, f"web_big_anchor{k}", p, q, 0.0018, toon("#E8ECF2", emission=0.35, name="bg_silk"))
    # woven bamboo fence along the back and the right side
    for k in range(48):
        x = -4.4 + k * 0.185
        cylinder(f"fence{k}", 0.04, 1.45 + 0.05 * (k % 2), (x, 2.75, 0.73), None, mat=bam, outline=0.002, coll=coll, verts=8)
    for j in (0.35, 0.8, 1.25):
        cylinder(f"fencerail{j}", 0.03, 8.9, (0, 2.69, j), "#5A4A2A", rot=(0, math.pi / 2, 0), outline=0, coll=coll, verts=8)
        for k in range(24):
            torus(f"tie{j}_{k}", 0.045, 0.008, (-4.2 + k * 0.37, 2.68, j), "#2A1E12", rot=(math.pi / 2, 0, 0), outline=0, coll=coll, major_seg=8, minor_seg=4)
    # temple veranda behind the fence: dark posts, raised wooden deck, glowing paper screens, tiled eave
    wood = toon("#4A3424", pattern="wood", scale=2.0, rough=0.7, name="bg_wood")
    box("engawa", (9.0, 1.4, 0.5), (0, 3.6, 0.55), None, mat=wood, bevel=0.01, outline=0.003, coll=coll)
    shoji_glow = toon("#FFE2B0", emission=2.2, name="bg_shoji")
    for k in range(8):
        x = -3.9 + k * 1.1
        plane(f"shoji{k}", 1.0, 1.9, (x, 4.25, 1.75), (math.pi / 2, 0, 0), mat=shoji_glow, coll=coll)
        for j in range(1, 4):  # kumiko lattice
            box(f"kv{k}_{j}", (0.02, 0.02, 1.9), (x - 0.5 + j * 0.25, 4.22, 1.75), "#2A1E14", bevel=0, outline=0, coll=coll)
        for j in range(1, 6):
            box(f"kh{k}_{j}", (1.0, 0.02, 0.02), (x, 4.22, 0.8 + j * 0.32), "#2A1E14", bevel=0, outline=0, coll=coll)
        box(f"vpost{k}", (0.12, 0.12, 2.6), (x - 0.55, 4.0, 1.6), None, mat=wood, bevel=0.01, outline=0.003, coll=coll)
    tile = toon("#2C2F36", pattern="bricks", scale=2.0, rough=0.5, name="bg_tile")
    eave = box("eave", (10, 1.8, 0.12), (0, 3.7, 3.05), None, mat=tile, bevel=0.02, outline=0.004, coll=coll)
    eave.rotation_euler = (math.radians(-14), 0, 0)
    for k in range(40):
        cylinder(f"tileedge{k}", 0.05, 0.1, (-4.9 + k * 0.25, 2.85, 2.86), "#22252B", rot=(math.pi / 2, 0, 0), outline=0, coll=coll, verts=10)
    box("beam", (10, 0.2, 0.2), (0, 2.95, 2.78), None, mat=wood, bevel=0.01, outline=0.003, coll=coll)
    # stone lantern (lit) on the right
    lx, ly = 1.45, 0.05
    lan = toon("#8E8A80", pattern="concrete", scale=1.5, rough=0.9, name="bg_lantern")
    cylinder("lan_base", 0.22, 0.12, (lx, ly, 0.06), None, mat=lan, outline=0.003, coll=coll, verts=6)
    cylinder("lan_post", 0.08, 0.55, (lx, ly, 0.39), None, mat=lan, outline=0.003, coll=coll, verts=8)
    cylinder("lan_plat", 0.2, 0.08, (lx, ly, 0.7), None, mat=lan, outline=0.003, coll=coll, verts=6)
    box("lan_box", (0.26, 0.26, 0.26), (lx, ly, 0.87), None, mat=lan, bevel=0.01, outline=0.003, coll=coll)
    plane("lan_window", 0.13, 0.13, (lx, ly - 0.132, 0.87), (math.pi / 2, 0, 0), mat=toon("#FFC870", emission=5.0, name="bg_flame"), coll=coll)
    cone("lan_roof", 0.32, 0.2, (lx, ly, 1.1), None, coll=coll, mat=lan)
    sphere("lan_jewel", 0.05, (lx, ly, 1.24), (1, 1, 1.3), None, mat=lan, outline=0.002, coll=coll)
    lt = bpy.data.lights.new("lan_light", "POINT"); lt.energy = 40; lt.color = (1.0, 0.72, 0.4); lt.shadow_soft_size = 0.05
    lo = bpy.data.objects.new("lan_light", lt); coll.objects.link(lo); lo.location = (lx, ly - 0.05, 0.87)
    # stone water basin with a bamboo spout, flies hovering over it
    bx, by = 1.35, -1.75
    sphere("basin", 0.3, (bx, by, 0.2), (1, 1, 0.75), None, mat=lan, outline=0.004, coll=coll)
    cylinder("basin_water", 0.2, 0.01, (bx, by, 0.4), None, mat=toon("#2A3A4A", metallic=0.4, rough=0.05, name="bg_water"), outline=0, coll=coll)
    _seg(coll, "spout", (bx + 0.7, by + 0.2, 0.8), (bx + 0.12, by + 0.02, 0.6), 0.03, bam)
    cylinder("spout_post", 0.04, 0.8, (bx + 0.72, by + 0.2, 0.4), None, mat=bam, outline=0.002, coll=coll)
    for k in range(6):
        _bug(coll, f"fly{k}", "fly", (bx + rnd.uniform(-0.35, 0.35), by + rnd.uniform(-0.3, 0.3), 0.6 + rnd.uniform(0, 0.4)), 1.5, rnd.uniform(0, 6.28))
    # Japanese maples (red and green), a clipped pine, second web in the maple
    for i, (x, y, col, h) in enumerate(((-2.0, 1.9, ("#A8281E", "#C9452A", "#8E1F1A"), 3.0), (2.2, 2.0, ("#5C8F2F", "#7AA83A", "#B8452A"), 2.8))):
        for k in range(4):  # forked trunk
            p = (x, y, 0)
            q = (x + rnd.uniform(-0.5, 0.5), y + rnd.uniform(-0.2, 0.3), h * rnd.uniform(0.55, 0.75))
            _seg(coll, f"maple{i}_t{k}", p, q, 0.06 - k * 0.008, toon("#3A2A22", rough=0.8, name="bg_bark"))
        for k in range(22):
            sphere(f"maple{i}_c{k}", rnd.uniform(0.28, 0.48), (x + rnd.uniform(-1.1, 1.1), y + rnd.uniform(-0.5, 0.6), h * rnd.uniform(0.6, 1.0)), (1.3, 1.1, 0.55), None,
                   mat=toon(rnd.choice(col), pattern="fleece", scale=0.6, rough=0.85, name=f"bg_maple{i}{k % 3}"), outline=0.002, coll=coll)
    _web(coll, "web_maple", (-1.5, 1.5, 1.75), 0.3, rnd, yaw=0.2)
    px, py = -0.4, 2.2
    _seg(coll, "pine_trunk", (px, py, 0), (px + 0.35, py, 1.9), 0.08, toon("#4A3424", rough=0.85, name="bg_pinebark"))
    for k, (dx, z, r) in enumerate(((-0.5, 0.9, 0.55), (0.6, 1.3, 0.5), (0.0, 1.75, 0.45), (0.5, 2.05, 0.35))):
        sphere(f"pine_pad{k}", r, (px + dx, py, z), (1.5, 1.0, 0.35), None, mat=toon("#2E4A2A", pattern="fleece", scale=0.8, rough=0.9, name="bg_pine"), outline=0.003, coll=coll)
    # moss mounds, ferns, hostas, small rocks, fallen maple leaves, beetles on the rocks
    for k in range(10):
        x = rnd.choice((-1, 1)) * rnd.uniform(1.0, 2.6)
        y = rnd.uniform(-3.2, 0.2)
        sphere(f"mossmound{k}", rnd.uniform(0.25, 0.5), (x, y, 0.0), (1.4, 1.2, 0.45), None, mat=moss, outline=0.003, coll=coll)
    for k in range(9):
        x, y = rnd.choice((-1, 1)) * rnd.uniform(1.0, 2.4), rnd.uniform(-3.0, 0.4)
        for f in range(7):
            fr = box(f"fern{k}_{f}", (0.05, 0.4, 0.01), (x, y, 0.18), None, mat=toon("#4E8B3A", rough=0.8, name="bg_fern"), bevel=0.004, outline=0, coll=coll)
            fr.rotation_euler = (0.75, 0, f * math.pi * 2 / 7)
    for k in range(6):
        x, y = rnd.choice((-1, 1)) * rnd.uniform(0.9, 2.2), rnd.uniform(-2.8, -0.4)
        for f in range(6):
            lf = sphere(f"hosta{k}_{f}", 0.14, (x + 0.12 * math.cos(f), y + 0.12 * math.sin(f), 0.12), (0.55, 1.2, 0.12), None,
                        mat=toon("#6E9A4A", rough=0.6, name="bg_hosta"), outline=0.002, coll=coll)
            lf.rotation_euler = (0.5, 0, f + math.pi / 2)
    rocks = []
    for k in range(12):
        x, y = rnd.uniform(-3.8, 3.8), rnd.uniform(-3.2, 0.3)
        if abs(x + 0.7) < 0.6:
            continue
        r = rnd.uniform(0.1, 0.25)
        sphere(f"rock{k}", r, (x, y, 0.04), (1.3, 1, 0.7), None, mat=stone_m[k % 3], outline=0.004, coll=coll)
        rocks.append((x, y, r))
    for k, (x, y, r) in enumerate(rocks[:5]):
        _bug(coll, f"beetle{k}", "beetle", (x, y, 0.04 + r * 0.7), 1.8, rnd.uniform(0, 6.28))
    leaf_m = [toon(c, rough=0.7, name=f"bg_fallen{k}") for k, c in enumerate(("#B8261E", "#D9452A", "#8E1F1A"))]
    for k in range(120):
        plane(f"fallen{k}", 0.06, 0.05, (rnd.uniform(-3.8, 3.8), rnd.uniform(-3.2, 0.6), 0.045 + k * 0.00002), (0, 0, rnd.uniform(0, 6.28)), mat=leaf_m[k % 3], coll=coll)
    # dusk lighting: cool sky fill, warm key from the screens and lantern, soft front
    area_light("shoji_spill", (0, 3.0, 1.6), energy=900, size=8, color="#FFC890", rot=(math.radians(-80), 0, 0))
    area_light("front_soft", (0.6, -4.2, 2.4), energy=480, size=4, color="#DDE4FF", rot=(math.radians(68), 0, 0))
    area_light("rim_warm", (2.5, 1.5, 2.5), energy=350, size=2, color="#FFB070", rot=(math.radians(-60), 0, math.radians(40)))
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_top", (0.4, -2.4, 1.6), (0.1, -1.2, 0.45), energy=700, color=(1.0, 0.95, 0.88), size_deg=32, blend=0.35)
    return {
        "marks": {"center": (0.1, -1.2, 0), "web": (-0.5, -1.5, 20), "lantern": (0.8, -0.9, -20), "gravel": (0.3, -0.5, 0),
                  "left": (-0.9, -1.3, 10), "right": (0.8, -1.3, -10), "front": (0, -2.0, 0), "entrance": (-0.4, -3.6, 0)},
        "surfaces": {"basin": (bx, by, 0.42), "floor": (0.3, -1.0, 0)},
        "seats": {}, "props": {},
        "camera": {"wide": (0.2, -4.8, 1.6), "target": (0, 1.0, 1.0)},
    }


def _planks(coll, pre, w, yr, seam, rnd):
    """Floorboards: thin dark seams between boards, with staggered butt joints."""
    sm = toon(seam, name=f"{pre}_seam")
    y = yr[0]
    k = 0
    while y < yr[1]:
        box(f"{pre}_seam{k}", (w, 0.008, 0.002), (0, y, 0.001), None, mat=sm, bevel=0, outline=0, coll=coll)
        x = -w / 2 + rnd.uniform(0.2, 1.6)
        while x < w / 2:
            box(f"{pre}_butt{k}_{x:.2f}", (0.008, 0.16, 0.002), (x, y + 0.08, 0.001), None, mat=sm, bevel=0, outline=0, coll=coll)
            x += rnd.uniform(1.2, 2.2)
        y += 0.16
        k += 1


def _uc_card(coll, name, pair, h, loc, rot=(0, 0, 0)):
    """One of the real Undercover bug pairs (cut-out photo) as a hanging/lying card."""
    p = _cl(f"uc-bug{pair}")
    if not p:
        return None
    c, _ = P._photo_card(name, p, h, coll)
    c.location = loc
    c.rotation_euler = rot
    return c


def _cone_spool(coll, name, loc, col, h=0.16):
    """Industrial thread cone: paper core with the thread wound on it."""
    x, y, z = loc
    cylinder(f"{name}_core", 0.018, h + 0.02, (x, y, z + (h + 0.02) / 2), "#D8C9A8", outline=0, coll=coll, verts=8)
    cylinder(f"{name}_thread", 0.05, h, (x, y, z + h / 2), None, mat=toon(col, pattern="knit", scale=6, rough=0.6, name=f"uc_thr_{col}"), r2=0.03, outline=0.002, coll=coll, verts=14)


def uc_embroidery(coll, opts):
    """A small Tokyo denim embroidery workshop: grey-green plaster walls, worn wood floor, fluorescent
    tubes; a long multi-head embroidery machine against the back wall (four heads with needle bars and
    presser feet, a thread tree of black, grey and brown cones on top, a glowing control screen, hoops
    clamped on denim), a wall of thread cones on a pegboard; a cutting table with one of the real bug
    pairs laid flat, embroidery hoops, pattern sheets of fly/ant/spider drawings, scissors, a tape
    measure, chalk and loose spools; a pinboard of bug patterns; a single-needle machine with its lamp;
    rolls of indigo denim on a shelf; frosted windows; an embroiderer at the machine.
    rack 'jeans_hero' adds a hard light from above on the centre mark."""
    rnd = random.Random(opts.get("seed", 606))
    w, d, h = 8.0, 7.0, 3.2
    plane("floor", w, d + 4, (0, -2, 0), mat=toon("#6A5442", pattern="concrete", scale=0.5, rough=0.75, contrast=0.15, name="ue_floor"), coll=coll)
    _planks(coll, "ue", w, (-6.0, d / 2), "#4A3A2C", rnd)
    wall = toon("#A9B0A2", pattern="plaster", contrast=0.15, name="ue_wall")
    plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=wall, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 4, h, (sx * w / 2, -2, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=wall, coll=coll)
    plane("ceiling", w, d + 4, (0, -2, h), (math.pi, 0, 0), mat=toon("#D8D8D2", name="ue_ceil"), coll=coll)
    box("skirting", (w, 0.03, 0.12), (0, d / 2 - 0.015, 0.06), "#5A4636", bevel=0, outline=0, coll=coll)
    tube = toon("#F4FAFF", emission=6.0, name="ue_tube")
    for k, (tx, ty) in enumerate(((-1.6, 1.6), (1.6, 1.6), (-1.6, -0.8), (1.6, -0.8))):
        box(f"trough{k}", (0.2, 1.3, 0.07), (tx, ty, h - 0.04), "#C9CCCE", bevel=0.01, outline=0.002, coll=coll)
        for j in (-1, 1):
            cylinder(f"tube{k}{j}", 0.017, 1.2, (tx + j * 0.045, ty, h - 0.09), None, mat=tube, rot=(math.pi / 2, 0, 0), outline=0, coll=coll, verts=8)
    # frosted windows high on the left wall
    for k in range(3):
        plane(f"window{k}", 1.0, 0.8, (-w / 2 + 0.02, -1.5 + k * 1.4, 2.2), (math.pi / 2, 0, math.pi / 2), mat=toon("#E6EEF2", emission=1.6, name="ue_frost"), coll=coll)
        box(f"wframe{k}", (0.04, 1.06, 0.86), (-w / 2 + 0.03, -1.5 + k * 1.4, 2.2), "#3A3A3C", bevel=0, outline=0.002, coll=coll)
        box(f"wbar{k}", (0.05, 0.03, 0.8), (-w / 2 + 0.04, -1.5 + k * 1.4, 2.2), "#3A3A3C", bevel=0, outline=0, coll=coll)
    # ---- the multi-head embroidery machine along the back wall
    my = d / 2 - 0.65
    body = toon("#DCDCD4", rough=0.4, name="ue_machine")
    green = toon("#3E6E5A", rough=0.45, name="ue_machine_green")
    box("emb_table", (4.2, 1.0, 0.06), (0, my - 0.15, 0.92), None, mat=body, bevel=0.01, outline=0.003, coll=coll)
    box("emb_base", (4.2, 0.9, 0.86), (0, my - 0.1, 0.45), None, mat=green, bevel=0.02, outline=0.003, coll=coll)
    box("emb_beam", (4.2, 0.4, 0.42), (0, my + 0.15, 1.55), None, mat=body, bevel=0.02, outline=0.003, coll=coll)
    for k in range(4):
        hx = -1.5 + k * 1.0
        box(f"emb_head{k}", (0.32, 0.5, 0.42), (hx, my - 0.1, 1.45), None, mat=green, bevel=0.03, outline=0.003, coll=coll)
        for j in range(6):  # the needle bars across the front
            cylinder(f"emb_bar{k}_{j}", 0.008, 0.22, (hx - 0.1 + j * 0.04, my - 0.36, 1.2), "#B8BCC0", outline=0, coll=coll, verts=6)
        cylinder(f"emb_foot{k}", 0.02, 0.05, (hx, my - 0.36, 1.03), "#8A8E92", outline=0, coll=coll, verts=8)
        torus(f"emb_hoop{k}", 0.17, 0.012, (hx, my - 0.33, 0.965), "#2A2A2C", outline=0, coll=coll, major_seg=24, minor_seg=6)
        plane(f"emb_denim{k}", 0.6, 0.5, (hx, my - 0.3, 0.955), mat=toon("#26324A", pattern="denim", scale=2.0, name="ue_denim"), coll=coll)
        if k in (1, 2):  # a half-stitched fly in the hoop
            _bug(coll, f"emb_fly{k}", "fly", (hx, my - 0.33, 0.962), 2.0, 0.0)
        for j in range(6):  # thread tree on top: a cone per needle
            _cone_spool(coll, f"emb_cone{k}_{j}", (hx - 0.25 + j * 0.1, my + 0.2, 1.76), rnd.choice(["#0E0E10", "#0E0E10", "#4A4C50", "#5A4030", "#8A8C90", "#2A2C30"]))
        for j in range(6):
            _seg(coll, f"emb_threadline{k}_{j}", (hx - 0.25 + j * 0.1, my + 0.2, 1.95), (hx - 0.1 + j * 0.04, my - 0.33, 1.35), 0.0015, toon("#2A2A2C", name="ue_line"))
    box("emb_panel", (0.5, 0.06, 0.32), (1.75, my - 0.42, 1.3), "#2A2A2C", bevel=0.01, outline=0.002, coll=coll)
    plane("emb_screen", 0.38, 0.22, (1.75, my - 0.455, 1.32), (math.pi / 2, 0, 0), mat=toon("#7EE0C0", emission=2.5, name="ue_screen"), coll=coll)
    for j in range(4):
        cylinder(f"emb_btn{j}", 0.014, 0.01, (1.6 + j * 0.1, my - 0.455, 1.18), ["#C9302A", "#3A9A4A", "#E0C03A", "#2A2A2C"][j], rot=(math.pi / 2, 0, 0), outline=0, coll=coll, verts=8)
    # ---- pegboard wall of thread cones (right wall)
    box("pegboard", (0.04, 2.6, 1.6), (w / 2 - 0.03, 1.0, 1.7), "#B89A70", bevel=0, outline=0.002, coll=coll)
    cols = ["#0E0E10", "#2A2C30", "#4A4C50", "#6A6C70", "#8A8C90", "#B0B2B6", "#5A4030", "#7A5A3A", "#2E3E5E", "#3E5A3A", "#8E2A26", "#C9C0A8"]
    for r in range(5):
        for k in range(10):
            _cone_spool(coll, f"wallcone{r}_{k}", (w / 2 - 0.12, -0.15 + k * 0.25, 1.0 + r * 0.3), cols[(r * 3 + k) % len(cols)], h=0.13)
    # ---- shelf of denim rolls (left wall)
    for z in (0.5, 1.2):
        box(f"rollshelf{z}", (0.6, 2.4, 0.04), (-w / 2 + 0.32, 1.4, z), "#6E5236", bevel=0.005, outline=0.002, coll=coll)
    for k in range(6):
        cylinder(f"roll{k}", 0.13, 0.55, (-w / 2 + 0.32, 0.45 + (k % 3) * 0.8, 0.65 + (k // 3) * 0.7), None,
                 mat=toon(["#1E2A44", "#2B3A5C", "#141A2A"][k % 3], pattern="denim", scale=2.5, name=f"ue_roll{k % 3}"), rot=(0, math.pi / 2, 0), outline=0.003, coll=coll)
    # ---- pinboard of bug patterns (back wall, left of the machine)
    box("pinboard", (1.3, 0.04, 1.0), (-3.1, d / 2 - 0.03, 1.9), "#A07A4E", bevel=0.005, outline=0.003, coll=coll)
    for k in range(4):
        img = _cl(f"uc-pattern{k}")
        if img:
            P.image_panel(f"pin_sheet{k}", img, height=0.42, loc=(-3.4 + (k % 2) * 0.6, d / 2 - 0.055, 2.15 - (k // 2) * 0.48), rot=(math.pi / 2, 0, rnd.uniform(-0.05, 0.05)), emission=0.15, coll=coll)
        sphere(f"pin{k}", 0.012, (-3.4 + (k % 2) * 0.6, d / 2 - 0.07, 2.35 - (k // 2) * 0.48), (1, 1, 1), "#C9302A", outline=0, coll=coll, segs=6)
    # ---- cutting table: a real pair laid out flat, hoops, patterns, tools
    ty = 0.55
    tx = -1.25
    box("table_top", (1.9, 1.1, 0.05), (tx, ty, 0.88), "#C9B48E", bevel=0.008, outline=0.003, coll=coll)
    box("table_mat", (1.7, 0.95, 0.006), (tx, ty, 0.908), "#3E6E5A", bevel=0, outline=0, coll=coll)
    for sx in (1, -1):
        for sy in (1, -1):
            box(f"tleg{sx}{sy}", (0.06, 0.06, 0.86), (tx + sx * 0.88, ty + sy * 0.48, 0.43), "#3A3A3C", bevel=0.005, outline=0.002, coll=coll)
    _uc_card(coll, "table_pair", "dark", 0.95, (tx - 0.25, ty + 0.03, 0.94), (-math.pi / 2, 0, math.pi / 2 + 0.08))
    for k in range(2):
        img = _cl(f"uc-pattern{k + 2}")
        if img:
            P.image_panel(f"table_sheet{k}", img, height=0.36, loc=(tx + 0.5 + k * 0.12, ty + 0.15 - k * 0.2, 0.913 + k * 0.002), rot=(0, 0, 0.2 - k * 0.4), emission=0.1, coll=coll)
    torus("hoop_big", 0.13, 0.012, (tx + 0.65, ty - 0.32, 0.925), "#B08A5A", outline=0, coll=coll, major_seg=24, minor_seg=6)
    torus("hoop_small", 0.09, 0.01, (tx + 0.35, ty - 0.38, 0.922), "#B08A5A", outline=0, coll=coll, major_seg=24, minor_seg=6)
    for sx in (1, -1):  # scissors
        box(f"scissor_blade{sx}", (0.18, 0.015, 0.006), (tx + 0.1, ty - 0.42, 0.915), "#B8BCC0", bevel=0, outline=0, coll=coll, rot=(0, 0, 0.35 + sx * 0.12))
        torus(f"scissor_ring{sx}", 0.025, 0.007, (tx + 0.0, ty - 0.45 + sx * 0.03, 0.915), "#1A1A1C", outline=0, coll=coll, major_seg=12, minor_seg=4)
    torus("tape", 0.06, 0.02, (tx - 0.75, ty - 0.35, 0.925), "#E0C03A", outline=0.002, coll=coll, major_seg=16, minor_seg=6)
    box("chalk", (0.06, 0.04, 0.008), (tx - 0.6, ty + 0.4, 0.914), "#E8E4DA", bevel=0.003, outline=0, coll=coll)
    for k in range(5):
        cylinder(f"spool{k}", 0.025, 0.05, (tx + 0.75 - k * 0.07, ty + 0.42, 0.935), ["#0E0E10", "#4A4C50", "#5A4030", "#8A8C90", "#0E0E10"][k], outline=0.002, coll=coll, verts=10)
    # ---- single-needle machine on its own table with a gooseneck lamp (right)
    sx_, sy_ = 2.4, 0.6
    box("sm_table", (1.2, 0.6, 0.05), (sx_, sy_, 0.75), "#8A6A48", bevel=0.005, outline=0.002, coll=coll)
    box("sm_legs", (1.1, 0.5, 0.72), (sx_, sy_, 0.37), "#3A3A3C", bevel=0.01, outline=0.002, coll=coll)
    box("sm_base", (0.5, 0.2, 0.1), (sx_, sy_, 0.83), "#1E1E20", bevel=0.02, outline=0.002, coll=coll)
    box("sm_pillar", (0.1, 0.18, 0.3), (sx_ + 0.2, sy_, 1.0), "#1E1E20", bevel=0.02, outline=0.002, coll=coll)
    box("sm_arm", (0.48, 0.16, 0.1), (sx_, sy_, 1.13), "#1E1E20", bevel=0.03, outline=0.002, coll=coll)
    box("sm_head", (0.08, 0.15, 0.22), (sx_ - 0.22, sy_, 1.02), "#1E1E20", bevel=0.02, outline=0.002, coll=coll)
    cylinder("sm_wheel", 0.08, 0.04, (sx_ + 0.27, sy_, 1.08), "#6E6E70", rot=(0, math.pi / 2, 0), outline=0.002, coll=coll)
    _seg(coll, "lamp_arm", (sx_ - 0.5, sy_ + 0.2, 0.78), (sx_ - 0.35, sy_ + 0.05, 1.25), 0.012, toon("#2A2A2C", name="ue_lamp"))
    cone("lamp_shade", 0.08, 0.12, (sx_ - 0.3, sy_, 1.22), "#2A2A2C", rot=(math.pi, 0, 0), coll=coll)
    lt = bpy.data.lights.new("sm_lamp", "SPOT"); lt.energy = 60; lt.color = (1.0, 0.85, 0.65); lt.spot_size = math.radians(70)
    lo = bpy.data.objects.new("sm_lamp", lt); coll.objects.link(lo); lo.location = (sx_ - 0.3, sy_, 1.15)
    box("stool", (0.35, 0.35, 0.05), (sx_ - 0.1, sy_ - 0.55, 0.5), "#6E5236", bevel=0.01, outline=0.002, coll=coll)
    cylinder("stool_leg", 0.03, 0.48, (sx_ - 0.1, sy_ - 0.55, 0.24), "#3A3A3C", outline=0, coll=coll)
    # scraps of denim and thread ends on the floor, a bin of offcuts, the embroiderer
    for k in range(40):
        plane(f"scrap{k}", rnd.uniform(0.04, 0.14), rnd.uniform(0.03, 0.09), (rnd.uniform(-3.5, 3.5), rnd.uniform(-2.5, 2.8), 0.002 + k * 0.00002), (0, 0, rnd.uniform(0, 6.28)),
              mat=toon(rnd.choice(["#26324A", "#1E2A44", "#3A4A6A", "#0E0E10"]), name=f"ue_scrap{k % 4}"), coll=coll)
    cylinder("bin", 0.22, 0.45, (3.4, -0.6, 0.225), "#3E4248", outline=0.003, coll=coll)
    for k in range(6):
        sphere(f"bin_scrap{k}", 0.08, (3.4 + rnd.uniform(-0.1, 0.1), -0.6 + rnd.uniform(-0.1, 0.1), 0.45), (1.3, 1, 0.5), rnd.choice(["#26324A", "#3A4A6A"]), outline=0, coll=coll)
    person(coll, "embroiderer", 1.05, my - 1.05, yaw=180, seed=4402, top="#2A2C30")
    box("apron", (0.32, 0.02, 0.5), (1.05, my - 0.9, 1.1), "#3E6E5A", bevel=0.01, outline=0.002, coll=coll)
    lights(sky="#E6EAEE", ambient=0.3, sun_color="#F4F8FF", sun_energy=0.5, sun_angle=(60, 0, 30), fill=False)
    area_light("tubes", (0, 0.4, h - 0.2), energy=520, size=4, color="#F4F8FF", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -3.8, 2.0), energy=420, size=3.5, color="#FFF2E2", rot=(math.radians(72), 0, 0))
    area_light("window_fill", (-w / 2 + 0.3, 0, 2.2), energy=260, size=3, color="#DDE8F4", rot=(0, math.radians(-80), 0))
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_top", (0.4, -2.2, 1.6), (0.0, -0.6, 0.45), energy=700, color=(1.0, 0.97, 0.92), size_deg=32, blend=0.35)
    return {
        "marks": {"center": (0, -0.6, 0), "machine": (-0.6, my - 1.15, 0), "table": (tx + 0.3, ty - 0.95, 0), "threads": (w / 2 - 1.0, 0.2, -70),
                  "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.8, 0), "entrance": (-1.5, -3.6, 0)},
        "surfaces": {"table": (tx + 0.4, ty, 0.91), "floor": (0.3, -0.5, 0)},
        "seats": {"stool": (sx_ - 0.1, sy_ - 0.55, 0)}, "props": {},
        "camera": {"wide": (0.2, -4.4, 1.6), "target": (0, 1.4, 1.1)},
    }


def _hood_model(coll, name, x, y, yaw, seed, look):
    """An AW06 look as in the firstVIEW runway photos: the whole head wrapped in a padded hood (cream,
    grey or taupe) twisted up into a topknot, tiny eye slits, studs and a short chain across the face;
    cream shaggy fur coats with wide cream trousers, or grey layered knits and long grey coats with a
    knitted scarf wound round the neck, slim trousers tucked into boots."""
    pal = {"cream": ("#E3D8C0", "#D9CDB4"), "grey": ("#7E7C78", "#6A6864"), "taupe": ("#A89A84", "#968A76"), "white": ("#EEE8DA", "#E2DACA")}
    top, legc = pal[look[0]]
    root = person(coll, name, x, y, yaw=yaw, seed=seed, top=top)
    hip = 0.84
    for o in root.children:
        if o.name.endswith("_hair"):
            o.hide_render = True
            o.hide_viewport = True
        if "_leg" in o.name:
            o.data.materials.clear()
            o.data.materials.append(toon(legc, pattern="canvas", rough=0.85, name=f"uc_trouser_{look[0]}"))
    hm = toon(pal[look[0]][0] if look[1] != "dark" else "#3A3836", pattern="knit", scale=2.0, rough=0.9, name=f"uc_wrap_{look[0]}_{look[1]}")
    parts = [sphere(f"{name}_hood", 0.15, (0, 0.005, hip + 0.73), (1, 1.05, 1.15), None, mat=hm, outline=0.004, coll=coll)]
    for k in range(4):  # wrapping bands round the head
        parts.append(torus(f"{name}_wrap{k}", 0.148 - abs(k - 1.5) * 0.012, 0.014, (0, 0.005, hip + 0.66 + k * 0.05), None, mat=hm, rot=(0.12 * (k % 2), 0, 0), outline=0.002, coll=coll, major_seg=20, minor_seg=6))
    parts.append(sphere(f"{name}_knot", 0.065, (0, 0.03, hip + 0.92), (1, 1, 1.2), None, mat=hm, outline=0.003, coll=coll))
    parts.append(torus(f"{name}_knotband", 0.05, 0.014, (0, 0.03, hip + 0.88), None, mat=hm, outline=0, coll=coll, major_seg=14, minor_seg=5))
    parts.append(cylinder(f"{name}_hoodneck", 0.1, 0.12, (0, 0, hip + 0.6), None, mat=hm, outline=0.003, coll=coll))
    slit = toon("#0A0A0A", name="uc_slit")
    for sx in (1, -1):
        parts.append(box(f"{name}_slit{sx}", (0.04, 0.01, 0.008), (sx * 0.045, -0.155, hip + 0.76), None, mat=slit, bevel=0, outline=0, coll=coll))
    steel = toon("#C9CCD0", metallic=0.9, rough=0.25, name="uc_steel")
    for k in range(7):  # studs round the face
        a = -1.2 + k * 0.4
        parts.append(sphere(f"{name}_stud{k}", 0.009, (0.13 * math.sin(a), -0.13 * math.cos(a) - 0.02, hip + 0.82 - 0.02 * abs(k - 3)), (1, 1, 1), None, mat=steel, outline=0, coll=coll, segs=6))
    for k in range(9):  # a short chain swagged across the lower face
        t = k / 8
        parts.append(torus(f"{name}_chain{k}", 0.011, 0.003, (-0.11 + 0.22 * t, -0.16, hip + 0.69 - 0.035 * math.sin(t * math.pi)), None,
                           mat=steel, rot=(math.pi / 2 * (k % 2), 0, 0), outline=0, coll=coll, major_seg=8, minor_seg=4))
    if "fur" in look:  # big shaggy coat
        fur = toon(pal[look[0]][1], pattern="fleece", scale=4.0, rough=1.0, contrast=0.45, name=f"uc_fur_{look[0]}")
        frnd = random.Random(seed)
        parts.append(sphere(f"{name}_furbody", 0.24, (0, 0, hip + 0.38), (1, 0.8, 1.25), None, mat=fur, outline=0.003, coll=coll))
        for k in range(46):  # shaggy clumps hanging every which way
            a = frnd.uniform(0, 2 * math.pi)
            z = frnd.uniform(0.08, 0.62)
            r = 0.22 * (0.8 + 0.25 * math.sin(z * 4))
            cl = sphere(f"{name}_fur{k}", frnd.uniform(0.05, 0.09), (r * math.cos(a), r * 0.8 * math.sin(a), hip + z), (0.8, 0.8, frnd.uniform(1.3, 2.0)), None, mat=fur, outline=0, coll=coll, segs=8)
            cl.rotation_euler = (frnd.uniform(-0.4, 0.4), frnd.uniform(-0.4, 0.4), 0)
            parts.append(cl)
    if "coat" in look:  # long coat to the shin
        cm = toon(top, pattern="canvas", rough=0.85, name=f"uc_coat_{look[0]}")
        parts.append(cone(f"{name}_coat", 0.21, 0.75, (0, 0, hip + 0.05), None, coll=coll, mat=cm))
    if "scarf" in look:
        sm = toon("#5A5854" if look[0] != "cream" else "#CFC4AC", pattern="knit", scale=3.0, rough=0.95, name=f"uc_scarf_{look[0]}")
        for k in range(3):
            parts.append(torus(f"{name}_scarf{k}", 0.12 - k * 0.01, 0.035, (0, 0, hip + 0.6 - k * 0.05), None, mat=sm, rot=(0.25 * (k - 1), 0, 0), outline=0.002, coll=coll, major_seg=16, minor_seg=6))
        parts.append(box(f"{name}_scarfend", (0.08, 0.04, 0.45), (0.06, -0.16, hip + 0.35), None, mat=sm, bevel=0.02, outline=0.002, coll=coll, rot=(0, 0.15, 0)))
    if "wide" in look:  # wide cream trousers
        tm = toon(legc, pattern="canvas", rough=0.85, name=f"uc_wide_{look[0]}")
        for sx in (1, -1):
            parts.append(cone(f"{name}_wide{sx}", 0.1, 0.8, (sx * 0.09, 0, 0.42), None, coll=coll, mat=tm))
    for o in parts:
        o.parent = root
    return root


UC_LOOKS = [("cream", "x", "fur", "wide"), ("grey", "x", "scarf"), ("grey", "x", "coat", "scarf"), ("cream", "x", "fur", "wide"),
            ("taupe", "x", "coat"), ("white", "x", "fur", "wide"), ("grey", "dark", "coat", "scarf")]


def uc_guru_runway(coll, opts):
    """Undercover AW06 at La Cigale, Paris (27 Feb 2006), as the firstVIEW runway photos show it: the
    theatre blacked out; the models walk at floor level on old dark wooden stage boards, worn and
    dusty, through broken, dappled pools of hard white light; the audience sits right at the edge of
    the walk on rows of chairs, in the dark, dressed in black; photographers bank up at the end.
    Faceless models in wrapped, studded, chained hoods; cream shaggy furs, wide cream trousers,
    grey layered knits and long grey coats. rack 'lights_down' drops it to a single pool of light."""
    rnd = random.Random(opts.get("seed", 2006))
    dark = opts.get("rack") == "lights_down"
    w, d, h = 16.0, 26.0, 9.0
    black = toon("#050506", rough=0.95, name="ug_black")
    boards = toon("#2A2420", pattern="concrete", scale=0.8, rough=0.65, contrast=0.25, name="ug_boards")
    plane("floor", w, d + 16, (0, -8, 0), mat=boards, coll=coll)
    seam = toon("#120F0D", name="ug_seam")
    # old stage boards running along the walk, with butt joints
    for i in range(int(w / 0.14)):
        x = -w / 2 + i * 0.14
        box(f"ug_board{i}", (0.008, d + 16, 0.002), (x, -8, 0.001), None, mat=seam, bevel=0, outline=0, coll=coll)
        yy = -d / 2 - 8 + rnd.uniform(0, 2.5)
        while yy < d / 2:
            box(f"ug_butt{i}_{yy:.1f}", (0.14, 0.008, 0.002), (x + 0.07, yy, 0.001), None, mat=seam, bevel=0, outline=0, coll=coll)
            yy += rnd.uniform(1.8, 3.2)
    dust = [toon(c, rough=0.9, name=f"ug_dust{j}") for j, c in enumerate(("#3E3832", "#48413A", "#362F2A"))]
    for i in range(160):  # dusty, scuffed patches and tape marks on the boards
        sphere(f"ug_scuff{i}", rnd.uniform(0.05, 0.35), (rnd.uniform(-2.2, 2.2), rnd.uniform(-d / 2, d / 2 - 1), 0.0), (rnd.uniform(1, 2.5), 1, 0.004), None, mat=dust[i % 3], outline=0, coll=coll, segs=8)
    for i in range(10):
        box(f"ug_tape{i}", (0.12, 0.025, 0.002), (rnd.choice((-1.3, 1.3)), -d / 2 + 2 + i * 2.2, 0.002), "#8E8A80", bevel=0, outline=0, coll=coll, rot=(0, 0, rnd.uniform(-0.3, 0.3)))
    plane("ceiling", w, d + 16, (0, -8, h), (math.pi, 0, 0), mat=black, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 16, h, (sx * w / 2, -8, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=black, coll=coll)
    plane("front_wall", w, h, (0, -d / 2 - 16, h / 2), (-math.pi / 2, 0, 0), mat=black, coll=coll)
    by = d / 2
    plane("back_wall", w, h, (0, by, h / 2), (math.pi / 2, 0, 0), mat=black, coll=coll)
    # black drapes upstage, hanging in folds
    for i in range(40):
        box(f"ug_drape{i}", (0.42, 0.12, h), (-8 + i * 0.4, by - 0.3 - 0.06 * (i % 2), h / 2), "#0B0B0C", bevel=0.05, outline=0, coll=coll)
    # audience on rows of chairs right at the edge of the walk, in the dark
    chair = toon("#0E0E10", name="ug_chair")
    k = 0
    for sx in (1, -1):
        for row in range(3):
            x = sx * (1.75 + row * 0.75)
            yy = -d / 2 + 3.2
            while yy < d / 2 - 3.5:
                box(f"ug_seat{k}", (0.42, 0.42, 0.04), (x, yy, 0.45), None, mat=chair, bevel=0.005, outline=0, coll=coll)
                box(f"ug_back{k}", (0.04, 0.42, 0.42), (x + sx * 0.2, yy, 0.68), None, mat=chair, bevel=0.005, outline=0, coll=coll)
                if rnd.random() < 0.92:
                    person(coll, f"guest{k}", x, yy, yaw=-sx * 90, seated=True, seed=rnd.randint(0, 9999),
                           top=rnd.choice(["#0E0E10", "#16161A", "#1E1E24", "#2A2A30", "#0E0E10", "#3A3630", "#D9D2C2"]),
                           prop="camera" if (row == 0 and rnd.random() < 0.05) else None)
                yy += 0.5
                k += 1
    for i in range(12):  # photographers' riser at the end
        person(coll, f"photog{i}", -3.0 + i * 0.55, -d / 2 + 0.8 + (i % 3) * 0.35, yaw=0, seed=8100 + i, top="#141416", prop="camera")
        p = bpy.data.objects[f"photog{i}"]
        p.location.z = (i % 3) * 0.25
    box("ug_riser", (7.0, 1.4, 0.5), (0, -d / 2 + 1.1, 0.0), "#0B0B0C", bevel=0, outline=0, coll=coll)
    # the models walking the boards
    for i, (mx, my, yaw) in enumerate([(-0.35, by - 8.0, 0), (0.4, by - 3.5, 180), (0.0, by - 1.6, 0), (-0.3, -3.3, -10)]):
        _hood_model(coll, f"look{i}", mx, my, yaw, 990 + i, UC_LOOKS[(i + int(opts.get("seed", 0))) % len(UC_LOOKS)])
    # hard white pools of light down the walk, broken up like light through a gobo
    pools = 1 if dark else 7
    for i in range(pools):
        yy = (-3.0 if dark else -d / 2 + 3.5 + i * 3.2)
        _spot(coll, f"pool{i}", (rnd.uniform(-0.4, 0.4), yy - 1.2, h - 1.0), (0, yy, 0), energy=1800 if not dark else 1400, color=(1.0, 0.98, 0.94), size_deg=26, blend=0.25)
    for i in range(90):  # dappled flecks of light on the boards (the broken edges of the pools)
        yy = rnd.uniform(-d / 2 + 2, d / 2 - 2)
        sphere(f"ug_fleck{i}", rnd.uniform(0.03, 0.1), (rnd.uniform(-1.0, 1.0), yy, 0.0), (rnd.uniform(1, 2.2), 1, 0.003), None,
               mat=toon("#6E665C", rough=0.9, name="ug_fleck"), outline=0, coll=coll, segs=8)
    lights(sky="#010101", ambient=0.04, sun_color="#FFF4E6", sun_energy=0.05, sun_angle=(55, 0, 20), fill=False)
    area_light("audience_spill", (0, -2, 4.5), energy=70 if not dark else 25, size=8, color="#E8E2D8", rot=(0, 0, 0))
    area_light("front_soft", (0, -d / 2 - 1.0, 2.8), energy=380 if not dark else 160, size=5, color="#FFF2E2", rot=(math.radians(75), 0, 0))
    return {
        "marks": {"center": (0, -1.0, 0), "runway_start": (-0.3, by - 1.5, 0), "runway_mid": (-0.3, 2.0, 0), "runway_end": (-0.3, -8.0, 0),
                  "host": (0.9, -5.6, -15), "back": (0, 4.0, 0), "front": (0, -4.0, 0), "left": (-0.8, -2.0, 0), "right": (0.9, -3.0, -10),
                  "entrance": (-0.3, by - 0.8, 0), "exit": (0.4, by - 0.8, 180)},
        "surfaces": {"floor": (0.4, -1.0, 0)}, "seats": {}, "props": {},
        "camera": {"wide": (0, -d / 2 + 2.0, 1.6), "target": (0, 2.0, 1.1)},
    }


def uc_tokyo_shop(coll, opts):
    """A small Tokyo archive shop at night: bare concrete walls, a worn plank floor, bare bulbs on cords
    and a few track spots; a back rail of the real bug pairs (photo cards) between dark jackets; wall
    shelves of folded denim stacks; a glass case of folded pairs and silver rings; boots lined up on a
    low riser; a counter with a till, a small CRT, a stack of old magazines and a cat figurine; abstract
    posters (spirals, a spider, flies); a tall mirror; a plant; a front window onto a night street with
    signs glowing; a clerk. rack 'jeans_hero' adds a hard light on the centre mark."""
    rnd = random.Random(opts.get("seed", 1990))
    w, d, h = 6.5, 6.0, 3.0
    plane("floor", w, d + 4, (0, -2, 0), mat=toon("#5A4230", pattern="concrete", scale=0.5, rough=0.7, contrast=0.15, name="ut_floor"), coll=coll)
    _planks(coll, "ut", w, (-6.0, d / 2), "#3A2A1E", rnd)
    wall = toon("#8E8C88", pattern="concrete", scale=0.7, contrast=0.22, name="ut_wall")
    plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=wall, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 4, h, (sx * w / 2, -2, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=wall, coll=coll)
    plane("ceiling", w, d + 4, (0, -2, h), (math.pi, 0, 0), mat=toon("#1E1E20", name="ut_ceil"), coll=coll)
    for k in range(4):  # form-tie holes in the concrete
        for j in range(3):
            cylinder(f"tie{k}{j}", 0.02, 0.01, (-2.4 + k * 1.6, d / 2 - 0.005, 0.6 + j * 0.9), "#5A5856", rot=(math.pi / 2, 0, 0), outline=0, coll=coll, verts=8)
    steel = toon("#1A1A1C", metallic=0.7, rough=0.35, name="ut_steel")
    # back rail: the three real pairs between dark jackets
    ry = d / 2 - 0.45
    cylinder("rail", 0.02, 3.6, (0, ry, 2.05), None, mat=steel, rot=(0, math.pi / 2, 0), outline=0, coll=coll)
    for sx in (1, -1):
        cylinder(f"rail_drop{sx}", 0.015, 0.95, (sx * 1.8, ry, 2.5), None, mat=steel, outline=0, coll=coll)
    hang = ["jacket", "dark", "jacket", "blue", "jacket", "cord", "jacket"]
    for k, kind in enumerate(hang):
        x = -1.5 + k * 0.5
        torus(f"hook{k}", 0.03, 0.004, (x, ry, 2.06), "#8A8E92", rot=(math.pi / 2, 0, 0), outline=0, coll=coll, major_seg=10, minor_seg=4)
        if kind == "jacket":
            box(f"jacket{k}", (0.42, 0.12, 0.72), (x, ry, 1.65), rnd.choice(["#141416", "#1E1E22", "#2A2A2E"]), bevel=0.05, outline=0.003, coll=coll)
            box(f"jsleeve{k}", (0.08, 0.1, 0.6), (x + 0.2, ry - 0.02, 1.62), rnd.choice(["#141416", "#1E1E22"]), bevel=0.03, outline=0.002, coll=coll)
        else:
            _uc_card(coll, f"rail_{kind}", kind, 1.15, (x, ry - 0.02, 0.9), (0, 0, 0))
    # wall shelves of folded denim (left wall)
    for z in (0.55, 1.05, 1.55, 2.05):
        box(f"shelf{z}", (0.45, 2.6, 0.04), (-w / 2 + 0.25, 0.6, z), "#4A3424", bevel=0.005, outline=0.002, coll=coll)
        for k in range(5):
            for j in range(rnd.randint(2, 4)):
                box(f"fold{z}_{k}_{j}", (0.36, 0.38, 0.06), (-w / 2 + 0.26, -0.5 + k * 0.52, z + 0.05 + j * 0.065), None,
                    mat=toon(rnd.choice(["#1E2A44", "#2B3A5C", "#3A4A6A", "#141416", "#26324A"]), pattern="denim", scale=3.0, name=f"ut_fold{(k + j) % 5}"), bevel=0.02, outline=0.002, coll=coll)
    # glass case with folded pairs and rings
    cx, cy = -1.7, 0.2
    box("case_base", (1.4, 0.6, 0.8), (cx, cy, 0.4), "#141416", bevel=0.01, outline=0.003, coll=coll)
    box("case_glass", (1.4, 0.6, 0.32), (cx, cy, 0.97), None, mat=_glass_mat(), bevel=0, outline=0.002, coll=coll)
    box("case_top", (1.42, 0.62, 0.02), (cx, cy, 1.14), None, mat=_glass_mat(), bevel=0, outline=0.002, coll=coll)
    for k in range(3):
        box(f"case_fold{k}", (0.32, 0.36, 0.06), (cx - 0.45 + k * 0.42, cy, 0.84), None,
            mat=toon(["#26324A", "#141416", "#3A4A6A"][k], pattern="denim", scale=3.0, name=f"ut_cfold{k}"), bevel=0.02, outline=0.002, coll=coll)
        torus(f"case_ring{k}", 0.025, 0.007, (cx - 0.45 + k * 0.42, cy - 0.22, 0.82), "#C9CCD0", outline=0, coll=coll, major_seg=12, minor_seg=5)
    plane("case_glow", 1.3, 0.5, (cx, cy, 1.12), (math.pi, 0, 0), mat=toon("#FFF6E8", emission=3.0, name="ut_caselight"), coll=coll)
    # boots on a low riser along the right wall
    box("boot_riser", (0.5, 2.0, 0.15), (w / 2 - 0.3, -0.3, 0.075), "#2A2A2E", bevel=0.01, outline=0.002, coll=coll)
    for k in range(4):
        y = -1.05 + k * 0.5
        box(f"boot{k}", (0.12, 0.3, 0.09), (w / 2 - 0.3, y, 0.2), "#0B0B0C", bevel=0.03, outline=0.003, coll=coll)
        box(f"bootshaft{k}", (0.11, 0.12, 0.24), (w / 2 - 0.3, y + 0.08, 0.36), "#0B0B0C", bevel=0.03, outline=0.003, coll=coll)
    # counter with till, CRT, magazines, figurine; clerk behind
    kx, ky = 2.2, d / 2 - 1.3
    box("counter", (1.6, 0.6, 1.0), (kx, ky, 0.5), None, mat=toon("#2A2018", pattern="wood", scale=2.0, name="ut_counter"), bevel=0.01, outline=0.003, coll=coll)
    box("till", (0.3, 0.3, 0.16), (kx + 0.5, ky, 1.08), "#2A2A2C", bevel=0.02, outline=0.002, coll=coll)
    box("crt", (0.34, 0.32, 0.3), (kx - 0.4, ky + 0.05, 1.15), "#C9C4B6", bevel=0.03, outline=0.002, coll=coll)
    plane("crt_screen", 0.26, 0.2, (kx - 0.4, ky - 0.115, 1.17), (math.pi / 2, 0, 0), mat=toon("#6FA8C0", emission=2.0, name="ut_crt"), coll=coll)
    for k in range(6):
        box(f"mag{k}", (0.24, 0.32, 0.012), (kx + 0.05, ky - 0.05, 1.006 + k * 0.013), rnd.choice(["#E8E4DA", "#C9302A", "#141416", "#D9C9A8"]), bevel=0.002, outline=0, coll=coll, rot=(0, 0, rnd.uniform(-0.15, 0.15)))
    sphere("cat_fig", 0.06, (kx + 0.15, ky + 0.15, 1.06), (1, 1, 1.1), "#F2F0EA", outline=0.002, coll=coll)
    person(coll, "clerk", kx, ky + 0.6, yaw=180, seed=1990, top="#141416")
    # posters
    for k in range(3):
        img = _cl(f"uc-poster{k}")
        if img:
            P.image_panel(f"poster{k}", img, height=0.7, loc=(-0.4 + k * 0.75 if k < 2 else w / 2 - 0.02, d / 2 - 0.02 if k < 2 else -0.6, 2.55 if k < 2 else 1.6),
                          rot=(math.pi / 2, 0, 0) if k < 2 else (math.pi / 2, 0, math.pi / 2), emission=0.15, coll=coll)
    # tall mirror, plant, stool
    box("mirror", (0.04, 0.7, 1.8), (w / 2 - 0.05, -2.6, 1.0), None, mat=toon("#B8C6D0", metallic=1.0, rough=0.03, name="ut_mirror"), bevel=0, outline=0.003, coll=coll)
    box("mirror_frame", (0.05, 0.76, 1.86), (w / 2 - 0.03, -2.6, 1.0), "#141416", bevel=0, outline=0.002, coll=coll)
    cylinder("pot", 0.16, 0.32, (-w / 2 + 0.4, -1.6, 0.16), "#C9C4B6", outline=0.003, coll=coll)
    for k in range(9):
        lf = sphere(f"plant{k}", 0.12, (-w / 2 + 0.4 + 0.12 * math.cos(k), -1.6 + 0.12 * math.sin(k), 0.55 + k * 0.05), (0.4, 1.4, 0.1), "#3E6A2A", outline=0.002, coll=coll)
        lf.rotation_euler = (0.6, 0, k * 0.8)
    box("stool", (0.35, 0.35, 0.05), (0.6, -0.2, 0.5), "#6E5236", bevel=0.01, outline=0.002, coll=coll)
    cylinder("stool_leg", 0.03, 0.48, (0.6, -0.2, 0.24), "#3A3A3C", outline=0, coll=coll)
    # front window onto the night street (behind camera side is open; glow on the side wall)
    plane("window", 2.0, 1.8, (-w / 2 + 0.02, -2.6, 1.3), (math.pi / 2, 0, math.pi / 2), mat=toon("#1C2240", emission=1.0, name="ut_night"), coll=coll)
    for k, c in enumerate(("#FF4A7A", "#4AE0FF", "#FFC84A")):
        box(f"streetsign{k}", (0.01, 0.12, 0.6), (-w / 2 + 0.03, -3.2 + k * 0.5, 1.5 + (k % 2) * 0.2), None, mat=toon(c, emission=5.0, name=f"ut_sign{k}"), bevel=0, outline=0, coll=coll)
    # bare bulbs on cords + track spots
    for k in range(5):
        bx_, by_ = -1.6 + k * 0.8, -0.6 + (k % 2) * 1.2
        _seg(coll, f"cord{k}", (bx_, by_, h), (bx_, by_, h - 0.7), 0.004, toon("#0E0E10", name="ut_cord"))
        sphere(f"bulb{k}", 0.045, (bx_, by_, h - 0.75), (1, 1, 1.25), None, mat=toon("#FFD9A0", emission=8.0, name="ut_bulb"), outline=0, coll=coll)
        lt = bpy.data.lights.new(f"bulb{k}", "POINT"); lt.energy = 45; lt.color = (1.0, 0.82, 0.6); lt.shadow_soft_size = 0.04
        lo = bpy.data.objects.new(f"bulb{k}", lt); coll.objects.link(lo); lo.location = (bx_, by_, h - 0.82)
    for k in range(3):
        _spot(coll, f"railspot{k}", (-1.2 + k * 1.2, ry - 1.6, h - 0.1), (-1.2 + k * 1.2, ry, 1.2), energy=420, color=(1.0, 0.94, 0.86), size_deg=40, blend=0.5)
    box("rug", (2.0, 1.4, 0.01), (0.1, -0.5, 0.005), None, mat=toon("#3A2E28", pattern="knit", scale=2.0, name="ut_rug"), bevel=0, outline=0, coll=coll)
    lights(sky="#1A1C2A", ambient=0.3, sun_color="#FFE6C8", sun_energy=0.3, sun_angle=(60, 0, 30), fill=False)
    area_light("front_soft", (0.4, -3.6, 2.0), energy=480, size=3.5, color="#FFEEDD", rot=(math.radians(72), 0, 0))
    area_light("street_glow", (-w / 2 + 0.4, -2.6, 1.4), energy=160, size=2, color="#8E7AFF", rot=(0, math.radians(-90), 0))
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_top", (0.4, -2.2, 1.6), (0.0, -0.6, 0.45), energy=700, color=(1.0, 0.97, 0.92), size_deg=32, blend=0.35)
    return {
        "marks": {"center": (0, -0.6, 0), "rail": (-0.5, ry - 1.4, 0), "case": (cx + 0.3, cy - 0.85, 0), "counter": (kx + 0.3, ky - 0.9, 0),
                  "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.8, 0), "entrance": (-1.5, -3.4, 0)},
        "surfaces": {"case": (cx, cy, 1.15), "counter": (kx, ky, 1.0), "floor": (0.3, -0.5, 0)},
        "seats": {"stool": (0.6, -0.2, 0)}, "props": {},
        "camera": {"wide": (0.2, -4.2, 1.6), "target": (0, 1.4, 1.2)},
    }



# ---------------------------------------------------------------- Maison Margiela Future
import future_shoe as FS


def _fut_pair(coll, name, variant, loc, yaw=0.0, k=1.0):
    """A Future pair standing on a surface at loc, turned by yaw (degrees)."""
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    for o in FS.pair(name, variant, coll, k=k):
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(yaw))
    return root


def _last(coll, name, loc, yaw=0.0, wood="#B98E5E"):
    """A wooden shoe last (the foot form a shoe is built on), standing toe-forward."""
    wm = toon(wood, pattern="wood", scale=3.0, rough=0.55, name=f"mm_last_{wood}")
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    ps = [box(f"{name}_foot", (0.09, 0.24, 0.07), (0, 0, 0.035), None, mat=wm, bevel=0.03, outline=0.003, coll=coll),
          sphere(f"{name}_toe", 0.045, (0, -0.1, 0.03), (1, 1.2, 0.7), None, mat=wm, outline=0.003, coll=coll, cut_below=-0.3),
          cylinder(f"{name}_cone", 0.04, 0.09, (0, 0.06, 0.11), None, mat=wm, outline=0.003, coll=coll, r2=0.032),
          cylinder(f"{name}_pin", 0.008, 0.02, (0, 0.06, 0.165), "#8A8E92", outline=0, coll=coll)]
    for o in ps:
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(yaw))
    return root


def _lab_coat(coll, name, x, y, yaw, seed, seated=False, prop=None):
    """A studio worker in the house's white lab coat (blouse blanche) over dark trousers."""
    root = person(coll, name, x, y, yaw=yaw, seated=seated, seed=seed, top="#F2F1EC", prop=prop)
    hip = 0.47 if seated else 0.84
    coat = toon("#F2F1EC", pattern="canvas", rough=0.85, name="mm_labcoat")
    ps = [cone(f"{name}_coattail", 0.2, 0.5 if not seated else 0.25, (0, 0, hip - (0.35 if not seated else 0.05)), None, coll=coll, mat=coat),
          box(f"{name}_placket", (0.012, 0.01, 0.5), (0, -0.152, hip + 0.38), "#D9D7D0", bevel=0, outline=0, coll=coll)]
    for k in range(4):
        ps.append(sphere(f"{name}_btn{k}", 0.008, (0.018, -0.156, hip + 0.18 + k * 0.11), (1, 0.5, 1), "#E8E6E0", outline=0, coll=coll, segs=6))
    ps.append(box(f"{name}_pocket", (0.08, 0.008, 0.07), (-0.07, -0.152, hip + 0.48), "#E4E2DC", bevel=0.003, outline=0.001, coll=coll))
    for o in ps:
        o.parent = root
    return root


def _dust_sheet(coll, name, loc, size, yaw=0.0):
    """Furniture draped in white cotton dust sheets, the way the house dressed its rooms."""
    sh = toon("#EEECE6", pattern="canvas", rough=0.95, contrast=0.18, name="mm_dustsheet")
    w, d, h = size
    ps = [box(f"{name}_body", (w, d, h), (0, 0, h / 2), None, mat=sh, bevel=0.06, outline=0.003, coll=coll),
          box(f"{name}_back", (w, 0.18, h * 0.8), (0, d / 2 - 0.09, h + h * 0.35), None, mat=sh, bevel=0.07, outline=0.003, coll=coll),
          cone(f"{name}_skirt", max(w, d) * 0.62, h * 0.45, (0, 0, 0), None, coll=coll, mat=sh)]
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    for o in ps:
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(yaw))
    return root


def mm_atelier(coll, opts):
    """The house's white Paris atelier, set up as the shoe room where the Future is made: an old
    building with white-painted parquet, moulded wall panels, cornices and radiators all painted
    white, tall windows of daylight; a long workbench of wooden lasts with uppers being lasted, a
    half-made Future on its last, hammers, awls, glue pots, thread and the padded straps waiting to
    go on; a cutting table with a whole white hide and the paper pattern pieces of the shoe; a
    post-bed sewing machine with a lamp; racks of lasts; shelves of finished pairs and plain white
    boxes; a dress form and chairs under white dust sheets; staff in white lab coats.
    rack 'jeans_hero' adds a hard light low on the centre mark (for the shoes)."""
    rnd = random.Random(opts.get("seed", 2010))
    w, d, h = 7.0, 6.5, 3.6
    white = toon("#F1F0EB", pattern="plaster", rough=0.8, contrast=0.08, name="mm_wall")
    trim = toon("#F6F5F0", rough=0.5, name="mm_trim")
    plane("floor", w, d + 4, (0, -2, 0), mat=toon("#ECEAE3", pattern="planks", scale=1.6, rough=0.45, name="mm_parquet"), coll=coll)
    plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=white, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 4, h, (sx * w / 2, -2, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=white, coll=coll)
    plane("ceiling", w, d + 4, (0, -2, h), (math.pi, 0, 0), mat=toon("#F4F3EE", name="mm_ceiling"), coll=coll)
    # cornice, skirting and moulded panels on the back wall, all painted white
    box("cornice_b", (w, 0.12, 0.16), (0, d / 2 - 0.06, h - 0.08), None, mat=trim, bevel=0.02, outline=0.002, coll=coll)
    box("skirt_b", (w, 0.03, 0.16), (0, d / 2 - 0.015, 0.08), None, mat=trim, bevel=0.005, outline=0.002, coll=coll)
    for sx in (1, -1):
        box(f"cornice{sx}", (0.12, d + 4, 0.16), (sx * (w / 2 - 0.06), -2, h - 0.08), None, mat=trim, bevel=0.02, outline=0.002, coll=coll)
        box(f"skirt{sx}", (0.03, d + 4, 0.16), (sx * (w / 2 - 0.015), -2, 0.08), None, mat=trim, bevel=0.005, outline=0.002, coll=coll)
    for k in range(3):  # moulded panels above the bench
        px = -2.2 + k * 2.2
        for (dx, dz, sx_, sz_) in ((0, 0.55, 1.8, 0.025), (0, -0.55, 1.8, 0.025), (-0.9, 0, 0.025, 1.1), (0.9, 0, 0.025, 1.1)):
            box(f"mould{k}_{dx}_{dz}", (sx_, 0.02, sz_), (px + dx, d / 2 - 0.01, 2.45 + dz), None, mat=trim, bevel=0.006, outline=0.001, coll=coll)
    # tall windows on the left wall: daylight
    for k, wy in enumerate((-0.4, 1.8)):
        plane(f"window{k}", 1.3, 2.3, (-w / 2 + 0.01, wy, 1.75), (math.pi / 2, 0, math.pi / 2), mat=toon("#DCE6F0", emission=1.2, name="mm_daylight"), coll=coll)
        for dz in (-1.15, 1.15):
            box(f"wframe{k}{dz}", (0.08, 1.4, 0.07), (-w / 2 + 0.04, wy, 1.75 + dz), None, mat=trim, bevel=0.01, outline=0.002, coll=coll)
        for dy in (-0.65, 0, 0.65):
            box(f"wmull{k}{dy}", (0.06, 0.05, 2.3), (-w / 2 + 0.04, wy + dy, 1.75), None, mat=trim, bevel=0.005, outline=0.001, coll=coll)
        for dz in (-0.4, 0.35):
            box(f"wbar{k}{dz}", (0.05, 1.3, 0.035), (-w / 2 + 0.04, wy, 1.75 + dz), None, mat=trim, bevel=0.004, outline=0.001, coll=coll)
        box(f"radiator{k}", (0.12, 1.0, 0.55), (-w / 2 + 0.12, wy, 0.38), None, mat=trim, bevel=0.01, outline=0.002, coll=coll)
        for j in range(9):
            box(f"radfin{k}{j}", (0.14, 0.03, 0.5), (-w / 2 + 0.12, wy - 0.44 + j * 0.11, 0.38), None, mat=trim, bevel=0.008, outline=0.001, coll=coll)
    # long workbench along the back wall: lasts, uppers being lasted, tools
    by = d / 2 - 0.45
    bench = toon("#EDEBE4", pattern="wood", scale=2.0, rough=0.6, contrast=0.1, name="mm_bench")
    box("bench_top", (4.6, 0.75, 0.06), (0.2, by, 0.92), None, mat=bench, bevel=0.01, outline=0.003, coll=coll)
    for sx in (-2.0, 0.2, 2.4):
        box(f"bench_leg{sx}", (0.07, 0.6, 0.9), (sx, by, 0.45), None, mat=bench, bevel=0.008, outline=0.002, coll=coll)
    box("bench_shelf", (4.4, 0.6, 0.03), (0.2, by, 0.28), None, mat=bench, bevel=0.005, outline=0.002, coll=coll)
    for k in range(7):  # lasts in a row, some with uppers pulled over them
        lx = -1.9 + k * 0.42
        _last(coll, f"benchlast{k}", (lx, by + 0.12, 0.95), yaw=rnd.uniform(-12, 12))
        if k in (1, 3, 4):
            box(f"upper{k}", (0.1, 0.22, 0.09), (lx, by + 0.12, 1.0), "#F3F1EA", bevel=0.035, outline=0.003, coll=coll)
            cylinder(f"uppershaft{k}", 0.05, 0.12, (lx, by + 0.17, 1.09), "#F3F1EA", outline=0.003, coll=coll, r2=0.046)
            for j in range(4):  # lasting tacks round the edge
                sphere(f"tack{k}{j}", 0.005, (lx + (0.05 if j % 2 else -0.05), by + 0.04 + j * 0.05, 0.96), (1, 1, 1), "#4A4C50", outline=0, coll=coll, segs=6)
    # a finished-but-unsoled Future sitting at the front of the bench
    for o in FS.build("bench_future", 0.0, coll, k=1.0, variant="white", outer=1):
        o.location.x += -0.3
        o.location.y += by - 0.18
        o.location.z += 0.95
    for k in range(3):  # padded straps waiting to go on
        box(f"strap{k}", (0.16, 0.045, 0.02), (0.55 + k * 0.05, by - 0.2 + k * 0.03, 0.96 + k * 0.021), "#F3F1EA", bevel=0.009, outline=0.002, coll=coll)
        box(f"velcro{k}", (0.04, 0.04, 0.004), (0.62 + k * 0.05, by - 0.2 + k * 0.03, 0.972 + k * 0.021), "#D9D6CC", bevel=0.001, outline=0, coll=coll)
    tool = toon("#3A3C40", metallic=0.6, rough=0.4, name="mm_tool")
    handle = toon("#8A6A48", pattern="wood", rough=0.6, name="mm_handle")
    cylinder("hammer_h", 0.012, 0.28, (1.0, by - 0.15, 0.965), None, mat=handle, rot=(0, math.pi / 2, 0.3), outline=0.002, coll=coll)
    box("hammer_head", (0.04, 0.1, 0.035), (1.13, by - 0.11, 0.97), None, mat=tool, bevel=0.008, outline=0.002, coll=coll)
    for k in range(3):  # awls and a skiving knife
        cylinder(f"awl_h{k}", 0.014, 0.08, (1.35 + k * 0.08, by - 0.18, 0.965), None, mat=handle, rot=(math.pi / 2, 0, 0), outline=0.002, coll=coll)
        cylinder(f"awl_p{k}", 0.003, 0.07, (1.35 + k * 0.08, by - 0.255, 0.965), None, mat=tool, rot=(math.pi / 2, 0, 0), outline=0, coll=coll)
    for k in range(3):  # glue pots with brushes
        cylinder(f"gluepot{k}", 0.04, 0.08, (1.75 + k * 0.12, by + 0.15, 0.99), "#D8D5CC", outline=0.002, coll=coll)
        cylinder(f"glue_brush{k}", 0.005, 0.16, (1.75 + k * 0.12, by + 0.15, 1.08), None, mat=handle, rot=(0.25, 0, 0), outline=0, coll=coll)
    for k in range(6):  # thread cones, all white and off-white
        cylinder(f"thread{k}", 0.03, 0.1, (2.05 + (k % 3) * 0.08, by + 0.18 - (k // 3) * 0.1, 1.0), rnd.choice(["#F4F3EE", "#E8E4D8", "#DDD8CA"]), outline=0.002, coll=coll, r2=0.015)
    for k in range(5):  # soles stacked waiting
        box(f"solestack{k}", (0.11, 0.27, 0.028), (-2.15, by - 0.1, 0.965 + k * 0.03), "#ECEAE2", bevel=0.01, outline=0.002, coll=coll)
    # pegboard of tools and pinned paper patterns of the shoe
    box("pegboard", (2.2, 0.03, 1.0), (-1.1, d / 2 - 0.03, 1.75), None, mat=toon("#E6E3DA", name="mm_peg"), bevel=0, outline=0.002, coll=coll)
    for i in range(10):
        for j in range(5):
            cylinder(f"peg{i}{j}", 0.006, 0.01, (-2.1 + i * 0.22, d / 2 - 0.05, 1.33 + j * 0.2), "#B8B4AA", rot=(math.pi / 2, 0, 0), outline=0, coll=coll, verts=6)
    paper = toon("#E9DDC2", rough=0.9, name="mm_pattern_paper")
    for k, (px, pz, sx_, sz_, rr) in enumerate(((-1.85, 1.95, 0.34, 0.22, 0.1), (-1.4, 1.7, 0.26, 0.4, -0.05), (-0.95, 1.95, 0.38, 0.2, 0.0), (-0.5, 1.6, 0.22, 0.3, 0.12), (-0.35, 2.05, 0.2, 0.14, -0.1))):
        p = box(f"pattern{k}", (sx_, 0.004, sz_), (px, d / 2 - 0.052, pz), None, mat=paper, bevel=0.01, outline=0.001, coll=coll)
        p.rotation_euler = (0, rr, 0)
        sphere(f"pin{k}", 0.008, (px, d / 2 - 0.06, pz + sz_ / 2 - 0.02), (1, 1, 1), "#C9302A", outline=0, coll=coll, segs=6)
    for k in range(4):  # tools hanging: shears, rulers, a mallet
        box(f"hang_ruler{k}", (0.03, 0.005, 0.5 - k * 0.07), (-0.05 + k * 0.08, d / 2 - 0.055, 1.6), "#C9C4B6", bevel=0.002, outline=0.001, coll=coll)
    torus("shears_l", 0.035, 0.008, (0.35, d / 2 - 0.06, 1.95), None, mat=tool, rot=(math.pi / 2, 0, 0), outline=0, coll=coll, major_seg=12, minor_seg=5)
    torus("shears_r", 0.035, 0.008, (0.42, d / 2 - 0.06, 1.95), None, mat=tool, rot=(math.pi / 2, 0, 0), outline=0, coll=coll, major_seg=12, minor_seg=5)
    box("shears_blade", (0.02, 0.006, 0.2), (0.385, d / 2 - 0.06, 1.8), None, mat=tool, bevel=0.002, outline=0, coll=coll)
    # shelves of finished pairs and plain white boxes (right of the pegboard)
    for z in (1.4, 1.85, 2.3):
        box(f"shelf{z}", (2.0, 0.32, 0.03), (1.35, d / 2 - 0.17, z), None, mat=trim, bevel=0.005, outline=0.002, coll=coll)
    for k, v in enumerate(("white", "black", "white", "grey")):
        _fut_pair(coll, f"shelfpair{k}", v, (0.6 + k * 0.5, d / 2 - 0.2, 1.415), yaw=rnd.uniform(-20, 20), k=0.8)
    for k in range(4):
        for j in range(2):
            box(f"wbox{k}{j}", (0.36, 0.24, 0.13), (0.6 + k * 0.48, d / 2 - 0.18, 1.93 + j * 0.135), "#F7F6F2", bevel=0.006, outline=0.002, coll=coll)
            box(f"wboxlbl{k}{j}", (0.08, 0.004, 0.04), (0.6 + k * 0.48, d / 2 - 0.302, 1.93 + j * 0.135), "#E2DFD6", bevel=0, outline=0, coll=coll)
    for k in range(4):
        _last(coll, f"shelflast{k}", (0.5 + k * 0.5, d / 2 - 0.2, 2.315), yaw=90)
    # cutting table on the left: a whole white hide, paper patterns, knife and ruler
    tx, ty = -2.1, 0.6
    box("ctable", (1.3, 2.0, 0.05), (tx, ty, 0.9), None, mat=bench, bevel=0.01, outline=0.003, coll=coll)
    for sx in (-0.58, 0.58):
        for sy in (-0.92, 0.92):
            box(f"ctleg{sx}{sy}", (0.06, 0.06, 0.88), (tx + sx, ty + sy, 0.44), None, mat=bench, bevel=0.005, outline=0.002, coll=coll)
    box("cmat", (1.1, 1.6, 0.01), (tx, ty, 0.93), "#5E6E66", bevel=0.002, outline=0, coll=coll)
    hide = toon("#F4F2EC", pattern="leather", rough=0.4, contrast=0.08, name="mm_hide")
    hd = sphere("hide", 0.6, (tx + 0.05, ty + 0.15, 0.94), (0.85, 1.15, 0.006), None, mat=hide, outline=0.002, coll=coll)
    hd.rotation_euler = (0, 0, 0.2)
    for k, (dx, dy, rr) in enumerate(((-0.25, -0.5, 0.3), (0.2, -0.6, -0.2), (0.3, 0.55, 0.5))):  # pieces already clicked out
        box(f"cutpiece{k}", (0.22, 0.12, 0.005), (tx + dx, ty + dy, 0.95), "#F4F2EC", bevel=0.03, outline=0.002, coll=coll, rot=(0, 0, rr))
        box(f"cardpattern{k}", (0.2, 0.11, 0.004), (tx + dx + 0.05, ty + dy + 0.12, 0.953), None, mat=paper, bevel=0.03, outline=0.001, coll=coll, rot=(0, 0, rr + 0.2))
    box("steel_rule", (0.03, 1.0, 0.004), (tx + 0.45, ty, 0.95), None, mat=toon("#B8BCC2", metallic=0.9, rough=0.3, name="mm_rule"), bevel=0, outline=0, coll=coll)
    box("knife", (0.015, 0.16, 0.012), (tx + 0.35, ty - 0.3, 0.955), None, mat=tool, bevel=0.003, outline=0, coll=coll, rot=(0, 0, 0.4))
    _lab_coat(coll, "cutter", tx + 0.95, ty + 0.2, yaw=-95, seed=11)
    # post-bed sewing machine on the right with a lamp; the second worker at it
    mx, my = 2.45, 0.7
    box("mtable", (1.1, 0.6, 0.05), (mx, my, 0.82), None, mat=bench, bevel=0.008, outline=0.002, coll=coll)
    for sx in (-0.5, 0.5):
        box(f"mtleg{sx}", (0.05, 0.55, 0.8), (mx + sx, my, 0.4), None, mat=bench, bevel=0.005, outline=0.002, coll=coll)
    mach = toon("#DCD9D0", metallic=0.2, rough=0.4, name="mm_machine")
    box("m_base", (0.5, 0.2, 0.08), (mx, my, 0.89), None, mat=mach, bevel=0.02, outline=0.003, coll=coll)
    cylinder("m_post", 0.035, 0.22, (mx - 0.16, my, 1.04), None, mat=mach, outline=0.003, coll=coll)
    box("m_arm", (0.5, 0.11, 0.1), (mx + 0.02, my, 1.2), None, mat=mach, bevel=0.03, outline=0.003, coll=coll)
    box("m_head", (0.1, 0.1, 0.18), (mx - 0.17, my, 1.17), None, mat=mach, bevel=0.02, outline=0.003, coll=coll)
    cylinder("m_needle", 0.003, 0.06, (mx - 0.17, my - 0.02, 1.06), "#9A9EA4", outline=0, coll=coll)
    cylinder("m_wheel", 0.07, 0.03, (mx + 0.29, my, 1.2), None, mat=tool, rot=(0, math.pi / 2, 0), outline=0.002, coll=coll)
    cylinder("m_spool", 0.02, 0.06, (mx + 0.05, my, 1.29), "#F4F3EE", outline=0.001, coll=coll)
    _seg(coll, "m_lamparm", (mx + 0.25, my + 0.1, 0.85), (mx - 0.05, my - 0.05, 1.45), 0.008, tool)
    cone("m_lampshade", 0.07, 0.1, (mx - 0.1, my - 0.05, 1.4), "#EDEBE4", coll=coll)
    for o in FS.build("mach_future", 0.0, coll, k=0.9, variant="white", outer=-1):  # an upper under the needle
        o.location.x += mx - 0.3
        o.location.y += my - 0.05
        o.location.z += 0.93
    _lab_coat(coll, "stitcher", mx, my + 0.55, yaw=180, seed=12, seated=True)
    box("mstool", (0.35, 0.35, 0.04), (mx, my + 0.55, 0.45), "#ECEAE3", bevel=0.01, outline=0.002, coll=coll)
    # rack of lasts on dowels (right wall)
    for z in (0.5, 0.85, 1.2, 1.55):
        cylinder(f"lastrail{z}", 0.012, 2.0, (w / 2 - 0.25, -1.1, z), None, mat=trim, rot=(math.pi / 2, 0, 0), outline=0.001, coll=coll)
        for k in range(7):
            _last(coll, f"racklast{z}{k}", (w / 2 - 0.25, -1.95 + k * 0.28, z + 0.01), yaw=90, wood=rnd.choice(["#B98E5E", "#A67C50", "#C49A6C"]))
    box("lastrack_frame", (0.06, 2.1, 1.6), (w / 2 - 0.08, -1.1, 1.0), None, mat=trim, bevel=0.005, outline=0.002, coll=coll)
    # dress form and armchair under white dust sheets; rail of lab coats; stack of white boxes
    cylinder("form_stand", 0.015, 0.8, (-2.6, -1.9, 0.4), "#C9C4B6", outline=0, coll=coll)
    sphere("form_body", 0.2, (-2.6, -1.9, 1.15), (1, 0.75, 1.6), None, mat=toon("#EEECE6", pattern="canvas", rough=0.95, name="mm_dustsheet"), outline=0.003, coll=coll)
    cone("form_sheet", 0.3, 0.55, (-2.6, -1.9, 0.65), None, coll=coll, mat=toon("#EEECE6", pattern="canvas", rough=0.95, name="mm_dustsheet"))
    _dust_sheet(coll, "sheet_chair", (2.5, -1.9, 0), (0.75, 0.7, 0.45), yaw=-30)
    cylinder("coatrail", 0.012, 1.2, (-1.2, -2.6, 1.7), None, mat=tool, rot=(0, math.pi / 2, 0), outline=0, coll=coll)
    for sx in (-0.6, 0.6):
        cylinder(f"coatrail_leg{sx}", 0.012, 1.7, (-1.2 + sx, -2.6, 0.85), None, mat=tool, outline=0, coll=coll)
    for k in range(4):
        box(f"hangcoat{k}", (0.4, 0.1, 0.95), (-1.6 + k * 0.27, -2.6, 1.2), None, mat=toon("#F2F1EC", pattern="canvas", rough=0.85, name="mm_labcoat"), bevel=0.04, outline=0.002, coll=coll, rot=(0, 0, 0.15 * (k % 2)))
    for k in range(6):
        box(f"boxstack{k}", (0.36, 0.24, 0.13), (1.6 + (k % 2) * 0.05, -2.3, 0.065 + k * 0.132), "#F7F6F2", bevel=0.006, outline=0.002, coll=coll, rot=(0, 0, rnd.uniform(-0.08, 0.08)))
    # pendant lamps
    for k, lx in enumerate((-1.6, 0.4, 2.2)):
        _seg(coll, f"pcord{k}", (lx, 0.8, h), (lx, 0.8, h - 0.9), 0.004, toon("#E8E6E0", name="mm_cord"))
        cone(f"pshade{k}", 0.2, 0.18, (lx, 0.8, h - 1.05), "#F4F3EE", coll=coll)
        lt = bpy.data.lights.new(f"pend{k}", "POINT"); lt.energy = 25; lt.color = (1.0, 0.95, 0.88); lt.shadow_soft_size = 0.2
        lo = bpy.data.objects.new(f"pend{k}", lt); coll.objects.link(lo); lo.location = (lx, 0.8, h - 1.12)
    lights(sky="#C8CCD2", ambient=0.22, sun_color="#FFF6EA", sun_energy=0.5, sun_angle=(50, 0, -70), fill=False)
    area_light("window_light", (-w / 2 + 0.3, 0.7, 1.8), energy=160, size=3.0, color="#EEF4FF", rot=(0, math.radians(-90), 0))
    area_light("front_soft", (0.3, -3.8, 2.2), energy=170, size=3.5, color="#FFF8F0", rot=(math.radians(70), 0, 0))
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_low", (0.5, -2.0, 1.0), (0.0, -0.55, 0.1), energy=140, color=(1.0, 0.98, 0.94), size_deg=30, blend=0.4)
        _spot(coll, "hero_back", (-0.4, 1.0, 1.0), (0.0, -0.6, 0.1), energy=110, color=(1.0, 0.98, 0.94), size_deg=30, blend=0.4)
    return {
        "marks": {"center": (0, -0.6, 0), "bench": (0.1, by - 1.25, 0), "table": (tx + 1.05, ty - 1.0, 25), "machine": (mx - 0.9, my - 1.0, -20),
                  "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.8, 0), "entrance": (0, -3.4, 0)},
        "surfaces": {"bench": (0.2, by, 0.95), "table": (tx, ty, 0.93), "floor": (0.3, -0.5, 0)},
        "seats": {}, "props": {},
        "camera": {"wide": (0.2, -4.4, 1.7), "target": (0, 1.4, 1.1)},
    }


MM_ARCHIVE = [("white", "2010"), ("black", "2010"), ("grey", "2010"), ("red", "colour"), ("blue", "colour"), ("yellow_sole", "early"), ("metallic", "early"),
              ("pony", "2014"), ("cutout", "2017"), ("pvc", "2019")]


def mm_archive(coll, opts):
    """A white archive room where every version of the Future stands on its own white plinth in year
    order along the back wall, each under its own spot with a blank card: the original white, black
    and grey, the yellow sole, metallic silver, pony hair (2014), the cut-out pair (2017) and the
    see-through PVC pair (2019); the 2025 reissue in white and black on a wide low plinth on the left;
    a long white table with an open box, tissue paper, a loupe and a magnifier lamp for checking a
    pair; a wall of plain white boxes; a white lab coat on a hook; a bench and an armchair under white
    dust sheets; a tall mirror; gallery track lights. rack 'jeans_hero' adds a low hard light on centre."""
    rnd = random.Random(opts.get("seed", 2025))
    w, d, h = 8.0, 7.0, 3.4
    white = toon("#F3F2EE", pattern="plaster", rough=0.8, contrast=0.06, name="ma_wall")
    plane("floor", w, d + 4, (0, -2, 0), mat=toon("#C9C6BE", pattern="concrete", scale=0.5, rough=0.3, contrast=0.1, name="ma_floor"), coll=coll)
    plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=white, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 4, h, (sx * w / 2, -2, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=white, coll=coll)
    plane("ceiling", w, d + 4, (0, -2, h), (math.pi, 0, 0), mat=toon("#ECEBE6", name="ma_ceiling"), coll=coll)
    box("skirt_b", (w, 0.02, 0.1), (0, d / 2 - 0.01, 0.05), "#E6E4DE", bevel=0, outline=0.001, coll=coll)
    plinth = toon("#F7F6F2", rough=0.7, name="ma_plinth")
    card = toon("#E4E1D8", rough=0.8, name="ma_card")
    py = d / 2 - 0.7
    track = toon("#1C1C1E", metallic=0.5, rough=0.4, name="ma_track")
    box("track_back", (w - 0.6, 0.04, 0.04), (0, py - 0.9, h - 0.05), None, mat=track, bevel=0, outline=0, coll=coll)
    for k, (v, era) in enumerate(MM_ARCHIVE):
        x = -3.15 + k * 0.7
        ph = 0.82 + 0.08 * (k % 2)
        box(f"plinth{k}", (0.5, 0.5, ph), (x, py, ph / 2), None, mat=plinth, bevel=0.004, outline=0.002, coll=coll)
        _fut_pair(coll, f"arch{k}", v, (x, py - 0.02, ph), yaw=-18 + (k % 3) * 6)
        box(f"card{k}", (0.12, 0.004, 0.07), (x + 0.12, py - 0.253, ph - 0.12), None, mat=card, bevel=0, outline=0.001, coll=coll)
        for j in range(3):  # blank lines on the card, no readable text
            box(f"cardline{k}{j}", (0.08 - j * 0.02, 0.002, 0.005), (x + 0.11, py - 0.256, ph - 0.1 - j * 0.015), "#B8B4AA", bevel=0, outline=0, coll=coll)
        cylinder(f"spotcan{k}", 0.035, 0.1, (x, py - 0.9, h - 0.12), None, mat=track, rot=(0.6, 0, 0), outline=0, coll=coll)
        _spot(coll, f"plinthspot{k}", (x, py - 0.9, h - 0.15), (x, py, ph + 0.1), energy=160, color=(1.0, 0.97, 0.92), size_deg=22, blend=0.35)
    # vitrine hood over the PVC pair
    box("vitrine", (0.48, 0.48, 0.42), (3.15, py, 0.9 + 0.21), None, mat=_glass_mat(), bevel=0, outline=0.002, coll=coll)
    # the 2025 reissue: white and black side by side on a wide low plinth (left)
    rx, ry = -2.9, 0.4
    box("reissue_plinth", (1.2, 0.7, 0.45), (rx, ry, 0.225), None, mat=plinth, bevel=0.004, outline=0.002, coll=coll)
    _fut_pair(coll, "reissue_w", "white", (rx - 0.28, ry, 0.45), yaw=25)
    _fut_pair(coll, "reissue_b", "black", (rx + 0.3, ry, 0.45), yaw=25)
    for k, v in enumerate(("white", "black")):  # their boxes, lids off
        bxx = rx - 0.35 + k * 0.7
        box(f"reissue_box{k}", (0.34, 0.22, 0.12), (bxx, ry + 0.55, 0.06), "#F7F6F2", bevel=0.005, outline=0.002, coll=coll)
        box(f"reissue_lid{k}", (0.35, 0.23, 0.03), (bxx + 0.05, ry + 0.85, 0.015), "#F7F6F2", bevel=0.004, outline=0.002, coll=coll, rot=(0, 0, 0.3))
        box(f"tissue{k}", (0.32, 0.2, 0.01), (bxx, ry + 0.55, 0.125), "#FBFAF7", bevel=0.01, outline=0, coll=coll)
    _spot(coll, "reissue_spot", (rx + 0.8, ry - 1.0, h - 0.2), (rx, ry, 0.5), energy=260, color=(1.0, 0.97, 0.92), size_deg=30, blend=0.4)
    # long white table: an open box, tissue, loupe and magnifier lamp for checking a pair
    tx, ty = -1.2, 0.9
    box("table_top", (1.6, 0.7, 0.04), (tx, ty, 0.9), None, mat=plinth, bevel=0.004, outline=0.002, coll=coll)
    for sx in (-0.75, 0.75):
        box(f"table_leg{sx}", (0.04, 0.66, 0.88), (tx + sx, ty, 0.44), None, mat=plinth, bevel=0.003, outline=0.002, coll=coll)
    box("tbox", (0.36, 0.24, 0.13), (tx - 0.45, ty + 0.1, 0.985), "#F7F6F2", bevel=0.006, outline=0.002, coll=coll)
    box("ttissue", (0.4, 0.3, 0.01), (tx - 0.45, ty + 0.1, 1.055), "#FBFAF7", bevel=0.02, outline=0, coll=coll, rot=(0.1, 0.05, 0.2))
    _fut_pair(coll, "table_pair", "white", (tx + 0.1, ty - 0.05, 0.92), yaw=-35, k=0.95)
    cylinder("loupe", 0.022, 0.03, (tx + 0.55, ty - 0.15, 0.935), "#1C1C1E", outline=0.001, coll=coll)
    _seg(coll, "maglamp_arm", (tx + 0.7, ty + 0.25, 0.92), (tx + 0.35, ty - 0.05, 1.35), 0.01, track)
    cylinder("maglamp_ring", 0.1, 0.04, (tx + 0.3, ty - 0.08, 1.33), "#E6E4DE", rot=(0.4, 0, 0), outline=0.002, coll=coll)
    cylinder("maglamp_lens", 0.085, 0.01, (tx + 0.3, ty - 0.08, 1.33), None, mat=_glass_mat(), rot=(0.4, 0, 0), outline=0, coll=coll)
    # wall of plain white boxes (right wall)
    for i in range(5):
        for j in range(8):
            box(f"wallbox{i}{j}", (0.24, 0.36, 0.13), (w / 2 - 0.14, -1.9 + i * 0.38, 0.07 + j * 0.135), "#F7F6F2", bevel=0.005, outline=0.0015, coll=coll)
            box(f"wallboxlbl{i}{j}", (0.004, 0.08, 0.04), (w / 2 - 0.262, -1.9 + i * 0.38, 0.07 + j * 0.135), "#E2DFD6", bevel=0, outline=0, coll=coll)
    # a white lab coat on a hook, the bench and armchair under dust sheets, a tall mirror
    cylinder("hook", 0.012, 0.06, (-w / 2 + 0.03, 2.4, 1.85), "#B8BCC2", rot=(0, math.pi / 2, 0), outline=0, coll=coll)
    box("hook_coat", (0.1, 0.42, 1.0), (-w / 2 + 0.08, 2.4, 1.3), None, mat=toon("#F2F1EC", pattern="canvas", rough=0.85, name="mm_labcoat"), bevel=0.04, outline=0.002, coll=coll)
    _dust_sheet(coll, "ma_chair", (-3.0, -1.7, 0), (0.75, 0.7, 0.45), yaw=35)
    box("ma_bench", (1.4, 0.4, 0.42), (0.2, -2.6, 0.21), None, mat=toon("#EEECE6", pattern="canvas", rough=0.95, name="mm_dustsheet"), bevel=0.05, outline=0.002, coll=coll)
    box("ma_mirror", (0.04, 0.7, 1.8), (-w / 2 + 0.03, -1.0, 1.0), None, mat=toon("#B8C6D0", metallic=1.0, rough=0.03, name="ma_mirror"), bevel=0, outline=0.003, coll=coll)
    box("ma_mirror_frame", (0.03, 0.76, 1.86), (-w / 2 + 0.015, -1.0, 1.0), "#F6F5F0", bevel=0, outline=0.002, coll=coll)
    # framed photographs of the pairs above the plinths (black, white, red, blue)
    for k in range(4):
        fx = -2.4 + k * 1.6
        img = _cl(f"mm-photo{k}")
        fh = 0.62 if k < 2 else 0.4
        fw = fh * (0.666 if k < 2 else 1.5)
        box(f"frame{k}", (fw + 0.16, 0.03, fh + 0.16), (fx, d / 2 - 0.02, 2.35), "#1A1A1C", bevel=0.004, outline=0.001, coll=coll)
        box(f"mount{k}", (fw + 0.1, 0.01, fh + 0.1), (fx, d / 2 - 0.04, 2.35), "#F6F5F0", bevel=0, outline=0, coll=coll)
        if img:
            P.image_panel(f"photo{k}", img, height=fh, loc=(fx, d / 2 - 0.047, 2.35), rot=(math.pi / 2, 0, 0), emission=0.25, coll=coll)
    # flat-file archive cabinet with shallow drawers, a stack of binders and a loupe on top (right, front)
    fx_, fy_ = 3.3, -2.6
    box("flatfile", (1.1, 0.8, 0.9), (fx_, fy_, 0.45), "#E9E8E3", bevel=0.006, outline=0.002, coll=coll)
    for k in range(6):
        box(f"drawer{k}", (1.02, 0.01, 0.12), (fx_, fy_ - 0.405, 0.1 + k * 0.14), "#F4F3EF", bevel=0.003, outline=0.001, coll=coll)
        box(f"dhandle{k}", (0.16, 0.02, 0.015), (fx_, fy_ - 0.42, 0.13 + k * 0.14), "#9A9EA4", bevel=0.003, outline=0, coll=coll)
    for k in range(5):
        box(f"binder{k}", (0.3, 0.06, 0.32), (fx_ - 0.35 + k * 0.065, fy_ + 0.2, 1.06), ["#F2F1EC", "#E6E4DE", "#F7F6F2"][k % 3], bevel=0.004, outline=0.001, coll=coll)
    box("lookbook", (0.3, 0.22, 0.03), (fx_ + 0.2, fy_ - 0.1, 0.915), "#F6F5F0", bevel=0.003, outline=0.001, coll=coll, rot=(0, 0, 0.3))
    # a rail of white garment bags along the left wall (back)
    gx = -w / 2 + 0.45
    cylinder("bagrail", 0.015, 1.8, (gx, 2.1, 1.85), None, mat=track, rot=(math.pi / 2, 0, 0), outline=0, coll=coll)
    for sy in (-0.9, 0.9):
        cylinder(f"bagrail_leg{sy}", 0.015, 1.85, (gx, 2.1 + sy, 0.925), None, mat=track, outline=0, coll=coll)
    for k in range(6):
        box(f"gbag{k}", (0.14, 0.5, 1.15), (gx, 1.4 + k * 0.27, 1.22), None, mat=toon("#F4F3EF", pattern="canvas", rough=0.9, contrast=0.12, name="ma_garmentbag"), bevel=0.05, outline=0.002, coll=coll)
        box(f"gbagtag{k}", (0.005, 0.05, 0.07), (gx - 0.075, 1.4 + k * 0.27, 1.55), "#E0DDD4", bevel=0, outline=0, coll=coll)
    # stepladder against the box wall
    lm = toon("#E2E0DA", rough=0.5, name="ma_ladder")
    for sy in (-0.18, 0.18):
        lg = box(f"ladder_rail{sy}", (0.03, 0.03, 1.6), (w / 2 - 0.55, -0.3 + sy, 0.8), None, mat=lm, bevel=0.005, outline=0.001, coll=coll)
        lg.rotation_euler = (0, 0.2, 0)
    for k in range(4):
        box(f"ladder_step{k}", (0.1, 0.36, 0.025), (w / 2 - 0.55 - 0.16 + k * 0.08, -0.3, 0.3 + k * 0.36), None, mat=lm, bevel=0.004, outline=0.001, coll=coll)
    lights(sky="#C8CCD2", ambient=0.2, sun_color="#FFF6EA", sun_energy=0.15, sun_angle=(60, 0, 30), fill=False)
    area_light("ceiling_soft", (0, 0.5, h - 0.1), energy=140, size=5.0, color="#FFFAF4", rot=(0, 0, 0))
    area_light("front_soft", (0.3, -4.0, 2.2), energy=170, size=3.5, color="#FFF8F0", rot=(math.radians(70), 0, 0))
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_low", (0.5, -2.0, 1.0), (0.0, -0.45, 0.1), energy=140, color=(1.0, 0.98, 0.94), size_deg=30, blend=0.4)
    return {
        "marks": {"center": (0, -0.4, 0), "early": (0.7, py - 1.25, 0), "later": (2.5, py - 1.25, -12), "colours": (-1.3, py - 1.25, 0), "reissue": (rx + 1.05, ry - 0.7, 22),
                  "table": (tx - 0.2, ty - 0.85, -10), "left": (-0.9, -0.6, 10), "right": (0.9, -0.6, -10), "front": (0, -1.6, 0), "entrance": (0, -3.4, 0)},
        "surfaces": {"table": (tx, ty, 0.92), "floor": (0.3, -0.5, 0)},
        "seats": {}, "props": {},
        "camera": {"wide": (0.2, -4.4, 1.7), "target": (0, 1.4, 1.1)},
    }


def _ss26_model(coll, name, x, y, yaw, seed, look):
    """A look from the SS26 show photos, with the show's metal mouthpiece holding the lips open."""
    tops = {"leather": "#141414", "shirt": "#F4F3EF", "cream": "#E9E3D4", "trench": "#B9A684", "red": "#A8121A", "grey": "#9A9A98"}
    root = person(coll, name, x, y, yaw=yaw, seed=seed, top=tops[look])
    hip = 0.84
    steel = toon("#C9CCD2", metallic=0.95, rough=0.2, name="ss_steel")
    ps = [sphere(f"{name}_mouth", 0.03, (0, -0.118, hip + 0.68), (1.1, 0.4, 0.75), "#3A0E12", outline=0, coll=coll, segs=12)]
    ps.append(torus(f"{name}_guard", 0.032, 0.004, (0, -0.124, hip + 0.68), None, mat=steel, rot=(math.pi / 2, 0, 0), outline=0, coll=coll, major_seg=16, minor_seg=4))
    for sx in (1, -1):
        ps.append(box(f"{name}_guardbar{sx}", (0.045, 0.004, 0.004), (sx * 0.05, -0.11, hip + 0.68), None, mat=steel, bevel=0, outline=0, coll=coll, rot=(0, 0, sx * 0.5)))
    if look == "leather":  # long gothic black leather coat, open to the waist
        ps.append(cone(f"{name}_coat", 0.22, 0.85, (0, 0, 0.12), None, coll=coll, mat=toon("#141414", pattern="leather", rough=0.3, name="ss_leather")))
        ps.append(box(f"{name}_opening", (0.06, 0.01, 0.3), (0, -0.152, hip + 0.42), None, mat=toon(SKIN[1], name="ss_skin"), bevel=0.01, outline=0, coll=coll))
    if look == "shirt":  # white shirt with a bib front, baggy black trousers over silver high-tops
        ps.append(box(f"{name}_bib", (0.16, 0.01, 0.26), (0, -0.152, hip + 0.42), "#FAFAF8", bevel=0.02, outline=0.001, coll=coll))
        tm = toon("#111113", pattern="canvas", rough=0.85, name="ss_trouser")
        for sx in (1, -1):
            ps.append(cone(f"{name}_baggy{sx}", 0.1, 0.75, (sx * 0.09, 0, 0.17), None, coll=coll, mat=tm))
    if look == "trench":
        ps.append(cone(f"{name}_coat", 0.22, 0.7, (0, 0, 0.25), None, coll=coll, mat=toon("#B9A684", pattern="canvas", rough=0.8, name="ss_trench")))
        ps.append(torus(f"{name}_belt", 0.17, 0.015, (0, 0, hip + 0.18), "#9C8A68", coll=coll, outline=0))
    if look in ("cream", "grey"):  # loose tailoring
        tm = toon(tops[look], pattern="canvas", rough=0.8, name=f"ss_suit_{look}")
        for sx in (1, -1):
            ps.append(cone(f"{name}_trouser{sx}", 0.09, 0.8, (sx * 0.09, 0, 0.06), None, coll=coll, mat=tm))
    if look == "red":  # red plastic-coated jacket over a floral skirt
        ps.append(cone(f"{name}_skirt", 0.2, 0.6, (0, 0, 0.2), None, coll=coll, mat=toon("#C8D8E8", pattern="knit", rough=0.7, name="ss_floral")))
        ps.append(capsule(f"{name}_jacket", 0.17, 0.3, (0, 0, hip + 0.32), None, mat=toon("#A8121A", rough=0.12, name="ss_redpvc"), outline=0.004, coll=coll))
    for o in ps:
        o.parent = root
    for o in root.children:
        if o.name.endswith("_shoe-1") or o.name.endswith("_shoe1"):
            if look == "shirt":
                o.hide_render = True
                o.hide_viewport = True
    if look == "shirt":  # the silver Futures
        for sx in (1, -1):
            for o in FS.build(f"{name}_fut{sx}", sx * 0.085, coll, k=0.82, variant="silver", outer=sx):
                o.location.y += -0.01
                o.parent = root
    return root


def mm_ss26(coll, opts):
    """Maison Margiela SS26, Glenn Martens' first ready-to-wear show (Le Centquatre, Paris, 4 Oct 2025),
    as the runway photos show it: a big hall with polished grey concrete floor and tall grey steel
    columns, every wall hung floor to ceiling with gathered white cloth; a curved, tiered white stage
    where a children's orchestra in oversize black tuxedos, white shirts and bow ties plays from white
    chairs behind white music stands (violins, cellos, flutes, a white grand piano, mic stands on
    booms); the models walk on the concrete round the front of the stage, mouths held open by metal
    mouthpieces; guests on white benches across the walk. rack 'lights_down' dims the hall to the stage."""
    rnd = random.Random(opts.get("seed", 2025))
    dark = opts.get("rack") == "lights_down"
    W, D, H = 30.0, 30.0, 11.0
    cx, cy = 0.0, 4.2  # stage centre
    plane("floor", W, D, (0, 0, 0), mat=toon("#8C8880", pattern="concrete", scale=0.35, rough=0.15, contrast=0.22, name="ss_floor"), coll=coll)
    plane("ceiling", W, D, (0, 0, H), (math.pi, 0, 0), mat=toon("#2A2A2C", name="ss_ceiling"), coll=coll)
    steel = toon("#5E6064", metallic=0.4, rough=0.5, name="ss_column")
    for k in range(9):  # roof trusses
        box(f"truss{k}", (W, 0.25, 0.5), (0, -12 + k * 3.2, H - 0.4), None, mat=steel, bevel=0, outline=0.002, coll=coll)
    cloth = [toon(c, pattern="canvas", rough=0.95, contrast=0.12, name=f"ss_cloth{i}") for i, c in enumerate(("#E4E3DE", "#D8D7D2", "#ECEBE6"))]

    def drape_run(pre, p0, p1, z0=0.0, height=H - 1.0):
        """A wall of gathered white cloth: one continuous sheet rippling in deep soft folds, gathered
        tighter at the top and pooling a little on the floor."""
        p0, p1 = Vector((p0[0], p0[1], 0.0)), Vector((p1[0], p1[1], 0.0))
        L = (p1 - p0).length
        tng = (p1 - p0).normalized()
        nrm = tng.cross(Vector((0, 0, 1)))
        nx, nz = max(8, int(L / 0.05)), 14
        ph1, ph2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
        verts, faces = [], []
        for j in range(nz + 1):
            v = j / nz
            z = z0 + height * v
            amp = 0.1 + 0.08 * v  # deeper folds up where it is gathered
            for i in range(nx + 1):
                u = i / nx
                sd = u * L
                off = amp * math.sin(sd * 2 * math.pi / 0.55 + ph1 + 0.6 * v) + 0.035 * math.sin(sd * 2 * math.pi / 0.21 + ph2)
                if v < 0.04:
                    off += 0.12 * (0.04 - v) / 0.04  # pooling on the floor
                q = p0 + tng * sd + nrm * off
                verts.append((q.x, q.y, z))
        for j in range(nz):
            for i in range(nx):
                a = j * (nx + 1) + i
                faces.append((a, a + 1, a + nx + 2, a + nx + 1))
        me = bpy.data.meshes.new(f"{pre}_cloth")
        me.from_pydata(verts, [], faces)
        for f in me.polygons:
            f.use_smooth = True
        me.materials.append(cloth[0])
        ob = bpy.data.objects.new(f"{pre}_cloth", me)
        coll.objects.link(ob)
        return ob

    # cloth hung on every wall of the hall, and a curved cloth backdrop right behind the stage
    drape_run("dr_back", (-W / 2 + 0.5, D / 2 - 0.4), (W / 2 - 0.5, D / 2 - 0.4))
    for sx in (1, -1):
        drape_run(f"dr_side{sx}", (sx * (W / 2 - 0.4), D / 2 - 0.5), (sx * (W / 2 - 0.4), -D / 2 + 0.5))
    for i in range(14):
        a0, a1 = math.radians(-105 + i * 15), math.radians(-105 + (i + 1) * 15)
        R = 6.4
        drape_run(f"dr_stage{i}", (cx + R * math.sin(a0), cy + R * math.cos(a0)), (cx + R * math.sin(a1), cy + R * math.cos(a1)), height=8.0)
    for k, (px, py_) in enumerate(((-6.8, 6.0), (6.8, 6.0), (-4.2, 9.8), (4.2, 9.8), (-9.5, -1.0), (9.5, -1.0))):
        box(f"column{k}", (0.4, 0.4, H), (px, py_, H / 2), None, mat=steel, bevel=0.01, outline=0.002, coll=coll)
    # the tiered white stage, front edge curving toward the walk
    stage = toon("#F4F3EF", rough=0.6, name="ss_stage")
    tiers = [(5.0, 0.28), (4.2, 0.56), (3.4, 0.84), (2.6, 1.12)]
    for i, (r, top) in enumerate(tiers):
        o = cylinder(f"tier{i}", r, top, (cx, cy, top / 2), None, mat=stage, outline=0.003, coll=coll, verts=72)
    chair = toon("#F7F6F2", rough=0.55, name="ss_chair")
    standm = toon("#F2F1EC", rough=0.5, name="ss_stand")
    sheet = toon("#FFFFFF", rough=0.9, name="ss_sheetmusic")
    tux = "#111114"
    wood = toon("#7A3E1E", rough=0.35, name="ss_violin")
    rows = [(4.55, 0.28, 15), (3.75, 0.56, 12), (2.95, 0.84, 10), (2.2, 1.12, 7)]
    n_kid = 0
    for ri, (r, z, n) in enumerate(rows):
        for j in range(n):
            a = math.radians(-78 + 156 * (j + 0.5) / n + rnd.uniform(-2, 2))
            if not dark and ri == 0 and abs(math.degrees(a)) < 9:
                continue  # an aisle in front, where the host stands
            kx, ky = cx + r * math.sin(a), cy - r * math.cos(a)
            yaw = math.degrees(a)
            kid = person(coll, f"kid{n_kid}", kx, ky, yaw=yaw, seated=True, seed=300 + n_kid, top=tux, scale=0.74)
            kid.location.z = z
            for o in kid.children:  # tux trousers
                if "_thigh" in o.name or "_shin" in o.name:
                    o.data.materials.clear()
                    o.data.materials.append(toon(tux, name="ss_tux"))
            fx, fy = -math.sin(a), math.cos(a)  # toward the stage centre (behind the kid)
            ox, oy = math.sin(a), -math.cos(a)  # outward, toward the walk
            ps = [box(f"kid{n_kid}_shirt", (0.12, 0.01, 0.2), (0, -0.152, 0.47 + 0.55), "#FAFAF8", bevel=0.01, outline=0, coll=coll),
                  box(f"kid{n_kid}_bow", (0.07, 0.012, 0.025), (0, -0.158, 0.47 + 0.66), "#050506", bevel=0.006, outline=0, coll=coll)]
            for o in ps:
                o.parent = kid
            # white chair under the kid
            box(f"chair{n_kid}", (0.32, 0.32, 0.04), (kx + fx * 0.02, ky + fy * 0.02, z + 0.34), None, mat=chair, bevel=0.01, outline=0.002, coll=coll)
            bk = box(f"chairback{n_kid}", (0.32, 0.03, 0.38), (kx + fx * 0.17, ky + fy * 0.17, z + 0.55), None, mat=chair, bevel=0.01, outline=0.002, coll=coll)
            bk.rotation_euler = (0, 0, a)
            for lx, ly in ((-0.13, -0.13), (0.13, -0.13), (-0.13, 0.13), (0.13, 0.13)):
                cylinder(f"chairleg{n_kid}{lx}{ly}", 0.01, 0.34, (kx + lx, ky + ly, z + 0.17), None, mat=chair, outline=0, coll=coll, verts=6)
            # music stand out in front, with a white sheet of music
            sx_, sy_ = kx + ox * 0.5, ky + oy * 0.5
            cylinder(f"stand{n_kid}", 0.008, 0.95, (sx_, sy_, z + 0.48), None, mat=standm, outline=0, coll=coll, verts=6)
            for t in range(3):
                ta = t * 2.1
                _seg(coll, f"standleg{n_kid}{t}", (sx_, sy_, z + 0.15), (sx_ + 0.16 * math.cos(ta), sy_ + 0.16 * math.sin(ta), z + 0.005), 0.005, standm)
            desk = box(f"desk{n_kid}", (0.42, 0.02, 0.3), (sx_, sy_, z + 1.0), None, mat=standm, bevel=0.004, outline=0.002, coll=coll)
            desk.rotation_euler = (-0.35, 0, a)
            pg = box(f"music{n_kid}", (0.36, 0.006, 0.25), (sx_ - ox * 0.012, sy_ - oy * 0.012, z + 1.01), None, mat=sheet, bevel=0, outline=0, coll=coll)
            pg.rotation_euler = (-0.35, 0, a)
            # instrument
            kind = (n_kid * 7) % 10
            if kind < 5:  # violin / viola under the chin
                v = box(f"violin{n_kid}", (0.08, 0.24, 0.035), (0.1, -0.12, 0.47 + 0.6), None, mat=wood, bevel=0.015, outline=0.002, coll=coll)
                v.rotation_euler = (0.2, 0.3, -0.6)
                v.parent = kid
            elif kind < 7:  # cello between the knees
                c_ = capsule(f"cello{n_kid}", 0.13, 0.42, (0, -0.42, 0.25), None, mat=wood, outline=0.002, coll=coll, r2=0.11)
                c_.parent = kid
                nk = box(f"cellonk{n_kid}", (0.035, 0.03, 0.4), (0, -0.42, 0.85), "#1A1A1C", bevel=0.005, outline=0, coll=coll)
                nk.parent = kid
            elif kind < 9:  # flute held out to the side
                f_ = cylinder(f"flute{n_kid}", 0.008, 0.36, (0.16, -0.15, 0.47 + 0.66), None, mat=toon("#D9DCE2", metallic=1.0, rough=0.2, name="ss_flute"), rot=(0, math.pi / 2, 0.15), outline=0, coll=coll)
                f_.parent = kid
            n_kid += 1
    # white grand piano on the top tier, lid raised
    pz = 1.12
    pw = toon("#F7F6F2", rough=0.2, name="ss_piano")
    pr = bpy.data.objects.new("piano", None); coll.objects.link(pr)
    pp = [box("piano_body", (1.4, 1.9, 0.32), (0, 0, 0.85), None, mat=pw, bevel=0.15, outline=0.003, coll=coll),
          box("piano_lid", (1.35, 1.8, 0.03), (0.0, 0.1, 1.35), None, mat=pw, bevel=0.1, outline=0.002, coll=coll, rot=(0, -0.55, 0)),
          box("piano_keys", (1.2, 0.18, 0.04), (0, -1.0, 0.78), "#FFFFFF", bevel=0.005, outline=0.002, coll=coll)]
    for k in range(3):
        pp.append(cylinder(f"piano_leg{k}", 0.05, 0.7, ((-0.55, 0.55, 0)[k], (-0.7, -0.7, 0.8)[k], 0.35), None, mat=pw, outline=0.002, coll=coll))
    for k in range(18):
        pp.append(box(f"piano_black{k}", (0.025, 0.09, 0.02), (-0.55 + k * 0.065, -1.0, 0.81), "#111114", bevel=0, outline=0, coll=coll))
    for o in pp:
        o.parent = pr
    pr.location = (cx - 1.0, cy + 0.6, pz)
    pr.rotation_euler = (0, 0, math.radians(30))
    # mic stands on booms between the rows
    micm = toon("#1C1C1E", metallic=0.5, rough=0.35, name="ss_mic")
    for k, a_deg in enumerate((-60, -32, -12, 14, 38, 62)):
        a = math.radians(a_deg)
        r = 4.15 if k % 2 else 3.35
        z = 0.56 if k % 2 else 0.84
        mx, my = cx + r * math.sin(a), cy - r * math.cos(a)
        _seg(coll, f"micpole{k}", (mx, my, z), (mx, my, z + 1.55), 0.01, micm)
        _seg(coll, f"micboom{k}", (mx, my, z + 1.5), (mx + 0.5 * math.sin(a), my - 0.5 * math.cos(a), z + 1.25), 0.008, micm)
        sphere(f"mic{k}", 0.025, (mx + 0.52 * math.sin(a), my - 0.52 * math.cos(a), z + 1.22), (1, 1, 1.6), None, mat=micm, outline=0, coll=coll, segs=8)
    # the conductor on a small white podium at the stage edge (stage left), back to the walk
    a = math.radians(-46)
    px_, py2 = cx + 5.35 * math.sin(a), cy - 5.35 * math.cos(a)
    cylinder("podium", 0.4, 0.3, (px_, py2, 0.15), None, mat=stage, outline=0.002, coll=coll)
    cond = person(coll, "conductor", px_, py2, yaw=math.degrees(a) + 180, seed=77, top="#141416")
    cond.location.z = 0.3
    # guests on white benches across the walk, left and right of a central aisle (camera side)
    bench_m = toon("#F4F3EF", rough=0.6, name="ss_bench")
    gk = 0
    for ri, r in enumerate((7.6, 8.4, 9.2)):
        for side in (1, -1):
            for j in range(9):
                a = math.radians(side * (24 + j * 6.5))
                gx, gy = cx + r * math.sin(a), cy - r * math.cos(a)
                if j % 3 == 0:
                    bn = box(f"bench{ri}{side}{j}", (1.4, 0.4, 0.42), (gx, gy, 0.21), None, mat=bench_m, bevel=0.01, outline=0.002, coll=coll)
                    bn.rotation_euler = (0, 0, a)
                person(coll, f"guest{gk}", gx, gy, yaw=math.degrees(a) + 180, seated=True, seed=600 + gk)
                gk += 1
    # photographers at the far end of the walk (stage right)
    for k in range(7):
        a = math.radians(70 + k * 3)
        person(coll, f"photog{k}", cx + 8.0 * math.sin(a), cy - 8.0 * math.cos(a) + (k % 2) * 0.3, yaw=a * 57.3 + 180, seed=900 + k, prop="camera")
    # models on the walk round the front of the stage
    looks = [("leather", -3.6, -0.45, 55), ("cream", 3.9, 0.3, -60), ("trench", -5.4, 1.9, 70), ("red", 5.3, 2.4, -75)]
    for k, (lk, x, y, yaw) in enumerate(looks):
        _ss26_model(coll, f"ssmodel{k}", x, y, yaw, 50 + k, lk)
    _ss26_model(coll, "ssmodel_fut", -0.85, -1.0, 12, 61, "shirt")
    if dark:
        lights(sky="#101012", ambient=0.12, sun_color="#FFFFFF", sun_energy=0.0, sun_angle=(60, 0, 30), fill=False)
        area_light("stage_top", (cx, cy, 8.0), energy=1600, size=8.0, color="#FFFFFF", rot=(0, 0, 0))
    else:
        lights(sky="#B8BABE", ambient=0.2, sun_color="#FFFFFF", sun_energy=0.2, sun_angle=(70, 0, 20), fill=False)
        for k, (lx, ly) in enumerate(((0, 4), (-6, 0), (6, 0), (0, -4))):
            area_light(f"hall{k}", (lx, ly, H - 1.2), energy=700, size=6.0, color="#FFFDF8", rot=(0, 0, 0))
        area_light("front_soft", (0.3, -6.0, 2.4), energy=260, size=4.0, color="#FFFAF4", rot=(math.radians(72), 0, 0))
    return {
        "marks": {"host": (0.15, -1.1, 0), "walk": (-0.25, -1.25, 8), "center": (0, -1.6, 0), "runway_start": (-5.6, 0.8, 70),
                  "runway_mid": (0, -1.6, 0), "runway_end": (5.6, 0.8, -70), "left": (-1.2, -1.4, 10), "right": (1.2, -1.4, -10),
                  "front": (0, -2.6, 0), "back": (0, -0.6, 0), "entrance": (-6.5, 2.0, 80), "exit": (6.5, 2.0, -80)},
        "surfaces": {"floor": (0, -1.6, 0)},
        "seats": {}, "props": {},
        "camera": {"wide": (0.3, -7.5, 2.4), "target": (0, 3.0, 1.2)},
    }


# ---------------------------------------------------------------- Rick Owens Aircuts
def _ro_card(coll, name, pair, h, loc, rot=(0, 0, 0)):
    """One of the user's real Aircut pairs (cut-out photo). loc is the hem centre. Returns its width."""
    p = _cl(f"ro-{pair}")
    if not p:
        return 0.5
    c, w = P._photo_card(name, p, h, coll)
    c.location = loc
    c.rotation_euler = rot
    return w


def _ro_shell(coll, pre, w, d, h, floor, wall, ceil):
    plane("floor", w, d + 4, (0, -2, 0), mat=floor, coll=coll)
    plane("wall_back", w, h, (0, d / 2, h / 2), (math.pi / 2, 0, 0), mat=wall, coll=coll)
    for sx in (1, -1):
        plane(f"wall{sx}", d + 4, h, (sx * w / 2, -2, h / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=wall, coll=coll)
    plane("ceiling", w, d + 4, (0, -2, h), (math.pi, 0, 0), mat=ceil, coll=coll)


def _ro_formwork(coll, w, d, h, line, step=1.4):
    """Shuttering joints and tie holes of cast concrete on the back and side walls."""
    n = int(w / step)
    for k in range(n + 1):
        x = -w / 2 + k * step
        box(f"fj{k}", (0.012, 0.006, h), (x, d / 2 - 0.004, h / 2), line, bevel=0, outline=0, coll=coll)
        for z in (0.5, 1.5, 2.5):
            cylinder(f"fh{k}{z}", 0.022, 0.01, (x + step / 2, d / 2 - 0.006, z), line, rot=(math.pi / 2, 0, 0), outline=0, coll=coll, verts=10)
    for z in (1.0, 2.0, 3.0):
        if z < h:
            box(f"fjh{z}", (w, 0.006, 0.012), (0, d / 2 - 0.004, z), line, bevel=0, outline=0, coll=coll)
            for sx in (1, -1):
                box(f"fjs{sx}{z}", (0.006, d + 4, 0.012), (sx * (w / 2 - 0.004), -2, z), line, bevel=0, outline=0, coll=coll)


def _ro_boot(coll, name, x, y, z=0.0, yaw=0.0, col="#0C0C0D", straps=True):
    """A heavy lug-soled boot with buckled straps, as on the FW13 runway."""
    r = bpy.data.objects.new(name, None)
    coll.objects.link(r)
    lm = toon(col, pattern="leather", rough=0.4, name=f"ro_boot_{col}")
    ps = [box(f"{name}_sole", (0.12, 0.3, 0.05), (0, 0, 0.025), "#1A1A1B", bevel=0.01, outline=0.002, coll=coll),
          box(f"{name}_foot", (0.11, 0.27, 0.09), (0, -0.005, 0.09), None, mat=lm, bevel=0.035, outline=0.003, coll=coll),
          cylinder(f"{name}_shaft", 0.062, 0.24, (0, 0.07, 0.23), None, mat=lm, outline=0.003, coll=coll, r2=0.068)]
    for i in range(5):
        ps.append(box(f"{name}_lug{i}", (0.125, 0.03, 0.02), (0, -0.12 + i * 0.06, 0.01), "#0A0A0A", bevel=0, outline=0, coll=coll))
    if straps:
        for i, zz in enumerate((0.17, 0.3)):
            ps.append(torus(f"{name}_strap{i}", 0.066, 0.012, (0, 0.07, zz), None, mat=lm, outline=0.002, coll=coll, major_seg=16, minor_seg=6))
            ps.append(box(f"{name}_buckle{i}", (0.03, 0.012, 0.028), (0.045, 0.015, zz), "#A9ACB0", bevel=0.003, outline=0, coll=coll))
    for o in ps:
        o.parent = r
    r.location = (x, y, z)
    r.rotation_euler = (0, 0, math.radians(yaw))
    return r


def _ro_jacket(coll, name, x, y, ztop, col, rnd, yaw=0.0):
    """A slim leather biker on a hanger, long narrow sleeves and an off-centre zip."""
    r = bpy.data.objects.new(name, None)
    coll.objects.link(r)
    lm = toon(col, pattern="leather", rough=0.42, name=f"ro_jk_{col}")
    ps = [box(f"{name}_b", (0.36, 0.13, 0.58), (0, 0, -0.38), None, mat=lm, bevel=0.05, outline=0.003, coll=coll),
          torus(f"{name}_hk", 0.03, 0.004, (0, 0, -0.02), "#8A8E92", rot=(math.pi / 2, 0, 0), outline=0, coll=coll, major_seg=10, minor_seg=4)]
    for sx in (1, -1):
        ps.append(capsule(f"{name}_s{sx}", 0.045, 0.62, (sx * 0.2, 0, -0.17), None, mat=lm, rot=(0, -sx * 0.08, 0), outline=0.002, coll=coll, r2=0.032))
        ps.append(box(f"{name}_l{sx}", (0.1, 0.02, 0.2), (sx * 0.07, -0.07, -0.22), None, mat=lm, bevel=0.01, outline=0.002, coll=coll, rot=(0, sx * 0.5, 0)))
    ps.append(box(f"{name}_z", (0.01, 0.008, 0.42), (0.06, -0.07, -0.44), "#B4B7BB", bevel=0, outline=0, coll=coll, rot=(0, 0.14, 0)))
    for o in ps:
        o.parent = r
    r.location = (x, y, ztop)
    r.rotation_euler = (0, 0, math.radians(yaw))
    return r


def ro_paris(coll, opts):
    """Rick Owens' Paris studio, after the published photos of his house on Place du Palais Bourbon: raw
    unpolished concrete everywhere, tall old windows with grey light, wiring plaited into a bare-bulb
    chandelier, his own black plywood and antler furniture, a grey felt daybed; set to work with a cutting
    table of black hides and patterns, draped dress forms, a rail of leather bikers, rows of boots, and two
    real Aircut pairs hung on chains. rack 'jeans_hero' adds a low hard light on centre."""
    rnd = random.Random(opts.get("seed", 2003))
    w, d, h = 7.2, 6.6, 3.8
    conc = toon("#8E8C88", pattern="concrete", scale=0.6, rough=0.9, contrast=0.24, name="rp_wall")
    _ro_shell(coll, "rp", w, d, h, toon("#6E6C69", pattern="concrete", scale=0.5, rough=0.75, contrast=0.22, name="rp_floor"), conc,
              toon("#7C7A77", pattern="concrete", scale=0.5, name="rp_ceil"))
    _ro_formwork(coll, w, d, h, "#6A6865")
    black = toon("#121213", rough=0.55, name="rp_black")
    ply = toon("#1A1918", pattern="wood", scale=2.0, rough=0.6, name="rp_ply")
    steel = toon("#8A8D92", metallic=0.9, rough=0.35, name="rp_steel")
    # tall French windows (left) with folded shutters
    for k, wy in enumerate((-1.0, 1.4)):
        plane(f"win{k}", 1.2, 2.7, (-w / 2 + 0.02, wy, 1.65), (math.pi / 2, 0, math.pi / 2), mat=toon("#C6D0DA", emission=1.1, name="rp_day"), coll=coll)
        for dy in (-0.6, 0, 0.6):
            box(f"wm{k}{dy}", (0.06, 0.05, 2.75), (-w / 2 + 0.05, wy + dy, 1.65), "#3A3937", bevel=0.004, outline=0.001, coll=coll)
        for dz in (-1.35, -0.45, 0.45, 1.35):
            box(f"wb{k}{dz}", (0.05, 1.2, 0.035), (-w / 2 + 0.05, wy, 1.65 + dz), "#3A3937", bevel=0.004, outline=0.001, coll=coll)
        for sy in (-1, 1):
            box(f"shut{k}{sy}", (0.2, 0.05, 2.7), (-w / 2 + 0.12, wy + sy * 0.68, 1.65), "#77756F", bevel=0.005, outline=0.002, coll=coll)
    # the two real pairs hung on chains (the waxed pair near centre, the flared pair further back)
    def hang(nm, pair, x, y, z, hh, yaw=0.0):
        cw = _ro_card(coll, nm, pair, hh, (x, y, z), (0, 0, yaw))
        cylinder(f"{nm}_bar", 0.012, cw * 0.9, (x, y, z + hh + 0.02), None, mat=steel, rot=(0, math.pi / 2, yaw), outline=0, coll=coll)
        for sx in (-0.3, 0.3):
            for i in range(int((h - z - hh) / 0.07)):
                torus(f"{nm}_ch{sx}{i}", 0.02, 0.005, (x + sx * cw * 0.9, y, z + hh + 0.05 + i * 0.07), None, mat=steel, rot=(math.pi / 2, 0, (i % 2) * math.pi / 2), outline=0, coll=coll, major_seg=8, minor_seg=4)
            box(f"{nm}_clip{sx}", (0.04, 0.03, 0.07), (x + sx * cw * 0.9, y - 0.02, z + hh - 0.01), None, mat=steel, bevel=0.004, outline=0.001, coll=coll)
        return cw
    cw = hang("hero_waxed", "waxed", -0.85, 0.5, 0.75, 1.3)
    hang("hero_flare", "flare", 1.0, 1.1, 0.8, 1.25)
    # cutting table along the back: hides, patterns, tools, a zip laid out in its curve
    ty = d / 2 - 0.6
    box("ct_top", (3.6, 0.9, 0.07), (-0.6, ty, 0.88), None, mat=conc, bevel=0.01, outline=0.003, coll=coll)
    for sx in (-2.1, 0.9):
        box(f"ct_leg{sx}", (0.12, 0.85, 0.85), (sx, ty, 0.42), None, mat=conc, bevel=0.01, outline=0.002, coll=coll)
    hd = sphere("hide", 0.5, (-1.5, ty, 0.925), (1.2, 0.75, 0.01), None, mat=toon("#141415", pattern="leather", rough=0.35, name="rp_hide"), outline=0.002, coll=coll)
    hd.rotation_euler = (0, 0, 0.2)
    for k in range(4):
        box(f"patt{k}", (0.34, 0.24, 0.004), (-0.6 + k * 0.32, ty + rnd.uniform(-0.15, 0.15), 0.922 + k * 0.004), "#D8C9A4", bevel=0.03, outline=0.001, coll=coll, rot=(0, 0, rnd.uniform(-0.5, 0.5)))
    for k in range(26):
        a = k / 25 * 1.3
        box(f"zipt{k}", (0.016, 0.01, 0.008), (0.45 + 0.42 * math.sin(a), ty - 0.3 + 0.42 * (1 - math.cos(a)), 0.94), None, mat=steel, bevel=0, outline=0, coll=coll, rot=(0, 0, a))
    for k in range(5):
        cylinder(f"roll{k}", 0.075, 0.9, (2.55 + (k % 3) * 0.17, ty + 0.3, 0.5 + (k // 3) * 0.02), None, mat=toon(["#141415", "#2A2927", "#5A5853", "#1C1B1A", "#3E3C38"][k], pattern="canvas", name=f"rp_roll{k}"), rot=(0.1, 0.05 * k, 0), outline=0.002, coll=coll)
    for sx in (0, 0.05):
        torus(f"shear{sx}", 0.03, 0.008, (0.1 + sx, ty - 0.32, 0.93), None, mat=black, outline=0, coll=coll, major_seg=12, minor_seg=5)
    box("shearb", (0.02, 0.2, 0.006), (0.125, ty - 0.2, 0.93), None, mat=steel, bevel=0.002, outline=0, coll=coll)
    # rail of leather bikers and long tees on the back wall
    cylinder("rail", 0.016, 3.0, (-0.8, d / 2 - 0.25, 2.35), None, mat=black, rot=(0, math.pi / 2, 0), outline=0, coll=coll)
    for k in range(7):
        _ro_jacket(coll, f"jk{k}", -2.1 + k * 0.42, d / 2 - 0.25, 2.34, rnd.choice(["#121213", "#1D1B1A", "#4A4742", "#2A2624"]), rnd, yaw=rnd.uniform(-25, 25))
    # draped dress forms
    for k, (fx, fy) in enumerate(((2.6, 0.3), (2.9, 1.5))):
        cylinder(f"fs{k}", 0.018, 0.9, (fx, fy, 0.45), None, mat=black, outline=0, coll=coll)
        cylinder(f"fb{k}", 0.22, 0.03, (fx, fy, 0.015), None, mat=black, outline=0.002, coll=coll)
        sphere(f"ft{k}", 0.18, (fx, fy, 1.3), (1, 0.75, 1.8), None, mat=toon("#C9BDA6", pattern="canvas", name="rp_form"), outline=0.003, coll=coll)
        cylinder(f"fd{k}", 0.27, 0.85, (fx, fy, 1.0), None, mat=toon(["#151515", "#6B6862"][k], pattern="canvas", rough=0.9, name=f"rp_drape{k}"), outline=0.003, coll=coll, r2=0.13)
        for j in range(6):
            a = j * 1.05
            _seg(coll, f"ff{k}{j}", (fx + 0.13 * math.cos(a), fy + 0.13 * math.sin(a), 1.4), (fx + 0.28 * math.cos(a + 0.3), fy + 0.28 * math.sin(a + 0.3), 0.58), 0.022, toon(["#1E1E1E", "#77746D"][k], name=f"rp_fold{k}"))
    # his furniture: black plywood block chair with an antler, grey felt daybed, plywood stool with books
    box("ch_seat", (0.7, 0.7, 0.4), (-2.6, -1.6, 0.2), None, mat=ply, bevel=0.01, outline=0.003, coll=coll)
    box("ch_back", (0.7, 0.1, 0.9), (-2.6, -1.28, 0.65), None, mat=ply, bevel=0.01, outline=0.003, coll=coll)
    bone = toon("#CFC2A8", rough=0.6, name="rp_bone")
    for i, (p, q) in enumerate((((0, 0, 0), (0.12, 0, 0.3)), ((0.12, 0, 0.3), (0.06, 0, 0.6)), ((0.12, 0, 0.3), (0.32, 0, 0.45)), ((0.06, 0.0, 0.6), (0.2, 0, 0.8)), ((0.06, 0, 0.6), (-0.06, 0, 0.78)))):
        _seg(coll, f"antler{i}", (-2.35 + p[0], -1.28, 1.0 + p[2]), (-2.35 + q[0], -1.28, 1.0 + q[2]), 0.018, bone)
    box("bed_base", (0.95, 2.0, 0.22), (2.95, -1.7, 0.11), None, mat=ply, bevel=0.01, outline=0.003, coll=coll)
    box("bed_felt", (0.9, 1.95, 0.18), (2.95, -1.7, 0.31), None, mat=toon("#77756F", pattern="fleece", rough=1.0, name="rp_felt"), bevel=0.05, outline=0.003, coll=coll)
    cylinder("bed_bol", 0.13, 0.85, (2.95, -0.9, 0.5), None, mat=toon("#5E5C57", pattern="fleece", name="rp_felt2"), rot=(0, math.pi / 2, 0), outline=0.003, coll=coll)
    box("stool", (0.4, 0.4, 0.42), (1.9, -0.9, 0.21), None, mat=ply, bevel=0.008, outline=0.003, coll=coll)
    for k in range(5):
        box(f"bk{k}", (0.28, 0.2, 0.035), (1.9, -0.9, 0.44 + k * 0.036), rnd.choice(["#141414", "#D9D5CB", "#6A6761"]), bevel=0.003, outline=0.001, coll=coll, rot=(0, 0, rnd.uniform(-0.3, 0.3)))
    for k in range(6):
        _ro_boot(coll, f"bt{k}", 1.55 + k * 0.17, 2.15, yaw=rnd.uniform(-6, 6), straps=k % 2 == 0)
    # chandelier of plaited wire and bare bulbs, exposed conduit
    wire = toon("#0E0E0F", name="rp_wire")
    for k in range(3):
        a = k * 2.1 + 0.4
        tip = (0.3 + 0.45 * math.cos(a), 0.9 + 0.45 * math.sin(a), 2.75)
        _seg(coll, f"cw{k}", (0.3, 0.9, h), (0.3, 0.9, 3.05), 0.012, wire)
        _seg(coll, f"ca{k}", (0.3, 0.9, 3.05), tip, 0.01, wire)
        sphere(f"cb{k}", 0.05, (tip[0], tip[1], tip[2] - 0.06), (1, 1, 1.25), None, mat=toon("#FFE2B4", emission=5.0, name="rp_bulb"), outline=0, coll=coll)
    for z in (3.3, 3.4):
        cylinder(f"cond{z}", 0.014, w, (0, d / 2 - 0.03, z), None, mat=steel, rot=(0, math.pi / 2, 0), outline=0, coll=coll)
    lights(sky="#8E949C", ambient=0.2, sun_color="#E8EEF6", sun_energy=0.5, sun_angle=(55, 0, -70), fill=False)
    area_light("window_soft", (-w / 2 + 0.35, 0.2, 1.8), energy=200, size=3.0, color="#DCE8F6", rot=(0, math.radians(-90), 0))
    area_light("front_soft", (0.3, -4.0, 2.2), energy=230, size=3.5, color="#FFF4E8", rot=(math.radians(70), 0, 0))
    _spot(coll, "card_a", (-0.4, -1.3, 2.9), (-0.85, 0.5, 1.5), energy=170, size_deg=42, blend=0.6)
    _spot(coll, "card_b", (1.2, -0.9, 3.0), (1.0, 1.1, 1.5), energy=130, size_deg=42, blend=0.6)
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_low", (-0.6, -2.4, 1.4), (0.0, -0.7, 0.35), energy=190, color=(1, 0.97, 0.92), size_deg=36, blend=0.5)
    return {"marks": {"center": (0.1, -0.7, 0), "table": (0.35, 0.9, 0), "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.8, 0), "entrance": (0, -3.4, 0)},
            "surfaces": {"zip": (-0.85 - cw * 0.14, 0.45, 1.65), "jeans": (-0.85, 0.45, 1.3), "table": (-0.6, ty, 0.92), "floor": (0.3, -0.5, 0)},
            "seats": {"daybed": (2.7, -1.7, -90)}, "props": {}, "camera": {"wide": (0.2, -4.4, 1.7), "target": (0, 1.2, 1.3)}}


def ro_la(coll, opts):
    """The 1990s Los Angeles shop-front workroom off Hollywood Boulevard: painted brick, windows blacked
    out with a slit of palm trees and sunset, worn boards, an industrial sewing machine, a cutting table on
    trestles, a dye tub with tees dripping on a line, rolls of army-surplus cloth, a couch under blankets,
    milk crates of records, a box fan, a radio, bare bulbs."""
    rnd = random.Random(opts.get("seed", 1994))
    w, d, h = 6.4, 6.0, 3.2
    _ro_shell(coll, "rl", w, d, h, toon("#4A3A2C", pattern="concrete", scale=0.5, rough=0.7, contrast=0.15, name="rl_floor"),
              toon("#6E655A", pattern="bricks", scale=1.0, rough=0.9, name="rl_brick"), toon("#2A2622", name="rl_ceil"))
    _planks(coll, "rl", w, (-5.0, d / 2), "#2C2119", rnd)
    metal = toon("#5A5C60", metallic=0.6, rough=0.4, name="rl_metal")
    wood = toon("#7A5A3A", pattern="wood", scale=2.0, rough=0.6, name="rl_wood")
    # blacked-out shop window with a peeled slit onto the street
    wx = 1.55
    box("sw_frame", (2.5, 0.1, 2.2), (wx, d / 2 - 0.04, 1.55), "#2E2A26", bevel=0.01, outline=0.003, coll=coll)
    plane("sw_sky", 2.3, 2.0, (wx, d / 2 - 0.1, 1.55), (math.pi / 2, 0, 0), mat=toon("#F08A4A", emission=1.3, name="rl_sunset"), coll=coll)
    for k, px in enumerate((wx - 0.32, wx + 0.05, wx + 0.36)):
        ph = 0.95 + (k % 2) * 0.25
        _seg(coll, f"palm{k}", (px, d / 2 - 0.115, 0.6), (px + 0.03, d / 2 - 0.115, 0.6 + ph), 0.012, toon("#2A1420", name="rl_palm"))
        for j in range(7):
            a = -0.5 + j * 0.7
            _seg(coll, f"frond{k}{j}", (px + 0.03, d / 2 - 0.115, 0.6 + ph), (px + 0.03 + 0.17 * math.cos(a), d / 2 - 0.115, 0.6 + ph + 0.12 * math.sin(a)), 0.009, toon("#2A1420", name="rl_palm"))
    for sx in (-1, 1):  # black paper taped over most of the glass
        box(f"paper{sx}", (0.68, 0.01, 2.02), (wx + sx * 0.82, d / 2 - 0.13, 1.55), "#0D0D0E", bevel=0, outline=0.002, coll=coll, rot=(0, sx * 0.02, 0))
        for k in range(4):
            box(f"tape{sx}{k}", (0.12, 0.012, 0.035), (wx + sx * 0.5, d / 2 - 0.137, 0.75 + k * 0.52), "#B9AE93", bevel=0, outline=0, coll=coll, rot=(0, rnd.uniform(-0.4, 0.4), 0))
    # cutting table on trestles with cut black pieces, chalk, pins, an ashtray and coffee
    tx, ty = -1.35, 1.35
    box("tt", (2.2, 0.95, 0.05), (tx, ty, 0.88), None, mat=wood, bevel=0.005, outline=0.003, coll=coll)
    for sx in (-0.85, 0.85):
        for sy in (-0.35, 0.35):
            for q in (-0.14, 0.14):
                _seg(coll, f"tr{sx}{sy}{q}", (tx + sx, ty + sy, 0.86), (tx + sx + q, ty + sy, 0), 0.02, wood)
    for k in range(5):
        box(f"piece{k}", (0.5, 0.2, 0.006), (tx - 0.75 + k * 0.36, ty + rnd.uniform(-0.2, 0.2), 0.91 + k * 0.005), None, mat=toon(["#161616", "#24221F", "#3B3833"][k % 3], pattern="canvas", name=f"rl_pc{k % 3}"), bevel=0.04, outline=0.002, coll=coll, rot=(0, 0, rnd.uniform(-0.8, 0.8)))
    for k in range(3):
        box(f"chalk{k}", (0.05, 0.03, 0.01), (tx + 0.6 + k * 0.07, ty - 0.35, 0.93), "#F1EEE4", bevel=0.004, outline=0, coll=coll, rot=(0, 0, k))
    cylinder("cup", 0.035, 0.09, (tx + 0.95, ty - 0.25, 0.95), "#E9E3D2", outline=0.002, coll=coll)
    sphere("pincush", 0.05, (tx + 0.8, ty + 0.2, 0.94), (1, 1, 0.7), "#8E1E22", outline=0.002, coll=coll)
    for k in range(7):
        _seg(coll, f"pin{k}", (tx + 0.8, ty + 0.2, 0.96), (tx + 0.8 + 0.05 * math.cos(k), ty + 0.2 + 0.05 * math.sin(k), 1.02), 0.0025, metal)
    # industrial sewing machine by the right wall, with someone at it
    mx, my = 2.35, 0.9
    box("mt", (1.0, 0.55, 0.05), (mx, my, 0.78), None, mat=wood, bevel=0.005, outline=0.003, coll=coll)
    for sx in (-0.42, 0.42):
        box(f"ml{sx}", (0.05, 0.5, 0.76), (mx + sx, my, 0.38), None, mat=metal, bevel=0.004, outline=0.002, coll=coll)
    grn = toon("#4A5A50", rough=0.35, name="rl_mach")
    box("mb", (0.5, 0.18, 0.06), (mx, my, 0.83), None, mat=grn, bevel=0.015, outline=0.003, coll=coll)
    box("mp", (0.12, 0.14, 0.26), (mx + 0.18, my, 0.97), None, mat=grn, bevel=0.03, outline=0.003, coll=coll)
    box("ma", (0.46, 0.12, 0.1), (mx, my, 1.1), None, mat=grn, bevel=0.03, outline=0.003, coll=coll)
    box("mh", (0.09, 0.1, 0.18), (mx - 0.18, my, 1.02), None, mat=grn, bevel=0.02, outline=0.003, coll=coll)
    cylinder("mw", 0.07, 0.03, (mx + 0.27, my, 1.08), None, mat=metal, rot=(0, math.pi / 2, 0), outline=0.002, coll=coll)
    box("mc", (0.4, 0.4, 0.012), (mx - 0.25, my - 0.12, 0.815), "#151516", bevel=0.01, outline=0.001, coll=coll, rot=(0, 0, 0.3))
    person(coll, "sewer", mx, my + 0.5, seated=True, seed=9, top="#1B1B1D")
    # dye tub and a line of dripping tees
    cylinder("tub", 0.42, 0.55, (-2.45, -0.6, 0.28), None, mat=metal, outline=0.004, coll=coll, r2=0.46)
    cylinder("dye", 0.42, 0.02, (-2.45, -0.6, 0.52), None, mat=toon("#0F0E12", rough=0.08, name="rl_dye"), outline=0, coll=coll)
    _seg(coll, "paddle", (-2.5, -0.65, 0.4), (-2.15, -0.35, 1.25), 0.02, wood)
    _seg(coll, "line", (-w / 2, 2.35, 2.35), (0.2, 2.6, 2.4), 0.006, toon("#D9D2C0", name="rl_rope"))
    for k in range(6):
        x = -2.8 + k * 0.52
        c = ["#1A1A1B", "#4A4742", "#77726A", "#242322", "#5C5750", "#151515"][k]
        fm = toon(c, pattern="canvas", rough=0.9, name=f"rl_tee{k}")
        box(f"tee{k}", (0.36, 0.03, 0.72), (x, 2.42 + k * 0.02, 1.98), None, mat=fm, bevel=0.015, outline=0.002, coll=coll)
        for sx in (1, -1):
            box(f"teesl{k}{sx}", (0.1, 0.03, 0.5), (x + sx * 0.2, 2.42 + k * 0.02, 2.06), None, mat=fm, bevel=0.012, outline=0.002, coll=coll, rot=(0, -sx * 0.12, 0))
            box(f"peg{k}{sx}", (0.015, 0.045, 0.06), (x + sx * 0.12, 2.42 + k * 0.02, 2.36), "#C9A97A", bevel=0, outline=0, coll=coll)
    # surplus cloth rolls, couch under army blankets, crates, fan, radio, pinned sketches
    for k in range(6):
        cylinder(f"cr{k}", 0.09, 1.5, (-2.95 + (k % 3) * 0.19, 2.75 - (k // 3) * 0.2, 0.78), None, mat=toon(["#4B4A35", "#2A2A28", "#6B6146", "#1A1A1A", "#57533F", "#37342E"][k], pattern="canvas", name=f"rl_roll{k}"), rot=(0.08, 0.04 * (k % 3), 0), outline=0.002, coll=coll)
    blanket = toon("#4F4D3C", pattern="fleece", rough=1.0, name="rl_blanket")
    box("co_seat", (0.8, 1.7, 0.4), (2.75, -1.2, 0.22), None, mat=blanket, bevel=0.08, outline=0.003, coll=coll)
    box("co_back", (0.25, 1.7, 0.45), (3.0, -1.2, 0.6), None, mat=blanket, bevel=0.09, outline=0.003, coll=coll)
    box("co_throw", (0.82, 0.6, 0.03), (2.74, -1.5, 0.44), "#8A857A", bevel=0.01, outline=0.002, coll=coll)
    for k, (cx, cy) in enumerate(((1.15, 2.45), (1.6, 2.45), (1.15, 2.05))):
        box(f"crate{k}", (0.38, 0.34, 0.3), (cx, cy, 0.15), None, mat=toon(["#7A2A22", "#2A4A6A", "#4A4A48"][k], rough=0.5, name=f"rl_crate{k}"), bevel=0.01, outline=0.003, coll=coll)
        for j in range(8):
            box(f"lp{k}{j}", (0.02, 0.29, 0.29), (cx - 0.15 + j * 0.043, cy, 0.24), rnd.choice(["#141414", "#D9D2C0", "#8E2A22", "#3A4A5A"]), bevel=0, outline=0, coll=coll)
    box("radio", (0.42, 0.14, 0.24), (1.37, 2.45, 0.5), "#1C1C1E", bevel=0.02, outline=0.003, coll=coll)
    for sx in (-0.12, 0.12):
        cylinder(f"spk{sx}", 0.065, 0.02, (1.37 + sx, 2.375, 0.49), "#4A4C50", rot=(math.pi / 2, 0, 0), outline=0.001, coll=coll)
    _seg(coll, "aerial", (1.52, 2.45, 0.62), (1.75, 2.45, 1.0), 0.004, metal)
    box("fan", (0.55, 0.14, 0.55), (0.45, 2.7, 0.28), "#B9B2A0", bevel=0.02, outline=0.003, coll=coll)
    for r_ in (0.08, 0.15, 0.22):
        torus(f"fang{r_}", r_, 0.005, (0.45, 2.62, 0.28), None, mat=metal, rot=(math.pi / 2, 0, 0), outline=0, coll=coll, major_seg=20, minor_seg=4)
    for k in range(7):
        x, z = -w / 2 + 0.012, 1.5 + (k % 2) * 0.42
        y = -1.6 + k * 0.38
        box(f"sk{k}", (0.004, 0.24, 0.32), (x, y, z), "#E6DFCD", bevel=0, outline=0.001, coll=coll, rot=(rnd.uniform(-0.12, 0.12), 0, 0))
        _seg(coll, f"skb{k}", (x + 0.006, y, z + 0.1), (x + 0.006, y + 0.02, z - 0.02), 0.012, toon("#1A1A1A", name="rl_ink"))
        for q in (-0.03, 0.04):
            _seg(coll, f"skl{k}{q}", (x + 0.006, y + 0.02, z - 0.02), (x + 0.006, y + q, z - 0.13), 0.006, toon("#1A1A1A", name="rl_ink"))
    for k, (bx, by) in enumerate(((-1.3, 1.0), (0.4, 0.3), (2.1, 0.7))):
        _seg(coll, f"cord{k}", (bx, by, h), (bx, by, h - 0.8), 0.005, toon("#0E0E10", name="rl_cord"))
        sphere(f"bulb{k}", 0.05, (bx, by, h - 0.86), (1, 1, 1.25), None, mat=toon("#FFD49A", emission=6.0, name="rl_bulb"), outline=0, coll=coll).visible_shadow = False
        lt = bpy.data.lights.new(f"bulb{k}", "POINT"); lt.energy = 42; lt.color = (1.0, 0.8, 0.56); lt.shadow_soft_size = 0.05
        lo = bpy.data.objects.new(f"bulb{k}", lt); coll.objects.link(lo); lo.location = (bx, by, h - 0.95)
    plane("rug", 2.6, 1.7, (0.35, -0.7, 0.012), mat=toon("#5A2A24", pattern="fleece", rough=1.0, name="rl_rug"), coll=coll)
    plane("rug_in", 2.3, 1.4, (0.35, -0.7, 0.015), mat=toon("#7A4434", pattern="fleece", rough=1.0, name="rl_rug2"), coll=coll)
    for k in range(26):  # offcuts and thread on the boards
        sx_, sy_ = rnd.uniform(-2.2, 2.2), rnd.uniform(-1.9, 2.0)
        box(f"scrap{k}", (rnd.uniform(0.06, 0.2), rnd.uniform(0.03, 0.09), 0.006), (sx_, sy_, 0.022), rnd.choice(["#141414", "#3B3833", "#77726A", "#B9AE93"]), bevel=0, outline=0.001, coll=coll, rot=(0, 0, rnd.uniform(0, 3)))
    for k in range(8):  # cones of thread on a wall shelf over the machine
        cylinder(f"cone{k}", 0.05, 0.14, (w / 2 - 0.12, 0.2 + k * 0.17, 1.63), rnd.choice(["#141414", "#D9D2C0", "#4A4742", "#6B6146"]), outline=0.002, coll=coll, r2=0.025)
    box("coneshelf", (0.22, 1.5, 0.03), (w / 2 - 0.12, 0.8, 1.54), None, mat=wood, bevel=0, outline=0.002, coll=coll)
    lights(sky="#5A4638", ambient=0.3, sun_color="#FFB27A", sun_energy=0.3, sun_angle=(60, 0, 30), fill=False)
    area_light("front_soft", (0.3, -3.8, 2.1), energy=250, size=3.4, color="#FFE6C8", rot=(math.radians(72), 0, 0))
    area_light("sunset", (wx, d / 2 - 0.5, 1.6), energy=60, size=1.0, color="#FF8A4A", rot=(math.radians(-90), 0, 0))
    return {"marks": {"center": (0.25, -0.5, 0), "table": (-0.6, 0.35, 8), "machine": (1.35, 0.1, -12), "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.7, 0), "entrance": (0, -3.2, 0)},
            "surfaces": {"table": (tx, ty, 0.91), "floor": (0.3, -0.5, 0)}, "seats": {"couch": (2.6, -1.2, -90)}, "props": {},
            "camera": {"wide": (0.2, -4.1, 1.6), "target": (0, 1.2, 1.2)}}


def ro_wash(coll, opts):
    """An Italian denim wash and finishing house: white tiles, a row of big steel drum washers, a heat press
    laying clear foil on a pair of trousers with foil rolls beside it, black jeans travelling on an overhead
    chain, trouser forms, carts of wet denim, pipes, gauges, steam, hoses and a wet concrete floor with a
    drain; the real grey and waxed pairs hang on the chain in front; two workers."""
    rnd = random.Random(opts.get("seed", 2016))
    w, d, h = 7.6, 6.6, 3.8
    _ro_shell(coll, "rw", w, d, h, toon("#7E7F7C", pattern="concrete", scale=0.5, rough=0.22, contrast=0.2, name="rw_floor"),
              toon("#C4C8C5", pattern="tiles", scale=2.2, rough=0.3, name="rw_tile"), toon("#5A5C5C", name="rw_ceil"))
    steel = toon("#A9ADB2", metallic=0.85, rough=0.3, name="rw_steel")
    dark = toon("#2A2C2E", metallic=0.4, rough=0.5, name="rw_dark")
    by = d / 2 - 0.65
    for k in range(4):  # drum washers
        x = -2.85 + k * 1.25
        box(f"wm{k}", (1.12, 1.0, 1.75), (x, by, 0.95), None, mat=steel, bevel=0.03, outline=0.004, coll=coll)
        torus(f"wmr{k}", 0.36, 0.05, (x, by - 0.52, 0.95), None, mat=dark, rot=(math.pi / 2, 0, 0), outline=0.003, coll=coll)
        cylinder(f"wmg{k}", 0.34, 0.03, (x, by - 0.52, 0.95), None, mat=toon("#141B26", rough=0.06, name="rw_glass"), rot=(math.pi / 2, 0, 0), outline=0, coll=coll)
        for j in range(5):
            sphere(f"wmd{k}{j}", 0.13, (x + rnd.uniform(-0.18, 0.18), by - 0.53, 0.8 + rnd.uniform(-0.08, 0.1)), (1, 0.12, 0.6), None, mat=toon(rnd.choice(["#1B2230", "#15161A", "#2C3038"]), pattern="denim", name=f"rw_wet{j % 3}"), outline=0, coll=coll, segs=10)
        box(f"wmh{k}", (0.05, 0.06, 0.2), (x + 0.42, by - 0.55, 0.95), None, mat=dark, bevel=0.01, outline=0.002, coll=coll)
        box(f"wmp{k}", (0.9, 0.03, 0.2), (x, by - 0.51, 1.65), "#3A3D40", bevel=0.005, outline=0.002, coll=coll)
        for j, c in enumerate(("#3BD17A", "#FFB02E", "#E8463A")):
            sphere(f"wml{k}{j}", 0.02, (x - 0.3 + j * 0.09, by - 0.535, 1.65), (1, 0.5, 1), None, mat=toon(c, emission=3.0, name=f"rw_led{j}"), outline=0, coll=coll, segs=8)
        cylinder(f"wmgauge{k}", 0.055, 0.02, (x + 0.25, by - 0.535, 1.65), "#F2F1EA", rot=(math.pi / 2, 0, 0), outline=0.002, coll=coll)
        _seg(coll, f"wmn{k}", (x + 0.25, by - 0.55, 1.65), (x + 0.28, by - 0.55, 1.69), 0.004, toon("#C0281E", name="rw_needle"))
        cylinder(f"wmpipe{k}", 0.05, h - 1.8, (x - 0.35, by + 0.2, (h + 1.8) / 2), None, mat=steel, outline=0.002, coll=coll)
        for j in range(2):
            torus(f"valve{k}{j}", 0.08, 0.012, (x - 0.35, by + 0.13, 2.2 + j * 0.5), "#B2281F", rot=(math.pi / 2, 0, 0), outline=0, coll=coll, major_seg=14, minor_seg=5)
    for z, r in ((3.35, 0.09), (3.1, 0.05)):
        cylinder(f"main{z}", r, w, (0, by + 0.2, z), None, mat=steel, rot=(0, math.pi / 2, 0), outline=0.002, coll=coll)
        for k in range(7):
            torus(f"flange{z}{k}", r + 0.015, 0.012, (-3.2 + k * 1.05, by + 0.2, z), None, mat=dark, rot=(0, math.pi / 2, 0), outline=0, coll=coll, major_seg=16, minor_seg=5)
    # the foil heat press (right), jaws open over a pair, foil on rolls
    px, py = 2.35, 0.75
    box("pr_base", (1.2, 0.9, 0.75), (px, py, 0.38), None, mat=dark, bevel=0.02, outline=0.004, coll=coll)
    box("pr_bed", (1.15, 0.85, 0.06), (px, py, 0.79), "#D9D3C4", bevel=0.01, outline=0.003, coll=coll)
    box("pr_col", (0.16, 0.2, 1.1), (px, py + 0.45, 1.3), None, mat=steel, bevel=0.01, outline=0.003, coll=coll)
    box("pr_head", (1.15, 0.85, 0.12), (px, py + 0.12, 1.55), None, mat=steel, bevel=0.02, outline=0.004, coll=coll, rot=(0.45, 0, 0))
    plane("pr_glow", 1.0, 0.7, (px, py + 0.09, 1.485), (math.pi + 0.45, 0, 0), mat=toon("#FF6A2A", emission=1.6, name="rw_hot"), coll=coll)
    _ro_card(coll, "pr_jeans", "waxed", 0.95, (px - 0.45, py, 0.85), (-math.pi / 2, 0, -math.pi / 2))
    foil = toon("#DDE4EA", metallic=0.6, rough=0.08, name="rw_foil")
    for k in range(3):
        cylinder(f"foil{k}", 0.09 - k * 0.012, 1.0, (px, py - 0.55 - k * 0.0, 0.28 + k * 0.2), None, mat=foil, rot=(0, math.pi / 2, 0), outline=0.002, coll=coll)
    box("foil_sheet", (0.9, 0.35, 0.004), (px, py - 0.3, 0.835), None, mat=_glass_mat(), bevel=0, outline=0.001, coll=coll)
    for k, c in enumerate(("#3BD17A", "#E8463A")):
        cylinder(f"pbtn{k}", 0.035, 0.03, (px - 0.35 + k * 0.12, py - 0.46, 0.62), None, mat=toon(c, emission=1.4, name=f"rw_btn{k}"), rot=(math.pi / 2, 0, 0), outline=0.002, coll=coll)
    for k in range(7):  # steam
        sphere(f"steam{k}", 0.1 + k * 0.025, (px - 0.3 + rnd.uniform(-0.1, 0.6), py + rnd.uniform(-0.2, 0.2), 1.75 + k * 0.17), (1, 1, 0.8), None, mat=_glass_mat(), outline=0, coll=coll)
    # overhead chain carrying jeans; the real pairs near centre
    cy = 0.7
    box("rail", (5.0, 0.06, 0.08), (-1.2, cy, 2.75), "#D9A21E", bevel=0.005, outline=0.002, coll=coll)
    for k in range(5):
        _seg(coll, f"rdrop{k}", (-3.4 + k * 1.1, cy, h), (-3.4 + k * 1.1, cy, 2.78), 0.012, dark)
    cws = {}
    for k, (x, pair) in enumerate(((-2.9, "double"), (-2.1, "flare"), (-1.2, "grey"), (0.55, "waxed"))):
        cws[pair] = _ro_card(coll, f"ch_{pair}", pair, 1.25, (x, cy, 1.25), (0, 0, 0))
        for sx in (-0.2, 0.2):
            _seg(coll, f"hk{k}{sx}", (x, cy, 2.72), (x + sx, cy, 2.48), 0.008, steel)
    # carts, forms, buckets, hose, drain, boots, workers
    for k, (x, y) in enumerate(((-2.7, -0.7), (3.0, -1.0))):
        box(f"cart{k}", (0.8, 0.55, 0.5), (x, y, 0.42), None, mat=toon("#3A6A8A", rough=0.5, name="rw_cart"), bevel=0.04, outline=0.004, coll=coll)
        for j in range(7):
            sphere(f"cartj{k}{j}", 0.17, (x + rnd.uniform(-0.25, 0.25), y + rnd.uniform(-0.14, 0.14), 0.7 + rnd.uniform(0, 0.12)), (1.2, 0.8, 0.45), None, mat=toon(rnd.choice(["#15161A", "#1F2633", "#2E3138"]), pattern="denim", name=f"rw_heap{j % 3}"), outline=0.002, coll=coll, segs=12)
        for sx in (-0.3, 0.3):
            for sy in (-0.2, 0.2):
                sphere(f"cw{k}{sx}{sy}", 0.05, (x + sx, y + sy, 0.08), (0.5, 1, 1), "#141414", outline=0, coll=coll, segs=10)
    for k in range(3):
        cylinder(f"drum{k}", 0.2, 0.55, (-3.35, 0.4 + k * 0.45, 0.28), None, mat=toon(["#2A4A8A", "#2A4A8A", "#8A8D90"][k], rough=0.4, name=f"rw_drum{k}"), outline=0.003, coll=coll)
    for k in range(3):
        torus(f"hose{k}", 0.2 - k * 0.03, 0.022, (0.9, 2.2 - 0.4, 0.03 + k * 0.035), "#C9541E", outline=0.002, coll=coll, major_seg=24, minor_seg=6)
    box("drain", (1.8, 0.16, 0.008), (0, -0.1, 0.006), None, mat=dark, bevel=0, outline=0, coll=coll)
    for k in range(18):
        box(f"grate{k}", (0.02, 0.14, 0.012), (-0.85 + k * 0.1, -0.1, 0.008), None, mat=steel, bevel=0, outline=0, coll=coll)
    for k in range(6):
        sphere(f"puddle{k}", 0.3, (rnd.uniform(-2.2, 2.2), rnd.uniform(-1.6, 1.4), 0.002), (rnd.uniform(0.7, 1.5), 0.7, 0.008), None, mat=toon("#5E6468", rough=0.03, name="rw_puddle"), outline=0, coll=coll)
    a = person(coll, "washer", -2.0, 1.55, yaw=165, seed=21, top="#2B4A6A")
    b = person(coll, "presser", 3.2, 0.75, yaw=-90, seed=33, top="#2B4A6A")
    for nm, r in (("washer", a), ("presser", b)):
        ap = box(f"{nm}_apron", (0.24, 0.02, 0.7), (0, -0.16, 1.05), "#3A3C3E", bevel=0.01, outline=0.002, coll=coll); ap.parent = r
    for k in range(3):  # strip lights
        box(f"tube{k}", (1.6, 0.08, 0.05), (-2.2 + k * 2.2, 0.2, h - 0.12), None, mat=toon("#F2F8F6", emission=4.0, name="rw_tube"), bevel=0.01, outline=0, coll=coll)
        area_light(f"tubel{k}", (-2.2 + k * 2.2, 0.0, h - 0.2), energy=75, size=1.6, color="#EAF6F2", rot=(0, 0, 0))
    lights(sky="#B8C2C2", ambient=0.22, sun_color="#FFFFFF", sun_energy=0.15, sun_angle=(60, 0, 20), fill=False)
    area_light("front_soft", (0.3, -4.0, 2.2), energy=230, size=3.5, color="#F6FBFF", rot=(math.radians(70), 0, 0))
    _spot(coll, "cardspot", (0.4, -1.8, 3.2), (0.55, cy, 1.9), energy=230, size_deg=40, blend=0.6)
    return {"marks": {"center": (-0.3, -0.6, 0), "press": (1.2, -0.25, -12), "washers": (-1.6, 0.0, 8), "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.8, 0), "entrance": (0, -3.4, 0)},
            "surfaces": {"pocket": (0.55 + cws["waxed"] * 0.2, cy - 0.05, 2.08), "press": (px, py, 0.85), "floor": (0.3, -0.5, 0)},
            "seats": {}, "props": {}, "camera": {"wide": (0.2, -4.5, 1.7), "target": (0, 1.2, 1.3)}}


def _plinth_model(coll, name, x, y, yaw, seed, look, hair):
    """A look from the FW13 'Plinth' men's runway photos: long boxy coat or leather, black roll neck, black
    gloves, slim black trousers and heavy strapped boots; some with a huge cloud of teased hair."""
    cols = {"black": "#17181A", "leather": "#1B1C1E", "cream": "#E4DDCA", "white": "#EFEEE9", "grey": "#A79E92", "open": "#1A1B1D"}
    root = person(coll, name, x, y, yaw=yaw, seed=seed, top="#101011")
    hip = 0.84
    leg = toon("#17181B", pattern="leather", rough=0.35, name="rq_trouser")
    for o in list(root.children):
        if "_leg" in o.name:
            o.data.materials.clear(); o.data.materials.append(leg)
        if "_shoe" in o.name or (hair and o.name.endswith("_hair")):
            o.hide_render = o.hide_viewport = True
        if "_arm" in o.name:
            o.data.materials.clear()
            o.data.materials.append(toon(cols[look], pattern="leather" if look == "leather" else "canvas", rough=0.35 if look == "leather" else 0.85, name=f"rq_coat_{look}"))
    cm = toon(cols[look], pattern="leather" if look == "leather" else "canvas", rough=0.35 if look == "leather" else 0.85, name=f"rq_coat_{look}")
    ps = [cylinder(f"{name}_coat", 0.225, 0.78, (0, 0, hip + 0.18), None, mat=cm, outline=0.005, coll=coll, r2=0.155),
          sphere(f"{name}_shoulder", 0.18, (0, 0, hip + 0.55), (1.15, 0.8, 0.5), None, mat=cm, outline=0.004, coll=coll),
          cylinder(f"{name}_neck", 0.085, 0.1, (0, 0, hip + 0.63), "#0D0D0E", outline=0.003, coll=coll),
          box(f"{name}_front", (0.008, 0.012, 0.7), (0.02, -0.2, hip + 0.18), "#0B0B0C" if look not in ("cream", "white") else "#B9B2A0", bevel=0, outline=0, coll=coll, rot=(-0.09, 0, 0))]
    if look == "open":
        ps.append(box(f"{name}_shirt", (0.12, 0.02, 0.72), (-0.02, -0.2, hip + 0.16), "#EFEEE9", bevel=0.01, outline=0.002, coll=coll, rot=(-0.09, 0.12, 0)))
    if look in ("leather", "white"):
        ps.append(cylinder(f"{name}_belt", 0.2, 0.06, (0, 0, hip + 0.24), None, mat=cm, outline=0.004, coll=coll, r2=0.195))
    for sx in (1, -1):
        ps.append(sphere(f"{name}_glove{sx}", 0.055, (sx * 0.235, 0, hip + 0.04), (0.8, 0.8, 1.3), "#0A0A0B", outline=0.003, coll=coll))
        for i in range(4):
            ps.append(torus(f"{name}_ruck{sx}{i}", 0.06, 0.01, (sx * 0.085, 0, 0.34 + i * 0.05), None, mat=leg, outline=0, coll=coll, major_seg=14, minor_seg=5, rot=(0.12 * (-1) ** i, 0, 0)))
        ps.append(_ro_boot(coll, f"{name}_boot{sx}", sx * 0.085, -0.05 + sx * 0.07, col="#0C0C0D"))
    if hair:
        hm = toon(hair, pattern="fleece", scale=3.0, rough=1.0, contrast=0.4, name=f"rq_hair_{hair}")
        hr = random.Random(seed)
        c0 = Vector((0, 0.03, hip + 0.75))
        # soft teased mass: crown, sides and back, widening toward the shoulders
        for i in range(46):
            a, b = hr.uniform(-0.35, math.pi + 0.35), hr.uniform(-0.9, 1.45)
            wide = 1.0 + max(0.0, -b) * 0.35
            q = c0 + Vector((math.cos(a) * math.cos(b) * 0.13 * wide, abs(math.sin(a)) * math.cos(b) * 0.09, math.sin(b) * 0.13))
            ps.append(sphere(f"{name}_mass{i}", hr.uniform(0.055, 0.08), tuple(q), (1, 1, 1), None, mat=hm, outline=0, coll=coll, segs=12))
        for i in range(420):  # flyaway frizz, hair-thin and kinked, over the mass
            a, b = hr.uniform(-0.4, math.pi + 0.4), hr.uniform(-1.0, 1.5)
            u = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b) * 0.8, math.sin(b)))
            p0 = c0 + u * hr.uniform(0.15, 0.19)
            p1 = p0 + u * 0.035 + Vector((hr.uniform(-0.03, 0.03), hr.uniform(-0.03, 0.03), hr.uniform(-0.03, 0.02)))
            p2 = p1 + u * 0.02 + Vector((hr.uniform(-0.035, 0.035), hr.uniform(-0.03, 0.03), hr.uniform(-0.045, 0.01)))
            ps.append(_seg(coll, f"{name}_fr{i}", p0, p1, 0.0035, hm))
            ps.append(_seg(coll, f"{name}_fs{i}", p1, p2, 0.0025, hm))
    if look == "black":  # this model gets a close-up: a simple face
        for sx in (1, -1):
            ps.append(sphere(f"{name}_eye{sx}", 0.013, (sx * 0.042, -0.112, hip + 0.76), (0.8, 0.5, 1.3), "#141416", outline=0, coll=coll, segs=10))
            ps.append(box(f"{name}_brow{sx}", (0.042, 0.01, 0.009), (sx * 0.044, -0.112, hip + 0.795), "#6A4A2A", bevel=0.003, outline=0, coll=coll))
        ps.append(sphere(f"{name}_nose", 0.013, (0, -0.128, hip + 0.728), (0.8, 0.8, 1.2), "#D9A987", outline=0, coll=coll, segs=10))
        ps.append(box(f"{name}_mouth", (0.036, 0.01, 0.007), (0, -0.112, hip + 0.69), "#8A4A44", bevel=0.003, outline=0, coll=coll))
    for o in ps:
        o.parent = root
    return root


def ro_plinth(coll, opts):
    """Rick Owens men's FW13 'Plinth' (Paris, January 2013), rebuilt from the firstVIEW photos: a wide pale
    floor covered in long dark streaks, washed blue near the camera and white where the models walk; a bare
    beige back wall glowing pink, with one long white strip light running its whole width, a tall white
    column and a recessed grey door; the audience packed in dark raked rows hard against both sides; models
    in long black, cream and white coats, leather, black gloves, slim black trousers, strapped boots and
    huge teased hair. Marks host, runway_start, runway_mid, runway_end."""
    rnd = random.Random(opts.get("seed", 2013))
    W, D, H = 18.0, 24.0, 8.0
    by = 8.0
    plane("floor", W, D, (0, by - D / 2, 0), mat=toon("#B9BCC0", pattern="concrete", scale=0.5, rough=0.45, contrast=0.2, name="rq_floor"), coll=coll)
    for k in range(230):  # scraped streaks running across the floor
        ln = rnd.uniform(0.2, 1.5)
        box(f"streak{k}", (ln, rnd.uniform(0.008, 0.035), 0.002), (rnd.uniform(-3.0, 3.0), rnd.uniform(-9.0, 7.6), 0.002), None,
            mat=toon(rnd.choice(["#8E9196", "#9EA1A6", "#7A7D83", "#CDD0D3"]), rough=0.6, name=f"rq_st{k % 4}"), bevel=0, outline=0, coll=coll, rot=(0, 0, rnd.uniform(-0.06, 0.06)))
    black = toon("#060607", rough=0.95, name="rq_black")
    plane("back_dark", W, H, (0, by + 0.05, H / 2), (math.pi / 2, 0, 0), mat=black, coll=coll)
    plane("back_wall", W, 3.6, (0, by, 1.8), (math.pi / 2, 0, 0), mat=toon("#B39C8C", pattern="plaster", rough=0.9, contrast=0.12, name="rq_wall"), coll=coll)
    box("wall_ledge", (W, 0.12, 0.1), (0, by - 0.06, 0.05), "#D9D2C8", bevel=0.005, outline=0.001, coll=coll)
    for k in range(9):
        box(f"wall_joint{k}", (0.012, 0.006, 3.5), (-7.2 + k * 1.8, by - 0.006, 1.8), "#8E7A6D", bevel=0, outline=0, coll=coll)
    box("wall_panel", (1.8, 0.02, 0.4), (-0.6, by - 0.012, 3.0), "#9E897B", bevel=0, outline=0.002, coll=coll)
    box("white_column", (0.6, 0.35, 1.9), (2.1, by - 0.2, 0.95), "#E9E6E1", bevel=0.01, outline=0.003, coll=coll)
    box("grey_door", (1.3, 0.05, 1.75), (3.15, by - 0.03, 0.875), "#77716B", bevel=0.005, outline=0.003, coll=coll)
    box("door_bar", (0.9, 0.04, 0.04), (3.15, by - 0.07, 0.95), "#A9A49C", bevel=0.005, outline=0, coll=coll)
    box("strip", (15.0, 0.14, 0.2), (0, by - 0.5, 3.85), None, mat=toon("#FFFFFF", emission=7.0, name="rq_strip"), bevel=0.01, outline=0, coll=coll)
    box("strip_house", (15.2, 0.2, 0.08), (0, by - 0.45, 4.0), "#141416", bevel=0, outline=0, coll=coll)
    for sx in (1, -1):
        plane(f"side{sx}", D, H, (sx * W / 2, by - D / 2, H / 2), (math.pi / 2, 0, -sx * math.pi / 2), mat=black, coll=coll)
    plane("ceiling", W, D, (0, by - D / 2, H), (math.pi, 0, 0), mat=black, coll=coll)
    for k in range(4):  # lighting truss with lamps
        y = -5 + k * 3.4
        for z in (6.0, 6.35):
            cylinder(f"truss{k}{z}", 0.03, 9.0, (0, y, z), "#2E3034", rot=(0, math.pi / 2, 0), outline=0, coll=coll)
        for j in range(6):
            cylinder(f"lamp{k}{j}", 0.12, 0.26, (-3.4 + j * 1.36, y, 5.8), "#17181A", rot=(0.4, 0, 0), outline=0, coll=coll)
            cylinder(f"lens{k}{j}", 0.1, 0.02, (-3.4 + j * 1.36, y - 0.05, 5.66), None, mat=toon("#DDEBFF", emission=3.0, name="rq_lens"), rot=(0.4, 0, 0), outline=0, coll=coll)
    # raked dark audience both sides, phones and notebooks here and there
    n = 0
    for sx in (1, -1):
        for r in range(4):
            box(f"tier{sx}{r}", (0.75, 11.0, 0.3 * r + 0.02), (sx * (3.05 + r * 0.72), 1.2, 0.15 * r), None, mat=black, bevel=0, outline=0, coll=coll)
            for k in range(15):
                y = -4.1 + k * 0.72 + rnd.uniform(-0.1, 0.1)
                p = person(coll, f"aud{n}", sx * (3.05 + r * 0.72), y, yaw=-sx * 90 + rnd.uniform(-14, 14), seated=True, seed=1300 + n,
                           top=rnd.choice(["#141416", "#1C1D21", "#24252A", "#101012", "#2C2622", "#1A2030", "#3A2A20"]), prop="phone_up" if n % 11 == 4 else None)
                p.location.z = 0.3 * r
                if n % 6 == 0:
                    hat = cylinder(f"aud{n}_cap", 0.135, 0.08, (0, 0, 1.31), rnd.choice(["#0E0E10", "#D8642A", "#3A3C42"]), outline=0.002, coll=coll); hat.parent = p
                if r == 0 and n % 4 == 1:
                    nb = box(f"aud{n}_notes", (0.16, 0.2, 0.015), (0, -0.28, 0.58), "#EDEAE0", bevel=0, outline=0.001, coll=coll); nb.parent = p
                n += 1
    looks = [(-1.1, 0.1, 4, "black", "#C98A4A"), (1.25, 1.5, -6, "cream", None), (-1.35, 3.0, 5, "open", "#D9B47A"), (0.95, 4.5, -4, "leather", None),
             (-0.8, 6.0, 3, "white", None), (1.6, 6.6, -80, "grey", "#B9824A")]
    for k, (x, y, yaw, lk, hr) in enumerate(looks):
        _plinth_model(coll, f"plm{k}", x, y, yaw, 40 + k, lk, hr)
    lights(sky="#20242E", ambient=0.12, sun_color="#FFFFFF", sun_energy=0.0, sun_angle=(60, 0, 30), fill=False)
    area_light("strip_l", (0, by - 0.9, 3.8), energy=260, size=8.0, color="#FFF6EE", rot=(math.radians(20), 0, 0))
    area_light("pink", (-1.0, by - 1.4, 0.8), energy=55, size=4.0, color="#FF8A78", rot=(math.radians(100), 0, 0))
    area_light("blue_floor", (0, -3.6, 5.4), energy=620, size=5.0, color="#3E8CFF", rot=(0, 0, 0))
    for k, y in enumerate((-1.0, 1.6, 4.2)):
        _spot(coll, f"walk{k}", (0.8 * (-1) ** k, y - 3.2, 5.6), (0, y, 0.6), energy=640, color=(1.0, 0.98, 0.95), size_deg=46, blend=0.6)
    area_light("front_soft", (0.4, -5.2, 2.2), energy=210, size=3.0, color="#F4F6FF", rot=(math.radians(74), 0, 0))
    return {"marks": {"host": (0.3, -1.2, 0), "center": (0, -1.2, 0), "runway_start": (0, 6.4, 0), "runway_mid": (0.2, 1.6, 0), "runway_end": (0, -2.4, 0), "left": (-0.9, -1.2, 10),
                      "right": (0.9, -1.2, -10), "front": (0, -2.4, 0), "back": (0, 5.0, 0), "entrance": (0, 6.4, 0), "exit": (0, 6.4, 180)},
            "surfaces": {"model": (-1.1, 0.1, 0.85), "floor": (0, -1.2, 0)}, "seats": {}, "props": {}, "camera": {"wide": (0.3, -6.2, 1.9), "target": (0, 3.0, 1.2)}}


def ro_archive(coll, opts):
    """A dark Rick Owens archive: black plaster and raw concrete, the four real Aircut pairs hung along the
    back under their own spots (waxed, double layer with its front open, faded grey, flared with the panel
    folded down), a steel rail of leather bikers and long coats, strapped boots on concrete blocks, a
    concrete table with a pair laid out under a magnifier lamp with loose zips and pulls, black garment
    boxes, folded denim, antlers, a mirror, a plywood bench. rack 'jeans_hero' adds a low hard light."""
    rnd = random.Random(opts.get("seed", 2008))
    w, d, h = 7.4, 6.6, 3.5
    _ro_shell(coll, "ra", w, d, h, toon("#6A6764", pattern="concrete", scale=0.5, rough=0.4, contrast=0.26, name="ra_floor"),
              toon("#5C5A57", pattern="concrete", scale=0.6, rough=0.9, contrast=0.2, name="ra_wall"), toon("#161617", name="ra_ceil"))
    _ro_formwork(coll, w, d, h, "#454341")
    steel = toon("#8A8D92", metallic=0.9, rough=0.35, name="ra_steel")
    black = toon("#111112", rough=0.5, name="ra_black")
    conc = toon("#7C7A76", pattern="concrete", scale=1.2, rough=0.9, contrast=0.22, name="ra_block")
    ry = d / 2 - 0.55
    cylinder("rail", 0.018, 4.6, (0, ry, 2.42), None, mat=steel, rot=(0, math.pi / 2, 0), outline=0, coll=coll)
    for x in (-2.25, 0, 2.25):
        _seg(coll, f"raild{x}", (x, ry, h), (x, ry, 2.42), 0.012, steel)
    cw = {}
    box("tracklight", (5.4, 0.05, 0.05), (0, ry - 1.5, h - 0.04), None, mat=black, bevel=0, outline=0, coll=coll)
    for k, pair in enumerate(("grey", "double", "waxed", "flare")):
        x = -1.65 + k * 1.1
        cw[pair] = _ro_card(coll, f"rail_{pair}", pair, 1.35, (x, ry - 0.03, 0.98), (0, 0, 0))
        torus(f"rh{k}", 0.03, 0.005, (x, ry, 2.44), None, mat=steel, rot=(0, math.pi / 2, 0), outline=0, coll=coll, major_seg=12, minor_seg=4)
        box(f"rhb{k}", (cw[pair] * 0.8, 0.02, 0.025), (x, ry, 2.36), None, mat=black, bevel=0.004, outline=0.001, coll=coll)
        box(f"slab{k}", (0.7, 0.5, 0.14), (x, ry - 0.05, 0.07), None, mat=conc, bevel=0.01, outline=0.003, coll=coll)
        _ro_boot(coll, f"rb{k}a", x - 0.1, ry - 0.1, 0.14, yaw=6, straps=k % 2 == 1)
        _ro_boot(coll, f"rb{k}b", x + 0.1, ry - 0.1, 0.14, yaw=-6, straps=k % 2 == 1)
        cylinder(f"can{k}", 0.045, 0.14, (x, ry - 1.5, h - 0.14), None, mat=black, rot=(0.6, 0, 0), outline=0, coll=coll)
        _spot(coll, f"cs{k}", (x, ry - 1.42, h - 0.36), (x, ry, 1.55), energy=270, color=(1.0, 0.95, 0.88), size_deg=40, blend=0.5)
    # rail of bikers and coats (left wall)
    lx = -w / 2 + 0.4
    cylinder("lrail", 0.016, 3.0, (lx, 0.7, 1.95), None, mat=steel, rot=(math.pi / 2, 0, 0), outline=0, coll=coll)
    for sy in (-0.8, 2.2):
        cylinder(f"lpost{sy}", 0.016, 1.95, (lx, sy, 0.975), None, mat=steel, outline=0, coll=coll)
    for k in range(9):
        _ro_jacket(coll, f"lj{k}", lx, -0.6 + k * 0.32, 1.94, rnd.choice(["#121213", "#2A2624", "#5A564F", "#1C1B1A"]), rnd, yaw=90 + rnd.uniform(-10, 10))
        if k % 3 == 1:
            box(f"lc{k}", (0.12, 0.38, 0.75), (lx, -0.6 + k * 0.32, 0.88), None, mat=toon("#1B1A19", pattern="canvas", name="ra_coat"), bevel=0.04, outline=0.002, coll=coll)
    # concrete table: a pair laid out, magnifier lamp, loose zips, thread, gloves
    tx, ty = 2.45, 0.45
    box("tt", (2.1, 0.85, 0.1), (tx - 0.25, ty, 0.83), None, mat=conc, bevel=0.01, outline=0.004, coll=coll)
    for sx in (-1.15, 0.6):
        box(f"tl{sx}", (0.14, 0.75, 0.78), (tx + sx, ty, 0.39), None, mat=conc, bevel=0.01, outline=0.003, coll=coll)
    _ro_card(coll, "table_pair", "double", 1.15, (tx - 1.2, ty, 0.915), (-math.pi / 2, 0, -math.pi / 2))
    _seg(coll, "mg1", (tx + 0.7, ty + 0.3, 0.88), (tx + 0.55, ty + 0.2, 1.4), 0.012, black)
    _seg(coll, "mg2", (tx + 0.55, ty + 0.2, 1.4), (tx + 0.4, ty, 1.3), 0.012, black)
    torus("mgr", 0.1, 0.016, (tx + 0.33, ty - 0.03, 1.28), None, mat=black, outline=0.002, coll=coll)
    cylinder("mgl", 0.095, 0.01, (tx + 0.33, ty - 0.03, 1.28), None, mat=_glass_mat(), outline=0, coll=coll)
    for k in range(3):
        for i in range(12):
            a = i / 11 * 1.2
            box(f"lz{k}{i}", (0.014, 0.008, 0.006), (tx - 0.6 + k * 0.16 + 0.2 * math.sin(a), ty - 0.36 + 0.1 * (1 - math.cos(a)), 0.886), None, mat=steel, bevel=0, outline=0, coll=coll, rot=(0, 0, a))
    # black boxes, folded denim, antlers, mirror, bench, books
    for i in range(4):
        for j in range(5):
            box(f"bx{i}{j}", (0.42, 0.5, 0.2), (w / 2 - 0.25, -2.6 + i * 0.54, 0.11 + j * 0.21), None, mat=black, bevel=0.006, outline=0.003, coll=coll)
            box(f"bxl{i}{j}", (0.004, 0.14, 0.06), (w / 2 - 0.465, -2.6 + i * 0.54, 0.11 + j * 0.21), "#B9B5AC", bevel=0, outline=0, coll=coll)
    for z in (1.5, 1.9):
        box(f"sh{z}", (0.4, 2.2, 0.04), (w / 2 - 0.22, 1.9, z), None, mat=black, bevel=0.003, outline=0.002, coll=coll)
        for k in range(5):
            for j in range(rnd.randint(2, 4)):
                box(f"fd{z}{k}{j}", (0.32, 0.36, 0.05), (w / 2 - 0.23, 1.05 + k * 0.42, z + 0.05 + j * 0.055), None, mat=toon(rnd.choice(["#16171A", "#2A2C30", "#4A4843", "#202633"]), pattern="denim", scale=3.0, name=f"ra_fd{(k + j) % 4}"), bevel=0.018, outline=0.002, coll=coll)
    bone = toon("#CFC2A8", rough=0.6, name="ra_bone")
    for sx in (1, -1):
        pts = [(0, 0), (0.18, 0.2), (0.24, 0.48), (0.16, 0.7)]
        for i in range(3):
            _seg(coll, f"an{sx}{i}", (lx - 0.3 + 0.02, -1.9 + sx * pts[i][0], 1.7 + pts[i][1]), (lx - 0.28, -1.9 + sx * pts[i + 1][0], 1.7 + pts[i + 1][1]), 0.018, bone)
            _seg(coll, f"at{sx}{i}", (lx - 0.28, -1.9 + sx * pts[i + 1][0], 1.7 + pts[i + 1][1]), (lx - 0.16, -1.9 + sx * (pts[i + 1][0] + 0.12), 1.7 + pts[i + 1][1] + 0.13), 0.012, bone)
    box("mir", (0.7, 0.04, 1.9), (-2.95, d / 2 - 0.1, 1.0), None, mat=toon("#A9B2B8", metallic=1.0, rough=0.04, name="ra_mirror"), bevel=0, outline=0.004, coll=coll, rot=(-0.06, 0, 0))
    box("bench", (1.5, 0.45, 0.4), (-2.2, -1.9, 0.2), None, mat=toon("#1A1918", pattern="wood", scale=2.0, rough=0.6, name="ra_ply"), bevel=0.01, outline=0.004, coll=coll)
    for k in range(5):
        box(f"bk{k}", (0.3, 0.22, 0.04), (-2.6, -1.9, 0.42 + k * 0.041), rnd.choice(["#0E0E0F", "#CFCBC1", "#5A5751"]), bevel=0.003, outline=0.001, coll=coll, rot=(0, 0, rnd.uniform(-0.25, 0.25)))
    lights(sky="#7A7C82", ambient=0.42, sun_color="#FFFFFF", sun_energy=0.1, sun_angle=(60, 0, 30), fill=False)
    area_light("front_soft", (0.3, -4.0, 2.2), energy=420, size=3.5, color="#FFF2E2", rot=(math.radians(70), 0, 0))
    _spot(coll, "table_spot", (tx - 0.3, ty - 1.0, h - 0.2), (tx, ty, 0.9), energy=320, color=(1.0, 0.94, 0.85), size_deg=40, blend=0.5)
    if opts.get("rack") == "jeans_hero":
        _spot(coll, "hero_low", (-0.6, -2.2, 1.4), (0.0, -0.5, 0.35), energy=190, color=(1.0, 0.97, 0.92), size_deg=36, blend=0.5)
    return {"marks": {"center": (0, -0.5, 0), "rail": (0.0, 1.1, 0), "table": (2.2, 1.35, 0), "left": (-0.9, -0.8, 10), "right": (0.9, -0.8, -10), "front": (0, -1.7, 0), "entrance": (0, -3.4, 0)},
            "surfaces": {"double": (-0.55, ry - 0.08, 1.85), "table": (tx, ty, 0.89), "floor": (0.3, -0.5, 0)},
            "seats": {"bench": (-1.9, -1.9, 0)}, "props": {}, "camera": {"wide": (0.2, -4.5, 1.7), "target": (0, 1.2, 1.3)}}


def _gat_set(name):
    """The GAT and Arts and Crafts videos' sets live in gat_sets.py and ac_sets.py (loaded on first use, because it borrows helpers from here)."""
    def fn(coll, opts):
        import importlib
        return getattr(importlib.import_module("ac_sets" if name.startswith("ac_") else "bs_sets" if name.startswith("bs_") else "dk_sets" if name.startswith("dk_") else "va_sets" if name.startswith("va_") else "rm_sets" if name.startswith("rm_") else "gb_sets" if name.startswith("gb_") else "ar_sets" if name.startswith("ar_") else "cdg_sets" if name.startswith("cdg_") else "gat_sets"), name)(coll, opts)
    return fn


BUILD = {
    "bedroom": bedroom, "living_room": living_room, "doorstep": doorstep, "street": street,
    "warehouse": warehouse, "qc_station": lambda c, o: warehouse(c, o, qc=True), "store": store,
    "cafe": cafe, "office": office, "studio": studio, "runway": runway, "gig": gig, "boutique": boutique, "wild": wild,
    "archive_store": archive_store, "dark_runway": dark_runway,
    "scab_hall": scab_hall, "stuffed_runway": stuffed_runway, "ura_harajuku": ura_harajuku, "atelier": atelier,
    "dior_ss06": dior_ss06, "ds_backstage": ds_backstage, "ds_pub_gig": ds_pub_gig, "ds_photo_studio": ds_photo_studio, "ds_paris_night": ds_paris_night,
    "ch_ss03": ch_ss03, "ch_paint_shop": ch_paint_shop, "ch_record_store": ch_record_store, "ch_metro": ch_metro, "ch_archive_shop": ch_archive_shop,
    "bg_garden": bg_garden, "uc_embroidery": uc_embroidery, "uc_guru_runway": uc_guru_runway, "uc_tokyo_shop": uc_tokyo_shop,
    "mm_atelier": mm_atelier, "mm_archive": mm_archive, "mm_ss26": mm_ss26,
    "ro_paris": ro_paris, "ro_la": ro_la, "ro_wash": ro_wash, "ro_plinth": ro_plinth, "ro_archive": ro_archive,
    **{n: _gat_set(n) for n in ("bs_backstage", "bs_jungle", "bs_store", "bs_snow", "bs_surplus", "dk_house", "dk_soles", "dk_station", "dk_silver", "dk_terrace", "gt_gym", "gt_shop", "gt_studio", "gt_show", "gt_italy", "ac_school", "ac_show", "ac_workroom", "ac_newyork", "ac_shop", "cdg_skate", "cdg_paper", "cdg_met", "cdg_bedroom", "cdg_sneaker", "ar_tunnel", "ar_paris", "ar_newyork", "ar_court", "ar_locker", "gb_gym", "gb_workshop", "gb_show", "gb_store", "gb_palais", "rm_club", "rm_bowery", "rm_votivo", "rm_la", "rm_lido", "va_pool", "va_anaheim", "va_studio", "va_tunnel", "va_shoes")},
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
