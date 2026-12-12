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

import bpy

import props as P
from common import box, cylinder, image_mat, plane, sphere, toon
from look import area_light, lights, TIME_OF_DAY

SETS = ["bedroom", "living_room", "doorstep", "street", "warehouse", "qc_station", "store", "cafe", "office", "studio"]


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
    if opts.get("logo"):
        pr["sign"] = _place(P.logo_sign("shop_sign", opts["logo"], 1.6, 0.42, coll=coll, glow=True), 0, 1.9, 2.75)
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
    if opts.get("logo"):
        pr["sign"] = _place(P.logo_sign("store_logo", opts["logo"], 1.4, 0.5, coll=coll), 0.4, d / 2 - 0.02, 2.2)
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
    color = opts.get("color", "#FF8A4C")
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
        sphere(f"blob{i}", rnd.uniform(0.08, 0.25), (rnd.uniform(-3, 3), rnd.uniform(2, 5), rnd.uniform(0.5, 3.5)), (1, 1, 1), rnd.choice(["#FFD23F", "#F4F1EA", "#2B3A67", "#E2552B"]), outline=0.006, coll=coll)
    pr = {}
    if opts.get("logo"):
        pr["sign"] = _place(P.logo_sign("studio_logo", opts["logo"], 1.4, 0.5, backing="#FFFFFF", coll=coll), 0, 2.6, 2.2)
    lights(sky="#FFE2C4", ambient=0.5, sun_color="#FFF1DE", sun_energy=2.6, sun_angle=(50, 0, 25), fill=True)
    area_light("key", (-2.5, -3, 3.5), energy=500, size=3, color="#FFE8D0", rot=(math.radians(55), 0, math.radians(-35)))
    return {
        "marks": {"center": (0, 0, 0), "left": (-0.8, 0, 15), "right": (0.8, 0, -15), "front": (0, -0.8, 0), "entrance": (-3.5, 0, -90), "back": (0, 1.2, 0)},
        "surfaces": {"floor": (0.4, -0.3, 0)}, "seats": {}, "props": pr,
        "camera": {"wide": (0, -3.6, 1.4), "target": (0, 0.5, 0.9)},
    }


BUILD = {
    "bedroom": bedroom, "living_room": living_room, "doorstep": doorstep, "street": street,
    "warehouse": warehouse, "qc_station": lambda c, o: warehouse(c, o, qc=True), "store": store,
    "cafe": cafe, "office": office, "studio": studio,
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
