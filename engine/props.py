"""Reusable 3D props, built procedurally (no external downloads).

Every builder creates its parts around the origin (bottom centre, front facing -Y), parents them
to one root object and returns that root, so a prop can be placed, picked up or animated as a unit.
Screens, posters and signs take image paths prepared by the server (UI screens, the official logo):
images are mapped at their true aspect ratio and never stretched.
"""
import math
import os
import random

import bpy
from mathutils import Vector

from common import box, cylinder, image_mat, plane, sphere, toon, torus, cone, capsule

PROP_TYPES = ["package", "package_small", "shoebox", "sneaker", "hoodie_folded", "jacket_hanger", "jeans_hanging", "jeans_folded",
              "chelsea_boots", "leather_jacket", "puffer_jacket", "bomber_coat", "camo_sweater", "bondage_pants", "hightops", "vc_crewneck", "vc_hoodie", "vc_raglan_tee",
              "n9_hoodie", "n9_hoodie_tan", "n9_longsleeve", "n9_longsleeve_green", "n9_shorts", "n9_cargo", "n9_slipons", "uc68_red", "uc68_blue", "uc68_navy", "uc68_yellow", "uc68_black", "uc68_orange", "uc68_silver", "uc68_flat_red", "uc68_lineup", "yarn_spool", "gat_white", "gat_black", "gat_vintage", "gat_graffiti", "af1_eyes", "af1_plain", "bst_black", "bst_denim", "bst_tan", "bst_blue", "dnk_black", "dnk_worn", "dnk_white", "dnk_crosses", "rov_suede", "rov_nylon", "rov_leather", "rov_bumper", "ram_jumbo", "ram_low", "ram_pony", "ram_felt", "geo_black", "geo_white", "geo_allblack", "arena_black", "arena_grey", "arena_red", "arena_blue", "arena_white", "shopping_bag", "phone",
              "laptop", "desk", "chair", "office_chair", "stool", "bookshelf", "bed", "sofa", "coffee_table", "rug", "plant",
              "lamp", "floor_lamp", "window", "door", "poster", "sign", "logo_sign", "monitor", "keyboard", "mug", "clothes_rack",
              "shelf_boxes", "pallet", "conveyor", "scale", "ring_light", "camera_tripod", "counter", "mirror", "tv",
              "cardboard_stack", "table", "cash_register", "trash_bin", "street_lamp", "tree", "bench", "glass", "pencil_cup"]


def _root(name, coll=None):
    r = bpy.data.objects.new(name, None)
    r.empty_display_size = 0.15
    (coll or bpy.context.scene.collection).objects.link(r)
    r["prop"] = True
    return r


def _own(root, *objs):
    for o in objs:
        if o is None:
            continue
        o.parent = root
    return root


def _image_size(path):
    try:
        img = bpy.data.images.load(path, check_existing=True)
        w, h = img.size
        if w and h:
            return w, h
    except Exception:
        pass
    return 1, 1


def image_panel(name, path, height=None, width=None, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), emission=1.0, coll=None):
    """Flat panel showing an image at its true aspect ratio (fit to the given height or width)."""
    w, h = _image_size(path)
    aspect = w / h
    if height is None and width is None:
        height = 1.0
    if width is not None and height is not None:
        # fit inside the box, never stretch
        if width / height > aspect:
            width = height * aspect
        else:
            height = width / aspect
    elif width is None:
        width = height * aspect
    else:
        height = width / aspect
    mat, _ = image_mat(path, f"{name}_img", emission)
    return plane(name, width, height, loc, rot, mat=mat, coll=coll)


# ------------------------------------------------------------------ packages & products

def package(name="package", size=(0.42, 0.34, 0.3), color="#C98E55", tape="#E9C877", label=None, coll=None, openable=True):
    w, d, h = size
    r = _root(name, coll)
    card = toon(color, pattern="canvas", rough=0.85)
    body = box(f"{name}_body", (w, d, h), (0, 0, h / 2), None, mat=card, bevel=0.008, outline=0.004, coll=coll)
    tm = toon(tape, rough=0.3)
    t1 = box(f"{name}_tape", (0.07, d + 0.004, 0.006), (0, 0, h + 0.003), None, mat=tm, bevel=0, outline=0, coll=coll)
    t2 = box(f"{name}_tape2", (0.07, 0.006, h * 0.35), (0, -d / 2 - 0.002, h - h * 0.175), None, mat=tm, bevel=0, outline=0, coll=coll)
    _own(r, body, t1, t2)
    if label:
        lp = image_panel(f"{name}_label", label, height=h * 0.35, loc=(w * 0.18, -d / 2 - 0.004, h * 0.4), coll=coll, emission=0.9)
        _own(r, lp)
    if openable:
        # flaps hinge on the long edges: animate rotation_euler.y to open
        for sign in (1, -1):
            hinge = bpy.data.objects.new(f"{name}_hinge{sign}", None)
            (coll or bpy.context.scene.collection).objects.link(hinge)
            hinge.location = (sign * w / 2, 0, h)
            flap = box(f"{name}_flap{sign}", (w / 2, d, 0.008), (sign * w / 4, 0, h + 0.004), None, mat=card, bevel=0.002, outline=0.003, coll=coll)
            flap.parent = hinge
            flap.matrix_parent_inverse = hinge.matrix_basis.inverted()
            hinge.parent = r
            r[f"hinge{sign}"] = hinge.name
        r["openable"] = True
        t1.name = f"{name}_tape_seal"
    r["height"] = h
    return r


def open_flaps(root, t0, t1, fps, angle=2.2):
    """Animate the flaps of a package root opening between t0 and t1 (seconds)."""
    prefs = bpy.context.preferences.edit
    for sign in (1, -1):
        hn = root.get(f"hinge{sign}")
        if not hn:
            continue
        h = bpy.data.objects[hn]
        h.rotation_euler = (0, 0, 0)
        h.keyframe_insert("rotation_euler", frame=int(t0 * fps))
        h.rotation_euler = (0, angle * sign, 0)
        h.keyframe_insert("rotation_euler", frame=int(t1 * fps))
    seal = bpy.data.objects.get(f"{root.name}_tape_seal")
    if seal:
        seal.hide_render = False
        seal.keyframe_insert("hide_render", frame=max(0, int(t0 * fps) - 1))
        seal.hide_render = True
        seal.keyframe_insert("hide_render", frame=int(t0 * fps))


def shoebox(name="shoebox", color="#E2552B", lid="#1F1F27", coll=None):
    r = _root(name, coll)
    w, d, h = 0.36, 0.22, 0.13
    b = box(f"{name}_base", (w, d, h), (0, 0, h / 2), color, bevel=0.006, outline=0.003, coll=coll)
    l = box(f"{name}_lid", (w + 0.012, d + 0.012, 0.045), (0, 0, h + 0.012), lid, bevel=0.006, outline=0.003, coll=coll)
    _own(r, b, l)
    r["height"] = h + 0.035
    return r


def sneaker(name="sneaker", main="#F4F1EA", accent="#E2552B", sole="#FAFAF7", coll=None):
    r = _root(name, coll)
    s = box(f"{name}_sole", (0.11, 0.3, 0.045), (0, 0, 0.0225), sole, bevel=0.016, outline=0.004, coll=coll)
    u = box(f"{name}_upper", (0.1, 0.27, 0.08), (0, 0.01, 0.085), main, bevel=0.03, outline=0.005, coll=coll)
    t = sphere(f"{name}_toe", 0.055, (0, -0.1, 0.05), (1, 1.15, 0.85), main, outline=0.005, coll=coll, cut_below=-0.05)
    p1 = box(f"{name}_panel", (0.104, 0.12, 0.035), (0, 0.02, 0.075), accent, bevel=0.005, outline=0, coll=coll)
    h = box(f"{name}_heel", (0.06, 0.02, 0.07), (0, 0.14, 0.09), accent, bevel=0.006, outline=0, coll=coll)
    _own(r, s, u, t, p1, h)
    r["height"] = 0.13
    return r


def hoodie_folded(name="hoodie", color="#5ED3A5", coll=None):
    r = _root(name, coll)
    b = box(f"{name}_fold", (0.34, 0.26, 0.07), (0, 0, 0.035), None, mat=toon(color, pattern="fleece"), bevel=0.03, outline=0.004, coll=coll)
    h = torus(f"{name}_hood", 0.07, 0.025, (0, 0.06, 0.075), None, mat=toon(color, pattern="fleece"), coll=coll, outline=0)
    _own(r, b, h)
    r["height"] = 0.1
    return r


def jacket_hanger(name="jacket", color="#7B2C3A", coll=None):
    r = _root(name, coll)
    hook = torus(f"{name}_hook", 0.03, 0.005, (0, 0, 0.62), "#C0C0C8", rot=(math.pi / 2, 0, 0), coll=coll, outline=0)
    bar = cylinder(f"{name}_bar", 0.006, 0.36, (0, 0, 0.57), "#8A6A4A", rot=(0, math.pi / 2, 0), outline=0, coll=coll)
    body = box(f"{name}_body", (0.38, 0.08, 0.5), (0, 0, 0.32), None, mat=toon(color, pattern="fleece"), bevel=0.05, outline=0.004, coll=coll)
    _own(r, hook, bar, body)
    r["height"] = 0.65
    r["hook_z"] = 0.62
    return r


# Generic clothing: no logos, patches or labels on any of these.
SILVER = "#D3D6DE"


def _silver():
    return toon(SILVER, metallic=0.9, rough=0.22, name="garment_silver")


def hang_tag(name, logo, loc, coll=None, size=(0.05, 0.085)):
    """White card swing tag on a thin string, printed with a logo (dark ink)."""
    x, y, z = loc
    w, h = size
    parts = [cylinder(f"{name}_string", 0.0015, 0.06, (x, y, z - 0.03), "#E8E4DC", outline=0, coll=coll),
             box(f"{name}_card", (w, 0.003, h), (x, y, z - 0.06 - h / 2), "#F6F4EF", bevel=0.002, outline=0.002, coll=coll)]
    if logo:
        parts.append(image_panel(f"{name}_logo", logo, width=w * 0.86, height=h * 0.5, loc=(x, y - 0.0025, z - 0.06 - h * 0.42), emission=0.0, coll=coll))
    return parts


def woven_label(name, logo, loc, size=(0.07, 0.024), rot=(math.pi / 2, 0, 0), coll=None, ground="#111114"):
    """A small black woven label with the logo in light ink."""
    w, h = size
    parts = [box(f"{name}_tab", (w, 0.003, h) if rot[0] else (w, h, 0.003), loc, ground, bevel=0.001, outline=0, coll=coll, rot=(0, 0, 0))]
    if logo:
        off = (0, -0.002, 0) if rot[0] else (0, 0, 0.002)
        parts.append(image_panel(f"{name}_logo", logo, width=w * 0.9, height=h * 0.8, loc=(loc[0] + off[0], loc[1] + off[1], loc[2] + off[2]), rot=rot, emission=0.85, coll=coll))
    return parts


def _clip_hanger(name, z_bar, width, coll):
    """Metal hook over a slim bar: the hook's top is at z_bar + 0.085."""
    metal = toon("#B9BCC4", metallic=0.8, rough=0.3, name="hanger_metal")
    hook = torus(f"{name}_hook", 0.03, 0.005, (0, 0, z_bar + 0.055), None, mat=metal, rot=(math.pi / 2, 0, 0), coll=coll, outline=0)
    neck = cylinder(f"{name}_neck", 0.005, 0.03, (0, 0, z_bar + 0.015), None, mat=metal, outline=0, coll=coll)
    bar = cylinder(f"{name}_bar", 0.007, width, (0, 0, z_bar), None, mat=metal, rot=(0, math.pi / 2, 0), outline=0, coll=coll)
    return [hook, neck, bar]


def jeans_hanging(name="jeans", color="#24252C", coll=None, label_dark=None, label_light=None):
    """Skinny jeans clipped by the waistband to a hanger: tapered legs, stacked hems, belt loops, silver button."""
    r = _root(name, coll)
    denim = toon(color, pattern="denim", scale=1.4)
    seam = toon(_shade(color, 1.35), pattern="denim", scale=1.4)
    parts = _clip_hanger(name, 1.08, 0.4, coll)
    clip = toon("#2A2A33", metallic=0.5, rough=0.35, name="hanger_clip")
    for sx in (1, -1):
        parts.append(box(f"{name}_clip{sx}", (0.034, 0.03, 0.05), (sx * 0.14, 0, 1.045), None, mat=clip, bevel=0.004, outline=0, coll=coll))
        parts.append(cylinder(f"{name}_wire{sx}", 0.003, 0.03, (sx * 0.14, 0, 1.072), None, mat=clip, outline=0, coll=coll))
    # waistband + seat
    parts.append(box(f"{name}_waist", (0.36, 0.13, 0.045), (0, 0, 1.0), None, mat=seam, bevel=0.012, outline=0.003, coll=coll))
    parts.append(box(f"{name}_seat", (0.35, 0.125, 0.16), (0, 0, 0.9), None, mat=denim, bevel=0.035, outline=0.003, coll=coll))
    parts.append(sphere(f"{name}_button", 0.013, (0.0, -0.068, 1.0), (1, 0.5, 1), None, mat=_silver(), outline=0, coll=coll))
    for k, x in enumerate((-0.155, -0.075, 0.075, 0.155)):
        parts.append(box(f"{name}_loop{k}", (0.016, 0.012, 0.055), (x, -0.066, 1.0), None, mat=seam, bevel=0.003, outline=0, coll=coll))
    parts.append(box(f"{name}_loopback", (0.016, 0.012, 0.055), (0, 0.066, 1.0), None, mat=seam, bevel=0.003, outline=0, coll=coll))
    parts.append(box(f"{name}_fly", (0.012, 0.004, 0.12), (0.014, -0.063, 0.91), None, mat=seam, bevel=0.002, outline=0, coll=coll))
    for sx in (1, -1):
        pk = box(f"{name}_pocket{sx}", (0.085, 0.004, 0.01), (sx * 0.115, -0.063, 0.935), None, mat=seam, bevel=0.002, outline=0, coll=coll)
        pk.rotation_euler = (0, sx * 0.65, 0)
        parts.append(pk)
        parts.append(sphere(f"{name}_rivet{sx}", 0.006, (sx * 0.15, -0.064, 0.965), (1, 0.5, 1), None, mat=_silver(), outline=0, coll=coll))
    # tapered legs (wide at the hip, narrow at the ankle), flattened like a hanging pair
    for sx in (1, -1):
        leg = cylinder(f"{name}_leg{sx}", 0.041, 0.74, (sx * 0.075, 0, 0.5), None, mat=denim, r2=0.078, outline=0.003, coll=coll)
        leg.rotation_euler = (0, sx * 0.018, 0)
        leg.scale = (1, 0.74, 1)
        parts.append(leg)
        # the stack: extra length bunching into soft, uneven folds just above the hem
        hx = sx * 0.068
        parts.append(cylinder(f"{name}_core{sx}", 0.036, 0.2, (hx, 0, 0.11), None, mat=denim, outline=0, coll=coll))
        for j in range(6):
            z = 0.035 + j * 0.026
            ring = torus(f"{name}_stack{sx}{j}", 0.04 + 0.004 * (j % 2), 0.0115, (hx + 0.004 * ((j % 3) - 1), 0, z), None, mat=seam if j % 2 else denim,
                         rot=(0.22 * (1 if j % 2 else -1), 0.12 * sx * (1 if j % 3 else -1), 0), coll=coll, outline=0.002, minor_seg=8)
            ring.scale = (1, 0.78, 1)
            parts.append(ring)
        parts.append(cylinder(f"{name}_hem{sx}", 0.043, 0.028, (hx, 0, 0.016), None, mat=seam, outline=0.002, coll=coll))
    if label_dark:
        parts += hang_tag(f"{name}_tag", label_dark, (0.17, -0.02, 1.08), coll)
    if label_light:
        parts += woven_label(f"{name}_wlabel", label_light, (-0.1, -0.068, 1.0), (0.07, 0.024), coll=coll)
    _own(r, *parts)
    r["height"] = 1.17
    r["hook_z"] = 1.135
    return r


def jeans_folded(name="jeans_stack", colors=("#24252C", "#1B1C21", "#2C2D35"), coll=None, label_dark=None, label_light=None):
    """A neat stack of folded black jeans; the top pair shows its waistband, button and back pocket."""
    r = _root(name, coll)
    parts = []
    z = 0.0
    th = 0.046
    for i, c in enumerate(colors):
        m = toon(c, pattern="denim", scale=1.4)
        rz = (-0.05, 0.04, -0.02, 0.03)[i % 4]
        fold = box(f"{name}_fold{i}", (0.32, 0.24, th), (0.004 * i, 0, z + th / 2), None, mat=m, bevel=0.016, outline=0.003, coll=coll)
        fold.rotation_euler = (0, 0, rz)
        edge = cylinder(f"{name}_edge{i}", th / 2, 0.31, (0.004 * i - 0.12 * math.sin(rz), -0.118, z + th / 2), None, mat=m, rot=(0, math.pi / 2, rz), outline=0.003, coll=coll)
        parts += [fold, edge]
        z += th
    top = colors[-1]
    seam = toon(_shade(top, 1.4), pattern="denim", scale=1.4)
    parts.append(box(f"{name}_band", (0.3, 0.045, 0.012), (0.008, 0.085, z + 0.004), None, mat=seam, bevel=0.004, outline=0, coll=coll))
    parts.append(sphere(f"{name}_button", 0.012, (0.11, 0.085, z + 0.012), (1, 1, 0.5), None, mat=_silver(), outline=0, coll=coll))
    for k, x in enumerate((-0.1, 0.0, 0.07)):
        parts.append(box(f"{name}_loop{k}", (0.014, 0.05, 0.012), (x, 0.085, z + 0.009), None, mat=seam, bevel=0.003, outline=0, coll=coll))
    parts.append(box(f"{name}_pocket", (0.1, 0.09, 0.006), (-0.05, -0.01, z + 0.002), None, mat=seam, bevel=0.012, outline=0, coll=coll))
    if label_dark:
        # leather back patch on the waistband, stamped with the logo
        parts.append(box(f"{name}_patch", (0.1, 0.045, 0.006), (-0.07, 0.07, z + 0.012), None, mat=toon("#B98A55", pattern="leather"), bevel=0.004, outline=0, coll=coll))
        parts.append(image_panel(f"{name}_patchlogo", label_dark, width=0.085, height=0.03, loc=(-0.07, 0.07, z + 0.0155), rot=(0, 0, 0), emission=0.0, coll=coll))
    _own(r, *parts)
    r["height"] = z + 0.02
    return r


def chelsea_boots(name="boots", color="#18181D", coll=None, label_dark=None, label_light=None):
    """A pair of plain black chelsea boots: elastic side gores, back pull tabs, stacked heel."""
    r = _root(name, coll)
    lea = toon(color, pattern="leather", rough=0.35)
    sole = toon("#0E0E11", rough=0.6, name="boot_sole")
    gore = toon("#34343C", pattern="rib", scale=2.0)
    parts = []
    for side in (-1, 1):
        x = side * 0.072
        parts += [
            box(f"{name}_sole{side}", (0.094, 0.27, 0.02), (x, -0.005, 0.01), None, mat=sole, bevel=0.008, outline=0.003, coll=coll),
            box(f"{name}_heel{side}", (0.086, 0.07, 0.03), (x, 0.092, 0.015), None, mat=sole, bevel=0.006, outline=0.003, coll=coll),
            # one smooth foot shape: a long, low toe blended into the vamp and ankle
            sphere(f"{name}_foot{side}", 0.05, (x, -0.03, 0.026), (0.92, 2.55, 0.9), None, mat=lea, outline=0.004, coll=coll, cut_below=-0.2),
        ]
        shaft = cylinder(f"{name}_shaft{side}", 0.046, 0.13, (x, 0.058, 0.11), None, mat=lea, r2=0.044, outline=0.004, coll=coll, bevel=0.01)
        shaft.scale = (1, 1.2, 1)
        parts.append(shaft)
        parts.append(sphere(f"{name}_ankle{side}", 0.047, (x, 0.04, 0.05), (1, 1.45, 0.9), None, mat=lea, outline=0.004, coll=coll))
        for g in (-1, 1):
            parts.append(box(f"{name}_gore{side}{g}", (0.004, 0.032, 0.085), (x + g * 0.0435, 0.058, 0.12), None, mat=gore, bevel=0.004, outline=0, coll=coll))
        parts.append(cylinder(f"{name}_mouth{side}", 0.038, 0.01, (x, 0.058, 0.172), None, mat=toon("#050506", rough=1.0, rim=False, name="boot_inside"), outline=0, coll=coll))
        parts.append(box(f"{name}_tab{side}", (0.02, 0.006, 0.035), (x, 0.112, 0.18), None, mat=toon("#26262D", pattern="canvas"), bevel=0.005, outline=0, coll=coll))
    if label_light:
        # logo stamped on each insole, readable from above
        for side in (-1, 1):
            parts.append(image_panel(f"{name}_insole{side}", label_light, width=0.05, height=0.02, loc=(side * 0.072, 0.058, 0.178), rot=(0, 0, 0), emission=0.8, coll=coll))
    _own(r, *parts)
    r["height"] = 0.19
    return r


def leather_jacket(name="leather_jacket", color="#17171C", coll=None, label_dark=None, label_light=None):
    """A black leather jacket on a hanger: wide lapels, off-centre silver zip, zip pockets, belted hem."""
    r = _root(name, coll)
    lea = toon(color, pattern="leather", rough=0.3)
    lap = toon(_shade(color, 1.45), pattern="leather", rough=0.3)
    wood = toon("#2A2A33", rough=0.4, name="hanger_black")
    parts = [torus(f"{name}_hook", 0.03, 0.005, (0, 0, 0.735), None, mat=toon("#B9BCC4", metallic=0.8, rough=0.3, name="hanger_metal"), rot=(math.pi / 2, 0, 0), coll=coll, outline=0),
             cylinder(f"{name}_bar", 0.009, 0.4, (0, 0, 0.67), None, mat=wood, rot=(0, math.pi / 2, 0), outline=0, coll=coll)]
    # body, sloped shoulders, collar
    parts.append(box(f"{name}_body", (0.42, 0.11, 0.5), (0, 0, 0.38), None, mat=lea, bevel=0.04, outline=0.004, coll=coll))
    for s in (-1, 1):
        sh = box(f"{name}_shoulder{s}", (0.2, 0.11, 0.06), (s * 0.105, 0, 0.635), None, mat=lea, bevel=0.025, outline=0.004, coll=coll)
        sh.rotation_euler = (0, -s * 0.22, 0)
        parts.append(sh)
        sl = capsule(f"{name}_sleeve{s}", 0.05, 0.44, (s * 0.225, 0.005, 0.6), None, rot=(0, -s * 0.09, 0), r2=0.041, outline=0.004, coll=coll, mat=lea)
        parts.append(sl)
        parts.append(cylinder(f"{name}_cuff{s}", 0.043, 0.035, (s * 0.268, 0.005, 0.15), None, mat=lap, rot=(0, -s * 0.09, 0), outline=0, coll=coll))
        parts.append(box(f"{name}_cuffzip{s}", (0.005, 0.004, 0.05), (s * 0.29, -0.03, 0.17), None, mat=_silver(), bevel=0, outline=0, coll=coll))
        lp = box(f"{name}_lapel{s}", (0.1, 0.014, 0.22), (s * 0.085, -0.058, 0.52), None, mat=lap, bevel=0.012, outline=0.003, coll=coll)
        lp.rotation_euler = (0, s * 0.38, 0)
        parts.append(lp)
        parts.append(sphere(f"{name}_snap{s}", 0.009, (s * 0.135, -0.068, 0.585), (1, 0.5, 1), None, mat=_silver(), outline=0, coll=coll))
        pz = box(f"{name}_pocket{s}", (0.075, 0.004, 0.007), (s * 0.13, -0.057, 0.27), None, mat=_silver(), bevel=0, outline=0, coll=coll)
        pz.rotation_euler = (0, s * 0.55, 0)
        parts.append(pz)
    parts.append(box(f"{name}_collar", (0.2, 0.1, 0.05), (0, 0.01, 0.655), None, mat=lap, bevel=0.02, outline=0.003, coll=coll))
    parts.append(box(f"{name}_inner", (0.07, 0.006, 0.12), (0, -0.054, 0.585), "#3A3A42", bevel=0.01, outline=0, coll=coll))
    # off-centre silver zip with its pull
    parts.append(box(f"{name}_zip", (0.008, 0.004, 0.4), (0.055, -0.058, 0.32), None, mat=_silver(), bevel=0, outline=0, coll=coll))
    parts.append(box(f"{name}_pull", (0.016, 0.006, 0.035), (0.055, -0.063, 0.495), None, mat=_silver(), bevel=0.003, outline=0, coll=coll))
    # belted hem with a plain silver buckle
    parts.append(box(f"{name}_hem", (0.43, 0.115, 0.045), (0, 0, 0.15), None, mat=lap, bevel=0.015, outline=0.003, coll=coll))
    parts.append(box(f"{name}_buckle", (0.035, 0.006, 0.03), (-0.15, -0.06, 0.15), None, mat=_silver(), bevel=0.003, outline=0, coll=coll))
    if label_dark:
        parts += hang_tag(f"{name}_tag", label_dark, (0.16, -0.03, 0.67), coll)
    if label_light:
        parts += woven_label(f"{name}_wlabel", label_light, (0, -0.058, 0.615), (0.06, 0.022), coll=coll)
    _own(r, *parts)
    r["height"] = 0.77
    r["hook_z"] = 0.735
    return r


HANGING = {"jeans_hanging", "leather_jacket", "jacket_hanger", "puffer_jacket", "bomber_coat", "camo_sweater", "bondage_pants", "vc_crewneck", "vc_hoodie", "vc_raglan_tee",
           "n9_hoodie", "n9_hoodie_tan", "n9_longsleeve", "n9_longsleeve_green", "n9_shorts", "n9_cargo",
           "uc68_red", "uc68_blue", "uc68_navy", "uc68_yellow", "uc68_black", "uc68_orange", "uc68_silver"}


def hook_height(root):
    return float(root.get("hook_z", root.get("height", 0.62) - 0.03))


def garment_stand(name, hook_z, coll=None):
    """Slim chrome valet stand behind a hanging garment, so one that stands on the floor is not floating.
    The arm passes through the hanger's hook ring."""
    r = _root(name, coll)
    metal = toon("#B0B0B8", metallic=0.7, rough=0.3, name="stand_metal")
    top = hook_z + 0.016
    back = 0.16
    _own(r, cylinder(f"{name}_base", 0.17, 0.02, (0, back, 0.01), None, mat=metal, outline=0, coll=coll),
         cylinder(f"{name}_pole", 0.012, top, (0, back, top / 2), None, mat=metal, outline=0, coll=coll),
         cylinder(f"{name}_arm", 0.008, back + 0.03, (0, back / 2 - 0.015, top), None, mat=metal, rot=(math.pi / 2, 0, 0), outline=0, coll=coll),
         sphere(f"{name}_cap", 0.014, (0, -0.045, top), (1, 1, 1), None, mat=metal, outline=0, coll=coll))
    return r


def _shade(hexcol, k):
    h = hexcol.lstrip("#")
    rgb = [min(255, int(int(h[i:i + 2], 16) * k + 6)) for i in (0, 2, 4)]
    return "#%02X%02X%02X" % tuple(rgb)


def shopping_bag(name="bag", color="#FF6A13", logo=None, coll=None):
    r = _root(name, coll)
    b = box(f"{name}_body", (0.3, 0.12, 0.34), (0, 0, 0.17), None, mat=toon(color, pattern="canvas", rough=0.8), bevel=0.006, outline=0.004, coll=coll)
    h = torus(f"{name}_handle", 0.07, 0.008, (0, 0, 0.34), "#1F1F27", rot=(math.pi / 2, 0, 0), coll=coll, outline=0)
    _own(r, b, h)
    if logo:
        _own(r, image_panel(f"{name}_logo", logo, width=0.2, height=0.12, loc=(0, -0.062, 0.2), coll=coll))
    r["height"] = 0.4
    return r


# ------------------------------------------------------------------ devices

def phone(name="phone", screen=None, color="#1F1F27", coll=None):
    r = _root(name, coll)
    b = box(f"{name}_body", (0.075, 0.01, 0.15), (0, 0, 0.075), color, bevel=0.008, outline=0.002, coll=coll)
    _own(r, b)
    if screen:
        _own(r, image_panel(f"{name}_screen", screen, height=0.138, width=0.066, loc=(0, -0.0055, 0.075), coll=coll, emission=1.4))
    else:
        _own(r, plane(f"{name}_screen", 0.066, 0.138, (0, -0.0055, 0.075), (math.pi / 2, 0, 0), mat=toon("#2B3550", emission=1.0), coll=coll))
    r["height"] = 0.15
    return r


def laptop(name="laptop", screen=None, color="#B8BCC6", coll=None, open_angle=1.85):
    r = _root(name, coll)
    base = box(f"{name}_base", (0.36, 0.25, 0.018), (0, 0, 0.009), None, mat=toon(color, metallic=0.4, rough=0.35), bevel=0.006, outline=0.002, coll=coll)
    kb = box(f"{name}_keys", (0.3, 0.12, 0.004), (0, -0.01, 0.019), "#2A2A33", bevel=0.001, outline=0, coll=coll)
    hinge = bpy.data.objects.new(f"{name}_hinge", None)
    (coll or bpy.context.scene.collection).objects.link(hinge)
    hinge.location = (0, 0.12, 0.018)
    lid = box(f"{name}_lid", (0.36, 0.012, 0.24), (0, 0.12, 0.018 + 0.12), None, mat=toon(color, metallic=0.4, rough=0.35), bevel=0.006, outline=0.002, coll=coll)
    parts = [lid]
    if screen:
        parts.append(image_panel(f"{name}_screen", screen, width=0.33, height=0.21, loc=(0, 0.12 - 0.0065, 0.018 + 0.12), coll=coll, emission=1.3))
    else:
        parts.append(plane(f"{name}_screen", 0.33, 0.21, (0, 0.12 - 0.0065, 0.138), (math.pi / 2, 0, 0), mat=toon("#2B3550", emission=1.0), coll=coll))
    for o in parts:
        o.parent = hinge
        o.matrix_parent_inverse = hinge.matrix_basis.inverted()
    hinge.rotation_euler = (math.pi / 2 - open_angle + math.pi / 2 - math.pi / 2, 0, 0)
    hinge.rotation_euler = (-(open_angle - math.pi / 2), 0, 0)
    _own(r, base, kb, hinge)
    r["height"] = 0.02
    return r


def monitor(name="monitor", screen=None, coll=None):
    r = _root(name, coll)
    st = cylinder(f"{name}_stand", 0.08, 0.015, (0, 0.05, 0.0075), "#2A2A33", outline=0, coll=coll)
    neck = box(f"{name}_neck", (0.04, 0.03, 0.18), (0, 0.06, 0.1), "#2A2A33", bevel=0.005, outline=0, coll=coll)
    sc = box(f"{name}_frame", (0.56, 0.03, 0.34), (0, 0.04, 0.33), "#1D1D24", bevel=0.01, outline=0.003, coll=coll)
    _own(r, st, neck, sc)
    if screen:
        _own(r, image_panel(f"{name}_screen", screen, width=0.53, height=0.31, loc=(0, 0.024, 0.33), coll=coll, emission=1.3))
    else:
        _own(r, plane(f"{name}_screen", 0.53, 0.31, (0, 0.024, 0.33), (math.pi / 2, 0, 0), mat=toon("#F2EEE6", emission=1.1), coll=coll))
    r["height"] = 0.5
    return r


def keyboard(name="keyboard", coll=None):
    r = _root(name, coll)
    _own(r, box(f"{name}_kb", (0.42, 0.14, 0.022), (0, 0, 0.011), "#2A2A33", bevel=0.006, outline=0, coll=coll),
         box(f"{name}_mouse", (0.05, 0.08, 0.025), (0.3, 0, 0.0125), "#2A2A33", bevel=0.012, outline=0, coll=coll),
         box(f"{name}_pad", (0.22, 0.2, 0.004), (0.3, 0, 0.002), "#9E2B25", bevel=0.002, outline=0, coll=coll))
    return r


def tv(name="tv", screen=None, coll=None):
    r = _root(name, coll)
    fr = box(f"{name}_frame", (1.1, 0.05, 0.64), (0, 0, 0.32), "#17171D", bevel=0.01, outline=0, coll=coll)
    _own(r, fr)
    if screen:
        _own(r, image_panel(f"{name}_screen", screen, width=1.06, height=0.6, loc=(0, -0.027, 0.32), coll=coll, emission=1.2))
    r["height"] = 0.64
    return r


# ------------------------------------------------------------------ furniture

def desk(name="desk", color="#8A5A3A", coll=None, w=1.3, d=0.62, h=0.62):
    r = _root(name, coll)
    wood = toon(color, pattern="wood", scale=2.0, rough=0.55)
    top = box(f"{name}_top", (w, d, 0.04), (0, 0, h - 0.02), None, mat=wood, bevel=0.008, outline=0, coll=coll)
    ped = box(f"{name}_drawers", (0.4, d - 0.04, h - 0.04), (w / 2 - 0.22, 0, (h - 0.04) / 2), None, mat=wood, bevel=0.006, outline=0, coll=coll)
    parts = [top, ped]
    for i in range(3):
        z = 0.1 + i * (h - 0.12) / 3
        parts.append(box(f"{name}_drawer{i}", (0.36, 0.01, (h - 0.12) / 3 - 0.03), (w / 2 - 0.22, -d / 2 + 0.015, z + 0.07), None, mat=wood, bevel=0.004, outline=0, coll=coll))
        parts.append(sphere(f"{name}_knob{i}", 0.014, (w / 2 - 0.22, -d / 2 + 0.002, z + 0.08), (1, 1, 1), "#C9A24A", outline=0, coll=coll))
    parts.append(box(f"{name}_leg", (0.04, d - 0.06, h - 0.04), (-w / 2 + 0.04, 0, (h - 0.04) / 2), None, mat=wood, bevel=0.004, outline=0, coll=coll))
    _own(r, *parts)
    r["height"] = h
    r["top"] = h
    return r


def chair(name="chair", color="#7A4A2A", coll=None, seat=0.34):
    r = _root(name, coll)
    wood = toon(color, pattern="wood", scale=3.0)
    parts = [box(f"{name}_seat", (0.42, 0.4, 0.04), (0, 0, seat), None, mat=wood, bevel=0.01, outline=0, coll=coll)]
    for sx in (1, -1):
        for sy in (1, -1):
            parts.append(box(f"{name}_leg{sx}{sy}", (0.035, 0.035, seat), (sx * 0.18, sy * 0.17, seat / 2), None, mat=wood, bevel=0.004, outline=0, coll=coll))
    for sx in (1, -1):
        parts.append(box(f"{name}_post{sx}", (0.035, 0.035, 0.45), (sx * 0.18, 0.18, seat + 0.24), None, mat=wood, bevel=0.004, outline=0, coll=coll))
    parts.append(box(f"{name}_back", (0.4, 0.03, 0.1), (0, 0.18, seat + 0.42), None, mat=wood, bevel=0.006, outline=0, coll=coll))
    for i in range(4):
        parts.append(box(f"{name}_slat{i}", (0.03, 0.025, 0.3), (-0.12 + i * 0.08, 0.18, seat + 0.2), None, mat=wood, bevel=0.003, outline=0, coll=coll))
    _own(r, *parts)
    r["seat"] = seat
    return r


def office_chair(name="office_chair", color="#2A2A33", coll=None, seat=0.34):
    r = _root(name, coll)
    m = toon(color, pattern="fleece")
    parts = [box(f"{name}_seat", (0.46, 0.44, 0.07), (0, 0, seat), None, mat=m, bevel=0.03, outline=0, coll=coll),
             box(f"{name}_back", (0.44, 0.06, 0.5), (0, 0.22, seat + 0.32), None, mat=m, bevel=0.04, outline=0, coll=coll),
             cylinder(f"{name}_post", 0.025, seat - 0.06, (0, 0, (seat - 0.06) / 2 + 0.04), "#555560", outline=0, coll=coll)]
    for i in range(5):
        a = i * math.tau / 5
        leg = box(f"{name}_star{i}", (0.03, 0.28, 0.03), (math.sin(a) * 0.13, math.cos(a) * 0.13, 0.05), "#555560", bevel=0.005, outline=0, coll=coll)
        leg.rotation_euler = (0, 0, -a)
        parts.append(leg)
        parts.append(sphere(f"{name}_wheel{i}", 0.025, (math.sin(a) * 0.26, math.cos(a) * 0.26, 0.025), (1, 1, 1), "#1A1A20", outline=0, coll=coll))
    _own(r, *parts)
    r["seat"] = seat
    return r


def stool(name="stool", color="#3A3A44", coll=None, seat=0.55):
    r = _root(name, coll)
    _own(r, cylinder(f"{name}_seat", 0.18, 0.05, (0, 0, seat), None, mat=toon(color, pattern="leather"), outline=0, coll=coll),
         cylinder(f"{name}_post", 0.025, seat, (0, 0, seat / 2), "#B0B0B8", outline=0, coll=coll),
         cylinder(f"{name}_base", 0.16, 0.02, (0, 0, 0.01), "#B0B0B8", outline=0, coll=coll))
    r["seat"] = seat
    return r


def table(name="table", color="#8A5A3A", coll=None, w=0.8, d=0.8, h=0.55, round_top=True):
    r = _root(name, coll)
    wood = toon(color, pattern="wood", scale=2.0)
    if round_top:
        top = cylinder(f"{name}_top", w / 2, 0.035, (0, 0, h), None, mat=wood, outline=0, coll=coll)
        parts = [top, cylinder(f"{name}_post", 0.04, h, (0, 0, h / 2), "#2A2A33", outline=0, coll=coll), cylinder(f"{name}_base", 0.22, 0.03, (0, 0, 0.015), "#2A2A33", outline=0, coll=coll)]
    else:
        parts = [box(f"{name}_top", (w, d, 0.04), (0, 0, h), None, mat=wood, bevel=0.006, outline=0, coll=coll)]
        for sx in (1, -1):
            for sy in (1, -1):
                parts.append(box(f"{name}_leg{sx}{sy}", (0.04, 0.04, h), (sx * (w / 2 - 0.05), sy * (d / 2 - 0.05), h / 2), None, mat=wood, bevel=0.004, outline=0, coll=coll))
    _own(r, *parts)
    r["top"] = h + 0.02
    return r


def coffee_table(name="coffee_table", coll=None):
    return table(name, "#6E4A30", coll, w=0.9, d=0.5, h=0.32, round_top=False)


def counter(name="counter", color="#F1E6D2", top_color="#2A2A33", coll=None, w=1.8, h=0.85):
    r = _root(name, coll)
    _own(r, box(f"{name}_body", (w, 0.6, h - 0.04), (0, 0, (h - 0.04) / 2), None, mat=toon(color, pattern="plaster"), bevel=0.01, outline=0, coll=coll),
         box(f"{name}_top", (w + 0.06, 0.66, 0.05), (0, 0, h - 0.02), None, mat=toon(top_color, rough=0.3), bevel=0.01, outline=0, coll=coll))
    r["top"] = h
    return r


def cash_register(name="register", coll=None):
    r = _root(name, coll)
    _own(r, box(f"{name}_base", (0.3, 0.3, 0.1), (0, 0, 0.05), "#2A2A33", bevel=0.01, outline=0, coll=coll),
         box(f"{name}_screen", (0.26, 0.02, 0.18), (0, 0.04, 0.22), "#1A1A20", bevel=0.01, outline=0, coll=coll),
         plane(f"{name}_glow", 0.23, 0.15, (0, 0.028, 0.22), (math.pi / 2, 0, 0), mat=toon("#9FE7C8", emission=1.2), coll=coll))
    return r


def bookshelf(name="bookshelf", color="#7A4A2A", coll=None, w=0.9, h=1.8, d=0.32, seed=3):
    r = _root(name, coll)
    wood = toon(color, pattern="wood", scale=2.0)
    parts = [box(f"{name}_back", (w, 0.02, h), (0, d / 2 - 0.01, h / 2), None, mat=wood, bevel=0, outline=0, coll=coll)]
    for sx in (1, -1):
        parts.append(box(f"{name}_side{sx}", (0.03, d, h), (sx * (w / 2 - 0.015), 0, h / 2), None, mat=wood, bevel=0.004, outline=0, coll=coll))
    rnd = random.Random(seed)
    palette = ["#C94F3D", "#E0A33A", "#3E6E8E", "#6A4C93", "#2F7D5B", "#D97B4F", "#8C2F39", "#F2D06B", "#4A90A4"]
    shelves = 5
    for i in range(shelves + 1):
        z = 0.02 + i * (h - 0.04) / shelves
        parts.append(box(f"{name}_shelf{i}", (w - 0.04, d, 0.025), (0, 0, z), None, mat=wood, bevel=0.003, outline=0, coll=coll))
        if i == shelves:
            continue
        x = -w / 2 + 0.06
        while x < w / 2 - 0.08:
            bw = rnd.uniform(0.025, 0.05)
            bh = rnd.uniform(0.18, 0.28)
            if rnd.random() < 0.12:
                x += 0.08
                continue
            book = box(f"{name}_book{i}_{int(x*1000)}", (bw, d * 0.75, bh), (x + bw / 2, -0.02, z + 0.0125 + bh / 2), rnd.choice(palette), bevel=0.003, outline=0, coll=coll)
            if rnd.random() < 0.08:
                book.rotation_euler = (0, 0.25, 0)
            parts.append(book)
            x += bw + 0.004
    _own(r, *parts)
    r["height"] = h
    return r


def bed(name="bed", color="#3E5C8A", coll=None):
    r = _root(name, coll)
    wood = toon("#7A4A2A", pattern="wood")
    _own(r, box(f"{name}_frame", (1.1, 2.0, 0.3), (0, 0, 0.15), None, mat=wood, bevel=0.01, outline=0, coll=coll),
         box(f"{name}_mattress", (1.04, 1.94, 0.18), (0, 0, 0.38), "#F1ECE2", bevel=0.05, outline=0, coll=coll),
         box(f"{name}_blanket", (1.1, 1.3, 0.2), (0, -0.33, 0.4), None, mat=toon(color, pattern="knit", scale=0.6), bevel=0.07, outline=0, coll=coll),
         box(f"{name}_pillow", (0.7, 0.35, 0.14), (0, 0.72, 0.52), "#FFFFFF", bevel=0.06, outline=0, coll=coll),
         box(f"{name}_head", (1.16, 0.06, 0.9), (0, 1.0, 0.45), None, mat=wood, bevel=0.01, outline=0, coll=coll))
    return r


def sofa(name="sofa", color="#C46A3C", coll=None, seat=0.34):
    r = _root(name, coll)
    m = toon(color, pattern="fleece")
    _own(r, box(f"{name}_base", (1.9, 0.85, seat - 0.06), (0, 0, (seat - 0.06) / 2 + 0.04), None, mat=m, bevel=0.05, outline=0, coll=coll),
         box(f"{name}_cushL", (0.86, 0.72, 0.14), (-0.44, -0.04, seat), None, mat=m, bevel=0.06, outline=0, coll=coll),
         box(f"{name}_cushR", (0.86, 0.72, 0.14), (0.44, -0.04, seat), None, mat=m, bevel=0.06, outline=0, coll=coll),
         box(f"{name}_back", (1.9, 0.22, 0.6), (0, 0.33, seat + 0.2), None, mat=m, bevel=0.08, outline=0, coll=coll),
         box(f"{name}_armL", (0.2, 0.85, 0.5), (-0.95, 0, 0.3), None, mat=m, bevel=0.08, outline=0, coll=coll),
         box(f"{name}_armR", (0.2, 0.85, 0.5), (0.95, 0, 0.3), None, mat=m, bevel=0.08, outline=0, coll=coll))
    r["seat"] = seat + 0.05
    return r


def rug(name="rug", color="#B83A2E", border="#E7B04B", coll=None, w=2.2, d=1.5):
    r = _root(name, coll)
    _own(r, box(f"{name}_base", (w, d, 0.012), (0, 0, 0.006), None, mat=toon(border, pattern="canvas"), bevel=0.003, outline=0, coll=coll),
         box(f"{name}_inner", (w - 0.2, d - 0.2, 0.014), (0, 0, 0.007), None, mat=toon(color, pattern="canvas"), bevel=0.002, outline=0, coll=coll),
         box(f"{name}_inner2", (w - 0.45, d - 0.45, 0.016), (0, 0, 0.008), None, mat=toon("#2B3A67", pattern="canvas"), bevel=0.002, outline=0, coll=coll))
    return r


def plant(name="plant", pot="#C9673F", leaf="#4E8B3A", coll=None, size=1.0, seed=1):
    r = _root(name, coll)
    rnd = random.Random(seed)
    s = size
    parts = [cylinder(f"{name}_pot", 0.12 * s, 0.22 * s, (0, 0, 0.11 * s), None, mat=toon(pot, pattern="plaster"), r2=0.09 * s, outline=0, coll=coll)]
    for i in range(9):
        a = i * math.tau / 9 + rnd.uniform(-0.2, 0.2)
        l = sphere(f"{name}_leaf{i}", 0.09 * s, (math.sin(a) * 0.08 * s, math.cos(a) * 0.08 * s, 0.32 * s + rnd.uniform(0, 0.15) * s), (0.6, 0.6, 1.5), None, mat=toon(leaf, rough=0.5), outline=0, coll=coll)
        l.rotation_euler = (math.cos(a) * 0.5, -math.sin(a) * 0.5, 0)
        parts.append(l)
    _own(r, *parts)
    r["height"] = 0.55 * s
    return r


def lamp(name="lamp", color="#E7B04B", coll=None):
    r = _root(name, coll)
    _own(r, cylinder(f"{name}_base", 0.07, 0.02, (0, 0, 0.01), "#2A2A33", outline=0, coll=coll),
         cylinder(f"{name}_stem", 0.008, 0.3, (0, 0, 0.16), "#2A2A33", outline=0, coll=coll),
         cylinder(f"{name}_shade", 0.06, 0.1, (0, 0, 0.32), None, mat=toon(color, emission=0.0), r2=0.1, outline=0, coll=coll))
    lt = bpy.data.lights.new(f"{name}_light", "POINT")
    lt.energy = 25
    lt.color = (1.0, 0.78, 0.5)
    lt.shadow_soft_size = 0.2
    lo = bpy.data.objects.new(f"{name}_light", lt)
    (coll or bpy.context.scene.collection).objects.link(lo)
    lo.location = (0, 0, 0.27)
    _own(r, lo)
    return r


def floor_lamp(name="floor_lamp", coll=None):
    r = lamp(name, "#F1E6D2", coll)
    for o in r.children:
        if o.type == "MESH":
            o.location.z = o.location.z * 4.5 if "stem" not in o.name else o.location.z
    return r


def window(name="window", w=1.0, h=1.2, frame="#8A5A3A", sky="#CFE7F5", outside="foliage", coll=None, seed=2):
    """Window with a glowing exterior (sky + stylised foliage blobs), like the reference rooms."""
    r = _root(name, coll)
    wood = toon(frame, pattern="wood", scale=3)
    parts = [plane(f"{name}_sky", w, h, (0, 0.06, 0), (math.pi / 2, 0, 0), mat=toon(sky, emission=1.4, name=f"sky_{sky}"), coll=coll)]
    rnd = random.Random(seed)
    if outside == "foliage":
        for i in range(14):
            parts.append(sphere(f"{name}_leaf{i}", rnd.uniform(0.06, 0.12), (rnd.uniform(-w / 2, w / 2), 0.05, rnd.uniform(-h / 2, h / 2)), (1, 0.3, 0.8), None, mat=toon(rnd.choice(["#8FAE4A", "#C2B94F", "#6E9B3E", "#B7A23C"]), emission=0.9, name=f"leaf_glow{i % 4}"), outline=0, coll=coll))
    t = 0.06
    parts += [box(f"{name}_top", (w + 2 * t, 0.1, t), (0, 0, h / 2 + t / 2), None, mat=wood, bevel=0.006, outline=0, coll=coll),
              box(f"{name}_bot", (w + 2 * t + 0.08, 0.16, t), (0, -0.03, -h / 2 - t / 2), None, mat=wood, bevel=0.006, outline=0, coll=coll),
              box(f"{name}_l", (t, 0.1, h), (-w / 2 - t / 2, 0, 0), None, mat=wood, bevel=0.006, outline=0, coll=coll),
              box(f"{name}_r", (t, 0.1, h), (w / 2 + t / 2, 0, 0), None, mat=wood, bevel=0.006, outline=0, coll=coll),
              box(f"{name}_mid", (0.035, 0.06, h), (0, 0, 0), None, mat=wood, bevel=0.003, outline=0, coll=coll),
              box(f"{name}_midh", (w, 0.06, 0.035), (0, 0, h * 0.1), None, mat=wood, bevel=0.003, outline=0, coll=coll)]
    _own(r, *parts)
    return r


def door(name="door", color="#5A3A28", coll=None):
    r = _root(name, coll)
    wood = toon(color, pattern="wood", scale=2)
    hinge = bpy.data.objects.new(f"{name}_hinge", None)
    (coll or bpy.context.scene.collection).objects.link(hinge)
    hinge.location = (-0.45, 0, 0)
    slab = box(f"{name}_slab", (0.9, 0.05, 2.05), (0, 0, 1.025), None, mat=wood, bevel=0.01, outline=0, coll=coll)
    knob = sphere(f"{name}_knob", 0.03, (0.35, -0.05, 1.0), (1, 1, 1), "#C9A24A", outline=0, coll=coll)
    for pnl in range(2):
        p = box(f"{name}_panel{pnl}", (0.6, 0.02, 0.7), (0, -0.03, 0.55 + pnl * 0.9), None, mat=toon(color, pattern="wood", scale=2.5), bevel=0.02, outline=0, coll=coll)
        p.parent = hinge
        p.matrix_parent_inverse = hinge.matrix_basis.inverted()
    for o in (slab, knob):
        o.parent = hinge
        o.matrix_parent_inverse = hinge.matrix_basis.inverted()
    frame = box(f"{name}_frame", (1.06, 0.12, 2.15), (0, 0.03, 1.075), None, mat=toon("#F1E6D2"), bevel=0.005, outline=0, coll=coll)
    _own(r, hinge, frame)
    r["hinge"] = hinge.name
    return r


def poster(name="poster", path=None, color="#2B3A67", w=0.5, h=0.7, coll=None, seed=4):
    r = _root(name, coll)
    if path:
        _own(r, image_panel(f"{name}_img", path, width=w, height=h, coll=coll, emission=0.9))
    else:
        rnd = random.Random(seed)
        _own(r, plane(f"{name}_bg", w, h, (0, 0, 0), (math.pi / 2, 0, 0), color=color, coll=coll))
        for i in range(4):
            _own(r, sphere(f"{name}_dot{i}", rnd.uniform(0.03, 0.09), (rnd.uniform(-w / 3, w / 3), -0.005, rnd.uniform(-h / 3, h / 3)), (1, 0.1, 1), rnd.choice(["#F2D06B", "#E07A5F", "#F4F1EA", "#81B29A"]), outline=0, coll=coll))
    return r


def logo_sign(name="logo_sign", logo=None, width=1.2, height=0.5, backing="#FFFFFF", coll=None, glow=False):
    """The official logo on a backing board. The logo image is fit inside, never stretched or redrawn."""
    r = _root(name, coll)
    _own(r, box(f"{name}_board", (width + 0.12, 0.05, height + 0.12), (0, 0.03, 0), None, mat=toon(backing, rough=0.4, emission=0.0), bevel=0.02, outline=0, coll=coll))
    if logo:
        _own(r, image_panel(f"{name}_logo", logo, width=width, height=height, loc=(0, 0.0, 0), coll=coll, emission=1.3 if glow else 1.0))
    r["logo"] = bool(logo)
    return r


def mirror(name="mirror", coll=None):
    r = _root(name, coll)
    _own(r, box(f"{name}_frame", (0.6, 0.04, 1.5), (0, 0, 0.75), "#C9A24A", bevel=0.02, outline=0, coll=coll),
         box(f"{name}_glass", (0.52, 0.01, 1.42), (0, -0.02, 0.75), None, mat=toon("#C9DDE6", rough=0.02, metallic=1.0, name="mirror_glass"), bevel=0, outline=0, coll=coll))
    return r


# ----------------------------------------------------------------- AW02 "Virginia Creeper"-style pieces

def _hanger(name, z, width, coll):
    return [torus(f"{name}_hook", 0.03, 0.005, (0, 0, z), None, mat=toon("#B9BCC4", metallic=0.8, rough=0.3, name="hanger_metal"), rot=(math.pi / 2, 0, 0), coll=coll, outline=0),
            cylinder(f"{name}_bar", 0.009, width, (0, 0, z - 0.065), None, mat=toon("#2A2A33", rough=0.4, name="hanger_black"), rot=(0, math.pi / 2, 0), outline=0, coll=coll)]


def _labels(name, parts, coll, label_dark, label_light, tag_at, woven_at):
    if label_dark:
        parts += hang_tag(f"{name}_tag", label_dark, tag_at, coll)
    if label_light:
        parts += woven_label(f"{name}_wlabel", label_light, woven_at, (0.07, 0.024), coll=coll)


def puffer_jacket(name="puffer", color="#0E0E11", coll=None, label_dark=None, label_light=None):
    """Oversized glossy black puffer (AW02-style): square box quilting, snap placket, stand collar with a
    D-ring strap, elasticated cuffs and hem."""
    r = _root(name, coll)
    gloss = toon(color, rough=0.12, name=f"puffer_gloss_{color}")
    seam = toon(_shade(color, 0.6), rough=0.3, name="puffer_seam")
    parts = _hanger(name, 0.86, 0.52, coll)
    w, z0, z1 = 0.6, 0.14, 0.76
    parts.append(box(f"{name}_body", (w, 0.17, z1 - z0), (0, 0, (z0 + z1) / 2), None, mat=gloss, bevel=0.07, outline=0.004, coll=coll))
    cols, rows = 4, 4
    for i in range(cols):  # square quilting: puffy pads bulging between stitch lines
        for j in range(rows):
            x = -w / 2 + (i + 0.5) * w / cols
            z = z0 + (j + 0.5) * (z1 - z0) / rows
            parts.append(box(f"{name}_pad{i}{j}", (w / cols * 0.97, 0.05, (z1 - z0) / rows * 0.95), (x, -0.07, z), None, mat=gloss, bevel=0.03, outline=0, coll=coll))
    for i in range(1, rows):
        parts.append(box(f"{name}_hstitch{i}", (w, 0.004, 0.006), (0, -0.1, z0 + i * (z1 - z0) / rows), None, mat=seam, bevel=0, outline=0, coll=coll))
    for sd in (-1, 1):
        sh = box(f"{name}_shoulder{sd}", (0.27, 0.17, 0.09), (sd * 0.17, 0, 0.77), None, mat=gloss, bevel=0.045, outline=0.004, coll=coll)
        sh.rotation_euler = (0, -sd * 0.18, 0)
        parts.append(sh)
        parts.append(capsule(f"{name}_sleeve{sd}", 0.085, 0.5, (sd * 0.36, 0.0, 0.74), None, rot=(0, -sd * 0.07, 0), r2=0.075, outline=0.004, coll=coll, mat=gloss))
        for k in range(3):  # quilting lines round the sleeve
            parts.append(torus(f"{name}_slq{sd}_{k}", 0.083 - k * 0.003, 0.005, (sd * (0.365 + k * 0.009), 0.0, 0.62 - k * 0.12), None, mat=seam, coll=coll, outline=0))
        parts.append(cylinder(f"{name}_cuff{sd}", 0.058, 0.06, (sd * 0.395, 0.0, 0.2), None, mat=seam, outline=0, coll=coll))
    parts.append(box(f"{name}_hem", (w + 0.01, 0.175, 0.06), (0, 0, z0), None, mat=seam, bevel=0.02, outline=0.003, coll=coll))
    parts.append(box(f"{name}_placket", (0.05, 0.01, z1 - z0 + 0.04), (0, -0.108, (z0 + z1) / 2), None, mat=gloss, bevel=0.006, outline=0.003, coll=coll))
    for k in range(5):
        parts.append(sphere(f"{name}_snap{k}", 0.012, (0, -0.115, z0 + 0.06 + k * 0.13), (1, 0.4, 1), "#050506", outline=0, coll=coll))
    parts.append(cylinder(f"{name}_collar", 0.12, 0.11, (0, 0.0, 0.83), None, mat=gloss, outline=0.004, coll=coll))
    parts.append(box(f"{name}_strap", (0.1, 0.01, 0.025), (0.04, -0.118, 0.84), None, mat=gloss, bevel=0.004, outline=0.002, coll=coll))
    parts.append(torus(f"{name}_dring", 0.016, 0.004, (0.095, -0.12, 0.84), None, mat=toon("#6A6A70", metallic=0.6, rough=0.3), rot=(math.pi / 2, 0, 0), coll=coll, outline=0))
    _labels(name, parts, coll, label_dark, label_light, (0.27, -0.06, 0.8), (0, -0.104, 0.73))
    _own(r, *parts)
    r["height"] = 0.96
    r["hook_z"] = 0.86
    return r


def _vc_print(dark=False):
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "brand", "logos", "vc-print-dark.png" if dark else "vc-print.png")
    return os.path.normpath(p) if os.path.exists(p) else None


def _top(name, coll, body_col, sleeve_col, hook, length, sleeve_len, label_dark, label_light, print_w, print_x=0.0, print_dark=False, hood=False, vneck=False, pocket=False, allover=None):
    """Shared sweatshirt / hoodie / raglan tee body on a hanger, with the AW02 arch print on the chest
    (or, with allover=<image>, an all-over printed fabric and no chest print)."""
    r = _root(name, coll)
    if allover:
        fab = slv = toon(body_col, pattern="img:" + allover, rough=0.8, name=f"print_{allover}")
    else:
        fab = toon(body_col, pattern="fleece", rough=0.85, name=f"jersey_{body_col}")
        slv = toon(sleeve_col, pattern="fleece", rough=0.85, name=f"jersey_{sleeve_col}")
    rib = toon(_shade(body_col, 0.82), pattern="fleece", rough=0.9, name=f"rib_{body_col}")
    parts = _hanger(name, hook, 0.42, coll)
    top = hook - 0.08
    parts.append(box(f"{name}_body", (0.5, 0.1, length), (0, 0, top - length / 2), None, mat=fab, bevel=0.035, outline=0.004, coll=coll))
    for sd in (-1, 1):
        rg = box(f"{name}_raglan{sd}", (0.2, 0.102, 0.08), (sd * 0.15, 0, top - 0.02), None, mat=slv, bevel=0.03, outline=0.003, coll=coll)
        rg.rotation_euler = (0, -sd * 0.42, 0)
        parts.append(rg)
        parts.append(capsule(f"{name}_sleeve{sd}", 0.058, sleeve_len, (sd * 0.27, 0, top - 0.04), None, rot=(0, -sd * (0.08 if sleeve_len > 0.25 else 0.3), 0), r2=0.052, outline=0.004, coll=coll, mat=slv))
        if sleeve_len > 0.25:
            parts.append(cylinder(f"{name}_cuff{sd}", 0.05, 0.07, (sd * 0.31, 0, top - 0.04 - sleeve_len), None, mat=rib, rot=(0, -sd * 0.08, 0), outline=0, coll=coll))
    parts.append(box(f"{name}_hem", (0.505, 0.105, 0.06), (0, 0, top - length + 0.02), None, mat=rib, bevel=0.015, outline=0.002, coll=coll))
    if hood:
        parts.append(sphere(f"{name}_hood", 0.15, (0, 0.06, top + 0.02), (1.1, 0.75, 1.0), None, mat=fab, outline=0.004, coll=coll))
        parts.append(torus(f"{name}_hoodrim", 0.09, 0.022, (0, -0.04, top - 0.01), None, mat=rib, rot=(math.pi / 2 - 0.3, 0, 0), coll=coll, outline=0))
    else:
        parts.append(torus(f"{name}_neck", 0.075, 0.016, (0, -0.01, top + 0.005), None, mat=rib, coll=coll, outline=0))
    if vneck:
        v = box(f"{name}_vee", (0.05, 0.004, 0.05), (0, -0.052, top - 0.045), None, mat=rib, bevel=0, outline=0, coll=coll)
        v.rotation_euler = (0, math.pi / 4, 0)
        parts.append(v)
    if pocket:
        parts.append(box(f"{name}_pocket", (0.3, 0.01, 0.15), (0, -0.054, top - length + 0.14), None, mat=fab, bevel=0.03, outline=0.003, coll=coll))
    art = None if allover else _vc_print(print_dark)
    if art:
        parts.append(image_panel(f"{name}_print", art, width=print_w, loc=(print_x, -0.0525, top - 0.1 - print_w * 0.38), emission=0.85, coll=coll))
    _labels(name, parts, coll, label_dark, label_light, (0.22, -0.03, top + 0.02), (0, -0.052, top - 0.035))
    _own(r, *parts)
    r["height"] = hook + 0.04
    r["hook_z"] = hook
    return r


def vc_crewneck(name="vc_crewneck", color="#6E2230", coll=None, label_dark=None, label_light=None):
    """Washed burgundy raglan crewneck with the big arched VIRGINIA CREEPER plant print and V insert."""
    return _top(name, coll, color, color, 0.74, 0.56, 0.5, label_dark, label_light, 0.34, vneck=True)


def vc_hoodie(name="vc_hoodie", color="#6B2328", coll=None, label_dark=None, label_light=None):
    """Burgundy hoodie with a small arched VIRGINIA CREEPER print on the left chest and a kangaroo pocket."""
    return _top(name, coll, color, color, 0.76, 0.6, 0.52, label_dark, label_light, 0.14, print_x=0.11, hood=True, pocket=True)


def vc_raglan_tee(name="vc_raglan_tee", color="#7A2238", coll=None, label_dark=None, label_light=None):
    """Burgundy raglan sweat tee with short navy sleeves and a small dark arched print."""
    return _top(name, coll, color, "#1A1C2C", 0.7, 0.54, 0.18, label_dark, label_light, 0.13, print_x=0.1, print_dark=True)


def bomber_coat(name="bomber_coat", color="#8C7F55", coll=None, label_dark=None, label_light=None):
    """Long khaki bomber coat: knee-length body, ribbed collar, cuffs and hem, flap pockets, zip."""
    r = _root(name, coll)
    fab = toon(color, pattern="canvas", rough=0.6)
    rib = toon("#2A2A26", pattern="fleece", rough=0.8)
    parts = _hanger(name, 1.02, 0.46, coll)
    parts.append(box(f"{name}_body", (0.48, 0.13, 0.82), (0, 0, 0.5), None, mat=fab, bevel=0.05, outline=0.004, coll=coll))
    for sd in (-1, 1):
        sh = box(f"{name}_shoulder{sd}", (0.22, 0.13, 0.07), (sd * 0.12, 0, 0.92), None, mat=fab, bevel=0.03, outline=0.004, coll=coll)
        sh.rotation_euler = (0, -sd * 0.2, 0)
        parts.append(sh)
        parts.append(capsule(f"{name}_sleeve{sd}", 0.062, 0.6, (sd * 0.265, 0.005, 0.88), None, rot=(0, -sd * 0.06, 0), r2=0.055, outline=0.004, coll=coll, mat=fab))
        parts.append(cylinder(f"{name}_cuff{sd}", 0.056, 0.07, (sd * 0.3, 0.005, 0.25), None, mat=rib, rot=(0, -sd * 0.06, 0), outline=0, coll=coll))
        parts.append(box(f"{name}_flap{sd}", (0.13, 0.012, 0.045), (sd * 0.13, -0.068, 0.42), None, mat=toon(_shade(color, 0.85), pattern="canvas"), bevel=0.006, outline=0.003, coll=coll))
        parts.append(box(f"{name}_armpocket{sd}", (0.06, 0.01, 0.09), (sd * 0.28, -0.05, 0.7), None, mat=toon(_shade(color, 0.85), pattern="canvas"), bevel=0.006, outline=0, coll=coll))
    parts.append(box(f"{name}_collar", (0.24, 0.13, 0.06), (0, 0.005, 0.95), None, mat=rib, bevel=0.02, outline=0.003, coll=coll))
    parts.append(box(f"{name}_hem", (0.49, 0.135, 0.06), (0, 0, 0.11), None, mat=rib, bevel=0.015, outline=0.003, coll=coll))
    parts.append(box(f"{name}_zip", (0.01, 0.006, 0.78), (0, -0.068, 0.52), None, mat=_silver(), bevel=0, outline=0, coll=coll))
    _labels(name, parts, coll, label_dark, label_light, (0.22, -0.04, 0.96), (0, -0.068, 0.88))
    _own(r, *parts)
    r["height"] = 1.08
    r["hook_z"] = 1.02
    return r


CAMO = ("#4A5A3A", "#6B7A4E", "#2E3526", "#8C8A66", "#3B4A33")


def camo_sweater(name="camo_sweater", coll=None, label_dark=None, label_light=None, seed=7):
    """Chunky knit sweater in digital (pixel) camouflage, on a hanger."""
    r = _root(name, coll)
    rnd = random.Random(seed)
    base = toon(CAMO[0], pattern="fleece", rough=0.85)
    mats = [toon(c, rough=0.85, name=f"digicamo{k}") for k, c in enumerate(CAMO)]
    parts = _hanger(name, 0.7, 0.4, coll)
    parts.append(box(f"{name}_body", (0.44, 0.1, 0.5), (0, 0, 0.38), None, mat=base, bevel=0.04, outline=0.004, coll=coll))
    for sd in (-1, 1):
        parts.append(capsule(f"{name}_sleeve{sd}", 0.055, 0.46, (sd * 0.25, 0, 0.6), None, rot=(0, -sd * 0.08, 0), r2=0.048, outline=0.004, coll=coll, mat=base))
        parts.append(cylinder(f"{name}_cuff{sd}", 0.049, 0.06, (sd * 0.288, 0, 0.13), None, mat=mats[2], rot=(0, -sd * 0.08, 0), outline=0, coll=coll))
    parts.append(box(f"{name}_rib", (0.45, 0.105, 0.06), (0, 0, 0.13), None, mat=mats[2], bevel=0.015, outline=0, coll=coll))
    parts.append(torus(f"{name}_neck", 0.07, 0.018, (0, 0, 0.635), None, mat=mats[2], coll=coll, outline=0))
    px = 0.034  # pixel blocks on the front, clustered so it reads as digital camo
    for gx in range(-6, 6):
        for gz in range(0, 13):
            if rnd.random() < 0.55:
                m = mats[1 + (gx // 2 + gz // 3 + rnd.randint(0, 2)) % 4]
                parts.append(box(f"{name}_px{gx}_{gz}", (px, 0.004, px), (gx * px + px / 2, -0.051, 0.16 + gz * px), None, mat=m, bevel=0, outline=0, coll=coll))
    _labels(name, parts, coll, label_dark, label_light, (0.2, -0.03, 0.64), (0, -0.054, 0.58))
    _own(r, *parts)
    r["height"] = 0.74
    r["hook_z"] = 0.7
    return r


def bondage_pants(name="bondage_pants", color="#16161A", coll=None, label_dark=None, label_light=None):
    """Black bondage trousers on a clip hanger: straight legs, a strap joining the knees, zips and D-rings."""
    r = _root(name, coll)
    fab = toon(color, pattern="canvas", rough=0.6)
    strap = toon(_shade(color, 1.6), rough=0.5)
    parts = list(_clip_hanger(name, 1.08, 0.36, coll))
    parts.append(box(f"{name}_waist", (0.36, 0.11, 0.07), (0, 0, 1.0), None, mat=fab, bevel=0.02, outline=0.004, coll=coll))
    parts.append(box(f"{name}_seat", (0.36, 0.11, 0.2), (0, 0, 0.87), None, mat=fab, bevel=0.03, outline=0.004, coll=coll))
    for sd in (-1, 1):
        parts.append(cylinder(f"{name}_leg{sd}", 0.075, 0.82, (sd * 0.09, 0, 0.38), None, mat=fab, r2=0.08, outline=0.004, coll=coll))
        parts.append(box(f"{name}_legzip{sd}", (0.008, 0.005, 0.3), (sd * 0.09, -0.078, 0.25), None, mat=_silver(), bevel=0, outline=0, coll=coll))
        for z in (0.62, 0.2):
            parts.append(torus(f"{name}_dring{sd}{z}", 0.018, 0.004, (sd * 0.16, -0.03, z), None, mat=_silver(), rot=(math.pi / 2, 0, 0), coll=coll, outline=0))
            parts.append(box(f"{name}_tab{sd}{z}", (0.04, 0.012, 0.02), (sd * 0.15, -0.03, z + 0.025), None, mat=strap, bevel=0.003, outline=0, coll=coll))
    parts.append(box(f"{name}_kneestrap", (0.26, 0.015, 0.035), (0, -0.07, 0.48), None, mat=strap, bevel=0.005, outline=0.003, coll=coll))
    for sd in (-1, 1):
        parts.append(box(f"{name}_buckle{sd}", (0.025, 0.008, 0.035), (sd * 0.09, -0.08, 0.48), None, mat=_silver(), bevel=0.003, outline=0, coll=coll))
    parts.append(box(f"{name}_flap", (0.24, 0.012, 0.2), (0, 0.065, 0.78), None, mat=strap, bevel=0.01, outline=0.003, coll=coll))
    parts.append(sphere(f"{name}_button", 0.012, (0, -0.058, 1.0), (1, 0.4, 1), None, mat=_silver(), outline=0, coll=coll))
    _labels(name, parts, coll, label_dark, label_light, (0.17, -0.02, 1.08), (-0.1, -0.058, 1.0))
    _own(r, *parts)
    r["height"] = 1.17
    r["hook_z"] = 1.135
    return r


def hightops(name="hightops", color="#141416", coll=None, label_dark=None, label_light=None):
    """A pair of black canvas high-top sneakers: white rubber sole and toe cap, white laces, ankle patch."""
    r = _root(name, coll)
    can = toon(color, pattern="canvas", rough=0.8)
    white = toon("#F2EFE6", rough=0.5, name="rubber_white")
    parts = []
    for sd in (-1, 1):
        x = sd * 0.075
        parts.append(box(f"{name}_sole{sd}", (0.1, 0.29, 0.035), (x, 0, 0.0175), None, mat=white, bevel=0.015, outline=0.004, coll=coll))
        parts.append(box(f"{name}_stripe{sd}", (0.102, 0.292, 0.008), (x, 0, 0.03), "#1A1A1D", bevel=0.004, outline=0, coll=coll))
        parts.append(box(f"{name}_upper{sd}", (0.09, 0.24, 0.07), (x, 0.01, 0.07), None, mat=can, bevel=0.03, outline=0.004, coll=coll))
        parts.append(sphere(f"{name}_toe{sd}", 0.048, (x, -0.1, 0.045), (1, 1.1, 0.7), None, mat=white, outline=0.004, coll=coll, cut_below=-0.04))
        parts.append(cylinder(f"{name}_ankle{sd}", 0.05, 0.14, (x, 0.07, 0.16), None, mat=can, r2=0.045, outline=0.004, coll=coll))
        parts.append(cylinder(f"{name}_patch{sd}", 0.022, 0.004, (x + sd * 0.05, 0.07, 0.15), None, mat=white, rot=(0, math.pi / 2, 0), outline=0, coll=coll))
        for k in range(4):
            parts.append(box(f"{name}_lace{sd}{k}", (0.05, 0.008, 0.006), (x, -0.03 + k * 0.035, 0.108 + k * 0.012), None, mat=white, bevel=0.002, outline=0, coll=coll))
    _own(r, *parts)
    r["height"] = 0.23
    return r


def _logo_img(name):
    import os
    p = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "brand", "logos", name + ".png"))
    return p if os.path.exists(p) else None


# ---------------------------------------------------------------- Undercover 68 (photo-textured)
UC68_COLORS = ["red", "blue", "navy", "yellow", "black", "orange", "silver"]


def _photo_cloth_mat(path, name):
    """Lit fabric material from a cut-out product photo (colour + alpha), so every rip, sashiko
    stitch and the knee yarn come straight from the real piece."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Cubic"
    tex.extension = "CLIP"
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    try:
        bsdf.inputs["Specular IOR Level"].default_value = 0.2
    except Exception:
        pass
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        m.blend_method = "HASHED"
    m.use_backface_culling = False
    m.diffuse_color = (0.45, 0.52, 0.6, 1)  # Workbench boards: a denim blue
    return m


def _photo_card(name, path, height, coll, bulge=0.025):
    """A gently curved double-sided card cut to the photo's silhouette (alpha), base at z=0."""
    import bmesh
    from common import mesh_from_bm, link
    iw, ih = _image_size(path)
    width = height * iw / ih
    nx, nz = 14, 36
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for side in (-1, 1):  # -1 = front (faces -y), +1 = back (mirrored photo)
        grid = []
        for k in range(nz + 1):
            row = []
            for i in range(nx + 1):
                u = i / nx
                x = (u - 0.5) * width
                legs = abs(math.sin(u * math.pi * 2))  # two rounded legs
                y = side * 0.004 - bulge * (0.55 + 0.45 * legs) * (1 if side < 0 else -0.6)
                row.append(bm.verts.new((x, y, k / nz * height)))
            grid.append(row)
        for k in range(nz):
            for i in range(nx):
                vs = [grid[k][i], grid[k][i + 1], grid[k + 1][i + 1], grid[k + 1][i]]
                if side > 0:
                    vs = vs[::-1]
                f = bm.faces.new(vs)
                for lp in f.loops:
                    co = lp.vert.co
                    uu = co.x / width + 0.5
                    lp[uv].uv = (uu if side < 0 else 1 - uu, co.z / height)
    obj = mesh_from_bm(bm, name)
    link(obj, coll)
    obj.data.materials.append(_photo_cloth_mat(path, "photo_" + os.path.basename(path)))
    return obj, width


def uc68_jeans(name="uc68", color="red", coll=None, label_dark=None, label_light=None):
    """Undercover 68 jeans on a clip hanger: the real photographed pair (rips, sashiko, lightning bolt,
    knee yarn in the given colour) on a curved double-sided card."""
    r = _root(name, coll)
    path = _logo_img(f"uc68-{color}")
    parts = _clip_hanger(name, 1.08, 0.4, coll)
    clip = toon("#2A2A33", metallic=0.5, rough=0.35, name="hanger_clip")
    for sx in (1, -1):
        parts.append(box(f"{name}_clip{sx}", (0.034, 0.03, 0.05), (sx * 0.14, 0, 1.045), None, mat=clip, bevel=0.004, outline=0, coll=coll))
    if path:
        card, _ = _photo_card(f"{name}_card", path, 1.04, coll)
        card.location.z = 0.0
        parts.append(card)
    if label_dark:
        parts += hang_tag(f"{name}_tag", label_dark, (0.17, -0.02, 1.08), coll)
    _own(r, *parts)
    r["height"] = 1.17
    r["hook_z"] = 1.135
    return r


def uc68_flat(name="uc68_flat", color="red", coll=None, label_dark=None, label_light=None):
    """One pair of 68s laid flat (on a table or the floor), waistband away from camera."""
    r = _root(name, coll)
    path = _logo_img(f"uc68-{color}")
    if path:
        card, _ = _photo_card(f"{name}_card", path, 0.92, coll, bulge=0.01)
        card.rotation_euler = (-math.pi / 2, 0, 0)
        card.location = (0, -0.46, 0.012)
        _own(r, card)
    r["height"] = 0.03
    return r


def uc68_lineup(name="uc68_lineup", coll=None, label_dark=None, label_light=None):
    """All seven yarn colours laid side by side, knees lined up: red, blue, navy, yellow, black, orange, silver."""
    r = _root(name, coll)
    parts = []
    gap = 0.165  # two rows (4 + 3) so the whole set fits a vertical frame
    for i, c in enumerate(UC68_COLORS):
        path = _logo_img(f"uc68-{c}")
        if not path:
            continue
        row, col = (0, i) if i < 4 else (1, i - 4)
        n = 4 if row == 0 else 3
        card, _ = _photo_card(f"{name}_{c}", path, 0.36, coll, bulge=0.005)
        card.rotation_euler = (-math.pi / 2, 0, 0)
        card.location = ((col - (n - 1) / 2) * gap, 0.01 - row * 0.37, 0.01 + 0.002 * i)
        parts.append(card)
    _own(r, *parts)
    r["height"] = 0.03
    return r


def yarn_spool(name="yarn_spool", color="#C8211E", coll=None):
    """A wound ball of chunky yarn with a loose tail."""
    r = _root(name, coll)
    m = toon(color, pattern="knit", rough=0.95, scale=3.0, name=f"yarn_{color}")
    ball = sphere(f"{name}_ball", 0.045, (0, 0, 0.045), (1, 1, 0.95), None, mat=m, outline=0.003, coll=coll)
    tail = cylinder(f"{name}_tail", 0.004, 0.16, (0.06, -0.02, 0.004), None, mat=m, rot=(0, math.pi / 2, 0.3), outline=0, coll=coll)
    _own(r, ball, tail)
    r["height"] = 0.09
    return r


N9_PRINT = {"black": ("n9-tribal-black", "#2A2B30", "#0E0E10"), "grey": ("n9-tribal-grey", "#3A3A3E", "#151517"), "tan": ("n9-tribal-tan", "#C8B48C", "#C9B88F"), "green": ("n9-tribal-green", "#8A6A40", "#3A4030")}


def n9_hoodie(name="n9_hoodie", colorway="black", coll=None, label_dark=None, label_light=None):
    """Number (N)ine AW04 tribal heart camo pullover hoodie (grey/black or tan/brown)."""
    img, base, rib = N9_PRINT.get(colorway, N9_PRINT["black"])
    return _top(name, coll, rib, rib, 0.76, 0.6, 0.52, label_dark, label_light, 0, hood=True, pocket=True, allover=_logo_img(img))


def n9_longsleeve(name="n9_longsleeve", colorway="grey", coll=None, label_dark=None, label_light=None):
    """Number (N)ine tribal camo long-sleeve tee (grey/black, or the green-brown colourway)."""
    img, base, rib = N9_PRINT.get(colorway, N9_PRINT["grey"])
    return _top(name, coll, rib, rib, 0.72, 0.58, 0.5, label_dark, label_light, 0, allover=_logo_img(img))


def _n9_trousers(name, coll, img, base, length, cargo, label_dark, label_light):
    r = _root(name, coll)
    path = _logo_img(img)
    fab = toon(base, pattern="img:" + path, rough=0.75, name=f"print_{img}") if path else toon(base, pattern="canvas")
    band = toon("#1A1A1C" if "black" in img or "grey" in img else "#B8A47C", pattern="fleece", rough=0.9)
    parts = list(_clip_hanger(name, 1.08, 0.36, coll))
    parts.append(box(f"{name}_waist", (0.37, 0.11, 0.06), (0, 0, 1.0), None, mat=band if not cargo else fab, bevel=0.02, outline=0.004, coll=coll))
    parts.append(box(f"{name}_seat", (0.37, 0.11, 0.2), (0, 0, 0.87), None, mat=fab, bevel=0.03, outline=0.004, coll=coll))
    for sd in (-1, 1):
        parts.append(cylinder(f"{name}_leg{sd}", 0.078, length, (sd * 0.092, 0, 0.78 - length / 2), None, mat=fab, r2=0.085 if not cargo else 0.07, outline=0.004, coll=coll))
        if cargo:
            parts.append(box(f"{name}_cargo{sd}", (0.1, 0.03, 0.12), (sd * 0.13, -0.05, 0.55), None, mat=fab, bevel=0.012, outline=0.003, coll=coll))
            parts.append(box(f"{name}_flap{sd}", (0.1, 0.034, 0.03), (sd * 0.13, -0.052, 0.62), None, mat=fab, bevel=0.008, outline=0.003, coll=coll))
            parts.append(box(f"{name}_strap{sd}", (0.05, 0.012, 0.025), (sd * 0.1, -0.075, 0.78 - length + 0.04), "#1A1A1C", bevel=0.004, outline=0, coll=coll))
        else:
            parts.append(torus(f"{name}_rawhem{sd}", 0.083, 0.006, (sd * 0.092, 0, 0.78 - length + 0.004), "#1A1A1C", coll=coll, outline=0))
    if not cargo:
        for sd in (-1, 1):
            parts.append(cylinder(f"{name}_cord{sd}", 0.004, 0.1, (sd * 0.03, -0.06, 0.94), "#E8E4DA", outline=0, coll=coll))
    _labels(name, parts, coll, label_dark, label_light, (0.17, -0.02, 1.08), (-0.1, -0.058, 1.0))
    _own(r, *parts)
    r["height"] = 1.17
    r["hook_z"] = 1.135
    return r


def n9_shorts(name="n9_shorts", coll=None, label_dark=None, label_light=None):
    """Number (N)ine tribal heart camo sweat shorts: grey/black, raw hems, drawcord."""
    return _n9_trousers(name, coll, "n9-tribal-black", "#2A2A2E", 0.36, False, label_dark, label_light)


def n9_cargo(name="n9_cargo", coll=None, label_dark=None, label_light=None):
    """Number (N)ine AW04 tribal heart camo cargo trousers: tan/brown/black, bellows pockets, ankle straps."""
    return _n9_trousers(name, coll, "n9-tribal-tan", "#C8B48C", 0.74, True, label_dark, label_light)


def n9_slipons(name="n9_slipons", coll=None, label_dark=None, label_light=None):
    """A pair of Number (N)ine tribal camo canvas slip-ons: dark print, white rubber sole, black foxing line."""
    r = _root(name, coll)
    path = _logo_img("n9-tribal-black")
    can = toon("#1C1C20", pattern="img:" + path, rough=0.8, scale=2.2, name="print_n9_slipon") if path else toon("#1C1C20", pattern="canvas")
    white = toon("#EEEAE0", rough=0.5, name="rubber_white")
    parts = []
    for sd in (-1, 1):
        x = sd * 0.075
        parts.append(box(f"{name}_sole{sd}", (0.1, 0.29, 0.035), (x, 0, 0.0175), None, mat=white, bevel=0.015, outline=0.004, coll=coll))
        parts.append(box(f"{name}_stripe{sd}", (0.102, 0.292, 0.007), (x, 0, 0.03), "#141416", bevel=0.004, outline=0, coll=coll))
        parts.append(box(f"{name}_upper{sd}", (0.09, 0.25, 0.06), (x, 0.005, 0.063), None, mat=can, bevel=0.028, outline=0.004, coll=coll))
        parts.append(sphere(f"{name}_toe{sd}", 0.046, (x, -0.1, 0.045), (1, 1.15, 0.72), None, mat=can, outline=0.004, coll=coll, cut_below=-0.04))
        parts.append(box(f"{name}_gore{sd}", (0.06, 0.08, 0.008), (x, -0.01, 0.094), "#141416", bevel=0.004, outline=0, coll=coll))
        parts.append(box(f"{name}_insole{sd}", (0.07, 0.13, 0.006), (x, 0.06, 0.088), "#E8E4DA", bevel=0.003, outline=0, coll=coll))
    _own(r, *parts)
    r["height"] = 0.12
    return r


RACK_N9 = [("n9hoodie", "black"), ("n9cargo", None), ("n9ls", "grey"), ("n9hoodie", "tan"), ("n9shorts", None),
           ("n9ls", "green"), ("n9hoodie", "black"), ("n9cargo", None), ("n9ls", "grey")]


RACK_VC = [("puffer", "#0E0E11"), ("crew", "#6E2230"), ("hoodie", "#6B2328"), ("tee", "#7A2238"), ("bomber", "#8C7F55"),
           ("camo", None), ("crew", "#6E2230"), ("bondage", "#16161A"), ("puffer", "#0E0E11")]


RACK_ITEMS = [  # (builder, colour): mostly black skinny jeans and leather jackets, a few other washes
    ("jeans", "#24252C"), ("leather", "#17171C"), ("jeans", "#1B1C21"), ("jeans", "#2E4A7A"), ("leather", "#4A2C20"),
    ("jeans", "#24252C"), ("jeans", "#5A5D66"), ("leather", "#17171C"), ("jeans", "#1B1C21"),
]


def clothes_rack(name="rack", coll=None, seed=5, colors=None, items=None):
    """Chrome rail hung with real garments: skinny jeans on clip hangers and leather jackets."""
    r = _root(name, coll)
    rnd = random.Random(seed)
    bar_z = 1.4
    parts = [cylinder(f"{name}_bar", 0.015, 1.4, (0, 0, bar_z), "#B0B0B8", rot=(0, math.pi / 2, 0), outline=0, coll=coll)]
    for sx in (1, -1):
        parts.append(cylinder(f"{name}_post{sx}", 0.015, 1.4, (sx * 0.7, 0, 0.7), "#B0B0B8", outline=0, coll=coll))
        parts.append(box(f"{name}_foot{sx}", (0.05, 0.45, 0.03), (sx * 0.7, 0, 0.015), "#B0B0B8", bevel=0.005, outline=0, coll=coll))
    items = list(items or RACK_ITEMS)
    rnd.shuffle(items)
    n = len(items)
    for i, (kind, col) in enumerate(items):
        if colors:
            col = colors[i % len(colors)]
        if kind == "n9hoodie":
            g = n9_hoodie(f"{name}_{kind}{i}", col, coll=coll)
        elif kind == "n9ls":
            g = n9_longsleeve(f"{name}_{kind}{i}", col, coll=coll)
        elif kind == "n9cargo":
            g = n9_cargo(f"{name}_{kind}{i}", coll=coll)
        elif kind == "n9shorts":
            g = n9_shorts(f"{name}_{kind}{i}", coll=coll)
        elif kind == "camo":
            g = camo_sweater(f"{name}_{kind}{i}", coll=coll, seed=seed + i)
        else:
            fn = {"jeans": jeans_hanging, "leather": leather_jacket, "puffer": puffer_jacket, "bomber": bomber_coat, "bondage": bondage_pants,
                  "crew": vc_crewneck, "hoodie": vc_hoodie, "tee": vc_raglan_tee}[kind]
            g = fn(f"{name}_{kind}{i}", col, coll=coll)
        g["prop"] = False
        # hook ring sits over the rail; garments turned mostly side-on, like a real rack, so a bit of each front shows
        g.location = (-0.6 + i * 1.2 / (n - 1), 0, bar_z - g["hook_z"] - 0.004)
        g.rotation_euler = (0, 0, math.radians(62 + rnd.uniform(-8, 8)))
        parts.append(g)
    _own(r, *parts)
    r["height"] = 1.45
    return r


def shelf_boxes(name="shelf", coll=None, w=2.2, h=2.6, seed=6, levels=4, logo=None):
    """Warehouse rack loaded with parcels."""
    r = _root(name, coll)
    rnd = random.Random(seed)
    steel = toon("#3E5C8A", metallic=0.4, rough=0.4)
    beam = toon("#E2702B", metallic=0.2, rough=0.4)
    parts = []
    for sx in (1, -1):
        for sy in (1, -1):
            parts.append(box(f"{name}_up{sx}{sy}", (0.06, 0.06, h), (sx * w / 2, sy * 0.4, h / 2), None, mat=steel, bevel=0.004, outline=0, coll=coll))
    for i in range(levels):
        z = 0.15 + i * (h - 0.2) / levels
        for sy in (1, -1):
            parts.append(box(f"{name}_beam{i}{sy}", (w, 0.05, 0.08), (0, sy * 0.4, z), None, mat=beam, bevel=0.004, outline=0, coll=coll))
        parts.append(box(f"{name}_deck{i}", (w, 0.8, 0.02), (0, 0, z + 0.05), "#9A9AA2", bevel=0.002, outline=0, coll=coll))
        x = -w / 2 + 0.08
        while x < w / 2 - 0.3:
            bw = rnd.uniform(0.3, 0.5)
            bh = rnd.uniform(0.22, (h - 0.2) / levels - 0.12)
            c = rnd.choice(["#C98E55", "#B97D48", "#D4A06A", "#C08552"])
            parts.append(box(f"{name}_b{i}_{int(x*100)}", (bw, rnd.uniform(0.4, 0.65), bh), (x + bw / 2, 0, z + 0.06 + bh / 2), None, mat=toon(c, pattern="canvas", rough=0.85), bevel=0.006, outline=0, coll=coll))
            x += bw + rnd.uniform(0.02, 0.08)
    _own(r, *parts)
    return r


def pallet(name="pallet", coll=None, stacked=3, seed=7):
    r = _root(name, coll)
    rnd = random.Random(seed)
    wood = toon("#B98A55", pattern="wood", scale=3)
    parts = [box(f"{name}_deck", (1.2, 1.0, 0.04), (0, 0, 0.13), None, mat=wood, bevel=0.003, outline=0, coll=coll)]
    for i in range(3):
        parts.append(box(f"{name}_runner{i}", (1.2, 0.1, 0.1), (0, -0.45 + i * 0.45, 0.05), None, mat=wood, bevel=0.003, outline=0, coll=coll))
    z = 0.15
    for j in range(stacked):
        for k in range(2):
            for m in range(2):
                bw, bd, bh = 0.55, 0.45, rnd.uniform(0.28, 0.36)
                parts.append(box(f"{name}_box{j}{k}{m}", (bw, bd, bh), (-0.28 + k * 0.57, -0.23 + m * 0.47, z + bh / 2), None, mat=toon(rnd.choice(["#C98E55", "#B97D48", "#D4A06A"]), pattern="canvas", rough=0.85), bevel=0.006, outline=0, coll=coll))
        z += 0.36
    _own(r, *parts)
    return r


def conveyor(name="conveyor", length=3.0, coll=None):
    r = _root(name, coll)
    parts = [box(f"{name}_belt", (length, 0.6, 0.06), (0, 0, 0.72), "#2A2A33", bevel=0.01, outline=0, coll=coll),
             box(f"{name}_rail1", (length, 0.05, 0.1), (0, -0.33, 0.75), "#9A9AA2", bevel=0.005, outline=0, coll=coll),
             box(f"{name}_rail2", (length, 0.05, 0.1), (0, 0.33, 0.75), "#9A9AA2", bevel=0.005, outline=0, coll=coll)]
    for i in range(4):
        x = -length / 2 + 0.2 + i * (length - 0.4) / 3
        parts.append(box(f"{name}_leg{i}", (0.06, 0.55, 0.7), (x, 0, 0.35), "#9A9AA2", bevel=0.004, outline=0, coll=coll))
    _own(r, *parts)
    r["top"] = 0.75
    return r


def scale(name="scale", coll=None):
    r = _root(name, coll)
    _own(r, box(f"{name}_base", (0.4, 0.4, 0.06), (0, 0, 0.03), "#B0B0B8", bevel=0.01, outline=0, coll=coll),
         box(f"{name}_display", (0.14, 0.02, 0.06), (0, -0.2, 0.06), "#1A1A20", bevel=0.005, outline=0, coll=coll),
         plane(f"{name}_digits", 0.11, 0.035, (0, -0.212, 0.062), (math.pi / 2, 0, 0), mat=toon("#7CF2A0", emission=1.5), coll=coll))
    r["top"] = 0.06
    return r


def ring_light(name="ring_light", coll=None):
    r = _root(name, coll)
    _own(r, cylinder(f"{name}_pole", 0.012, 1.5, (0, 0, 0.75), "#2A2A33", outline=0, coll=coll),
         torus(f"{name}_ring", 0.22, 0.025, (0, 0, 1.55), None, mat=toon("#FFF8EC", emission=3.0, name="ringlight"), rot=(math.pi / 2, 0, 0), outline=0, coll=coll))
    lt = bpy.data.lights.new(f"{name}_light", "AREA")
    lt.energy = 60
    lt.size = 0.4
    lo = bpy.data.objects.new(f"{name}_light", lt)
    (coll or bpy.context.scene.collection).objects.link(lo)
    lo.location = (0, -0.05, 1.55)
    lo.rotation_euler = (math.pi / 2, 0, 0)
    _own(r, lo)
    return r


def camera_tripod(name="tripod", coll=None):
    r = _root(name, coll)
    parts = [box(f"{name}_cam", (0.16, 0.1, 0.11), (0, 0, 1.25), "#1A1A20", bevel=0.01, outline=0, coll=coll),
             cylinder(f"{name}_lens", 0.04, 0.08, (0, -0.08, 1.25), "#2A2A33", rot=(math.pi / 2, 0, 0), outline=0, coll=coll)]
    for i in range(3):
        a = i * math.tau / 3
        lg = cylinder(f"{name}_leg{i}", 0.01, 1.25, (math.sin(a) * 0.15, math.cos(a) * 0.15, 0.6), "#2A2A33", outline=0, coll=coll)
        lg.rotation_euler = (math.cos(a) * 0.25, -math.sin(a) * 0.25, 0)
        parts.append(lg)
    _own(r, *parts)
    return r


def cardboard_stack(name="stack", coll=None, seed=8):
    r = _root(name, coll)
    rnd = random.Random(seed)
    z = 0
    parts = []
    for i in range(rnd.randint(2, 4)):
        w, d, h = rnd.uniform(0.35, 0.55), rnd.uniform(0.3, 0.45), rnd.uniform(0.2, 0.32)
        b = box(f"{name}_{i}", (w, d, h), (rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04), z + h / 2), None, mat=toon(rnd.choice(["#C98E55", "#B97D48", "#D4A06A"]), pattern="canvas", rough=0.85), bevel=0.006, outline=0.003, coll=coll)
        b.rotation_euler = (0, 0, rnd.uniform(-0.2, 0.2))
        parts.append(b)
        z += h
    _own(r, *parts)
    return r


def mug(name="mug", color="#E07A5F", coll=None):
    r = _root(name, coll)
    _own(r, cylinder(f"{name}_body", 0.04, 0.09, (0, 0, 0.045), color, outline=0.002, coll=coll),
         torus(f"{name}_handle", 0.025, 0.008, (0.045, 0, 0.05), color, rot=(math.pi / 2, 0, 0), outline=0, coll=coll))
    return r


def glass(name="glass", coll=None):
    r = _root(name, coll)
    g = cylinder(f"{name}_glass", 0.045, 0.12, (0, 0, 0.06), None, mat=toon("#DDEFF5", rough=0.05, name="glass_mat"), r2=0.05, outline=0.002, coll=coll)
    g.data.materials[0].diffuse_color = (0.85, 0.93, 0.97, 0.4)
    w = cylinder(f"{name}_water", 0.042, 0.08, (0, 0, 0.042), None, mat=toon("#BFE3F0", rough=0.05, name="water_mat"), r2=0.046, outline=0, coll=coll)
    _own(r, g, w)
    return r


def pencil_cup(name="pencils", coll=None):
    r = _root(name, coll)
    parts = [cylinder(f"{name}_cup", 0.045, 0.11, (0, 0, 0.055), None, mat=toon("#B5562E", pattern="wood"), outline=0, coll=coll)]
    for i, c in enumerate(["#3E6E8E", "#E0A33A", "#C94F3D"]):
        p = cylinder(f"{name}_p{i}", 0.006, 0.2, (-0.015 + i * 0.015, 0, 0.13), c, outline=0, coll=coll)
        p.rotation_euler = (0, -0.15 + i * 0.15, 0)
        parts.append(p)
    _own(r, *parts)
    return r


def trash_bin(name="bin", coll=None):
    r = _root(name, coll)
    _own(r, cylinder(f"{name}_body", 0.16, 0.4, (0, 0, 0.2), "#4A4A55", r2=0.18, outline=0, coll=coll))
    return r


def street_lamp(name="street_lamp", coll=None):
    r = _root(name, coll)
    _own(r, cylinder(f"{name}_pole", 0.05, 3.4, (0, 0, 1.7), "#2A2A33", outline=0, coll=coll),
         sphere(f"{name}_bulb", 0.18, (0, 0, 3.5), (1, 1, 1), None, mat=toon("#FFE7B0", emission=2.0, name="streetbulb"), outline=0, coll=coll))
    return r


def tree(name="tree", coll=None, seed=9, color="#6E9B3E"):
    r = _root(name, coll)
    rnd = random.Random(seed)
    parts = [cylinder(f"{name}_trunk", 0.1, 1.6, (0, 0, 0.8), None, mat=toon("#6B4A30", pattern="wood"), r2=0.07, outline=0, coll=coll)]
    for i in range(6):
        parts.append(sphere(f"{name}_leaf{i}", rnd.uniform(0.5, 0.75), (rnd.uniform(-0.45, 0.45), rnd.uniform(-0.3, 0.3), 1.9 + rnd.uniform(-0.2, 0.6)), (1, 1, 0.85), None, mat=toon(color, pattern="fleece", rough=0.8), outline=0, coll=coll))
    _own(r, *parts)
    return r


def bench(name="bench", coll=None):
    r = _root(name, coll)
    wood = toon("#A0683A", pattern="wood", scale=3)
    parts = []
    for i in range(3):
        parts.append(box(f"{name}_slat{i}", (1.5, 0.11, 0.035), (0, -0.14 + i * 0.13, 0.42), None, mat=wood, bevel=0.005, outline=0, coll=coll))
    parts.append(box(f"{name}_back", (1.5, 0.035, 0.3), (0, 0.18, 0.65), None, mat=wood, bevel=0.005, outline=0, coll=coll))
    for sx in (1, -1):
        parts.append(box(f"{name}_leg{sx}", (0.05, 0.4, 0.42), (sx * 0.65, 0, 0.21), "#2A2A33", bevel=0.005, outline=0, coll=coll))
    _own(r, *parts)
    r["seat"] = 0.42
    return r


def ac_jeans(name="ac_jeans", back=False, coll=None, label_dark=None):
    """The Undercover "Arts and Crafts" heart jeans on a clip hanger: the photographed front on one side,
    the shredded pockets and fourth heart on the other. back=True turns the back to the camera."""
    r = _root(name, coll)
    parts = _clip_hanger(name, 1.08, 0.4, coll)
    clip = toon("#2A2A33", metallic=0.5, rough=0.35, name="hanger_clip")
    for sx in (1, -1):
        parts.append(box(f"{name}_clip{sx}", (0.034, 0.05, 0.05), (sx * 0.14, 0, 1.045), None, mat=clip, bevel=0.004, outline=0, coll=coll))
    for k, img in enumerate(("ac-heart-back", "ac-heart") if back else ("ac-heart", "ac-heart-back")):
        path = _logo_img(img)
        if path:
            card, _ = _photo_card(f"{name}_card{k}", path, 1.04, coll)
            card.location = (0, 0.02 if k else -0.02, 0)
            card.rotation_euler = (0, 0, math.pi if k else 0)
            parts.append(card)
    _own(r, *parts)
    r["height"] = 1.17
    r["hook_z"] = 1.135
    return r


def felt_heart(name="felt_heart", coll=None, color="#F0659C", s=1.0):
    """One of the hearts cut out of felt: a lopsided heart whose point curls into a little tail."""
    import bmesh
    from common import mesh_from_bm
    r = _root(name, coll)
    m = toon(color, pattern="fleece", rough=0.95, contrast=0.12, name=f"ac_felt{color}")
    bm = bmesh.new()
    full = [((16 * math.sin(a) ** 3) / 16, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in [k * 2 * math.pi / 40 for k in range(40)]]
    f = bm.faces.new([bm.verts.new((x * 0.09 * s, 0, y * 0.09 * s)) for x, y in full])
    ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0.012 * s, 0), verts=[g for g in ex["geom"] if isinstance(g, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh_from_bm(bm, name + "_h")
    from common import link
    link(o, coll)
    o.data.materials.append(m)
    parts = [o]
    for k in range(14):  # the curl
        a = math.pi * 0.5 + k / 13 * 1.55 * math.pi
        rr = 0.036 * s * (1 - 0.035 * k)
        parts.append(sphere(f"{name}_t{k}", (0.017 - 0.0006 * k) * s, (-0.012 * s + rr * math.cos(a) - 0.0 * s, 0.006 * s, -0.125 * s + rr * math.sin(a)), (1, 0.4, 1), None, mat=m, outline=0, coll=coll, segs=8))
    _own(r, *parts)
    r["height"] = 0.2 * s
    return r


def gat(name="gat", variant="white", coll=None, af1=False, arena=False, geo=False, ram=False, dunk=False, strike=False):
    """One German Army Trainer (or Air Force 1), a bit larger than life so it reads when held up to the camera."""
    import af1_shoe
    import arena_shoe
    import gat_shoe
    import dunk_shoe
    import geo_shoe
    import ram_shoe
    import strike_boot
    r = _root(name, coll)
    s = (strike_boot if strike else dunk_shoe if dunk else ram_shoe if ram else geo_shoe if geo else arena_shoe if arena else af1_shoe if af1 else gat_shoe).build(name + "_shoe", 0, coll, k=1.45, variant=variant)[0]
    s.location = (0, 0, 0)
    _own(r, s)
    r["height"] = 0.2
    return r


BUILDERS = {
    "package": lambda n, o, c: package(n, tuple(o.get("size", (0.42, 0.34, 0.3))), o.get("color", "#C98E55"), label=o.get("label"), coll=c),
    "package_small": lambda n, o, c: package(n, (0.28, 0.22, 0.18), o.get("color", "#C98E55"), label=o.get("label"), coll=c),
    "shoebox": lambda n, o, c: shoebox(n, o.get("color", "#E2552B"), coll=c),
    "sneaker": lambda n, o, c: sneaker(n, o.get("color", "#F4F1EA"), o.get("accent", "#E2552B"), coll=c),
    "hoodie_folded": lambda n, o, c: hoodie_folded(n, o.get("color", "#5ED3A5"), coll=c),
    "jacket_hanger": lambda n, o, c: jacket_hanger(n, o.get("color", "#7B2C3A"), coll=c),
    "jeans_hanging": lambda n, o, c: jeans_hanging(n, o.get("color", "#24252C"), coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "jeans_folded": lambda n, o, c: jeans_folded(n, coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "chelsea_boots": lambda n, o, c: chelsea_boots(n, o.get("color", "#18181D"), coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "puffer_jacket": lambda n, o, c: puffer_jacket(n, o.get("color", "#0E0E11"), coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "bomber_coat": lambda n, o, c: bomber_coat(n, o.get("color", "#8C7F55"), coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "camo_sweater": lambda n, o, c: camo_sweater(n, coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "bondage_pants": lambda n, o, c: bondage_pants(n, o.get("color", "#16161A"), coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "vc_crewneck": lambda n, o, c: vc_crewneck(n, o.get("color", "#6E2230"), coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "vc_hoodie": lambda n, o, c: vc_hoodie(n, o.get("color", "#6B2328"), coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "vc_raglan_tee": lambda n, o, c: vc_raglan_tee(n, o.get("color", "#7A2238"), coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "hightops": lambda n, o, c: hightops(n, o.get("color", "#141416"), coll=c),
    "n9_hoodie": lambda n, o, c: n9_hoodie(n, "black", coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "n9_hoodie_tan": lambda n, o, c: n9_hoodie(n, "tan", coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "n9_longsleeve": lambda n, o, c: n9_longsleeve(n, "grey", coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "n9_longsleeve_green": lambda n, o, c: n9_longsleeve(n, "green", coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "n9_shorts": lambda n, o, c: n9_shorts(n, coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    **{f"uc68_{col}": (lambda col: lambda n, o, c: uc68_jeans(n, col, coll=c, label_dark=o.get("label_dark")))(col) for col in UC68_COLORS},
    "uc68_flat_red": lambda n, o, c: uc68_flat(n, "red", coll=c),
    "uc68_lineup": lambda n, o, c: uc68_lineup(n, coll=c),
    **{f"af1_{v}": (lambda v: lambda n, o, c: gat(n, v, coll=c, af1=True))(v) for v in ("eyes", "plain")},
    **{f"bst_{v}": (lambda v: lambda n, o, c: gat(n, v, coll=c, strike=True))(v) for v in ("black", "denim", "tan", "blue")},
    **{f"dnk_{v}": (lambda v: lambda n, o, c: gat(n, v, coll=c, dunk=True))(v) for v in ("black", "worn", "white", "crosses")},
    **{f"rov_{v}": (lambda v: lambda n, o, c: gat(n, "v" + v, coll=c, ram=True))(v) for v in ("suede", "nylon", "leather", "bumper")},
    **{f"ram_{v}": (lambda v: lambda n, o, c: gat(n, v, coll=c, ram=True))(v) for v in ("jumbo", "low", "pony", "felt")},
    **{f"geo_{v}": (lambda v: lambda n, o, c: gat(n, v, coll=c, geo=True))(v) for v in ("black", "white", "allblack")},
    **{f"arena_{v}": (lambda v: lambda n, o, c: gat(n, v, coll=c, arena=True))(v) for v in ("black", "grey", "red", "blue", "white")},
    **{f"gat_{v}": (lambda v: lambda n, o, c: gat(n, v, coll=c))(v) for v in ("white", "black", "vintage", "graffiti")},
    "ac_jeans": lambda n, o, c: ac_jeans(n, False, coll=c),
    "ac_jeans_back": lambda n, o, c: ac_jeans(n, True, coll=c),
    "felt_heart": lambda n, o, c: felt_heart(n, coll=c, s=1.5),
    "yarn_spool": lambda n, o, c: yarn_spool(n, coll=c),
    "n9_cargo": lambda n, o, c: n9_cargo(n, coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "n9_slipons": lambda n, o, c: n9_slipons(n, coll=c),
    "leather_jacket": lambda n, o, c: leather_jacket(n, o.get("color", "#17171C"), coll=c, label_dark=o.get("label_dark"), label_light=o.get("label_light")),
    "shopping_bag": lambda n, o, c: shopping_bag(n, o.get("color", "#FF6A13"), o.get("logo"), coll=c),
    "phone": lambda n, o, c: phone(n, o.get("screen"), coll=c),
    "laptop": lambda n, o, c: laptop(n, o.get("screen"), coll=c),
    "monitor": lambda n, o, c: monitor(n, o.get("screen"), coll=c),
    "keyboard": lambda n, o, c: keyboard(n, coll=c),
    "tv": lambda n, o, c: tv(n, o.get("screen"), coll=c),
    "desk": lambda n, o, c: desk(n, o.get("color", "#8A5A3A"), coll=c),
    "chair": lambda n, o, c: chair(n, o.get("color", "#7A4A2A"), coll=c),
    "office_chair": lambda n, o, c: office_chair(n, o.get("color", "#2A2A33"), coll=c),
    "stool": lambda n, o, c: stool(n, coll=c),
    "table": lambda n, o, c: table(n, o.get("color", "#8A5A3A"), coll=c),
    "coffee_table": lambda n, o, c: coffee_table(n, coll=c),
    "counter": lambda n, o, c: counter(n, o.get("color", "#F1E6D2"), coll=c),
    "cash_register": lambda n, o, c: cash_register(n, coll=c),
    "bookshelf": lambda n, o, c: bookshelf(n, o.get("color", "#7A4A2A"), coll=c, seed=o.get("seed", 3)),
    "bed": lambda n, o, c: bed(n, o.get("color", "#3E5C8A"), coll=c),
    "sofa": lambda n, o, c: sofa(n, o.get("color", "#C46A3C"), coll=c),
    "rug": lambda n, o, c: rug(n, o.get("color", "#B83A2E"), coll=c),
    "plant": lambda n, o, c: plant(n, coll=c, size=o.get("size", 1.0), seed=o.get("seed", 1)),
    "lamp": lambda n, o, c: lamp(n, coll=c),
    "floor_lamp": lambda n, o, c: floor_lamp(n, coll=c),
    "window": lambda n, o, c: window(n, coll=c),
    "door": lambda n, o, c: door(n, o.get("color", "#5A3A28"), coll=c),
    "poster": lambda n, o, c: poster(n, o.get("image"), o.get("color", "#2B3A67"), coll=c),
    "sign": lambda n, o, c: (logo_sign(n, o["label_light"], 1.2, 0.4, backing="#0E0E10", coll=c, glow=True) if o.get("label_light")
                             else logo_sign(n, o.get("image") or o.get("logo"), coll=c)),
    "logo_sign": lambda n, o, c: logo_sign(n, o.get("logo"), coll=c),
    "mirror": lambda n, o, c: mirror(n, coll=c),
    "clothes_rack": lambda n, o, c: clothes_rack(n, coll=c, seed=o.get("seed", 5)),
    "shelf_boxes": lambda n, o, c: shelf_boxes(n, coll=c, seed=o.get("seed", 6)),
    "pallet": lambda n, o, c: pallet(n, coll=c, seed=o.get("seed", 7)),
    "conveyor": lambda n, o, c: conveyor(n, coll=c),
    "scale": lambda n, o, c: scale(n, coll=c),
    "ring_light": lambda n, o, c: ring_light(n, coll=c),
    "camera_tripod": lambda n, o, c: camera_tripod(n, coll=c),
    "cardboard_stack": lambda n, o, c: cardboard_stack(n, coll=c, seed=o.get("seed", 8)),
    "mug": lambda n, o, c: mug(n, coll=c),
    "glass": lambda n, o, c: glass(n, coll=c),
    "pencil_cup": lambda n, o, c: pencil_cup(n, coll=c),
    "trash_bin": lambda n, o, c: trash_bin(n, coll=c),
    "street_lamp": lambda n, o, c: street_lamp(n, coll=c),
    "tree": lambda n, o, c: tree(n, coll=c, seed=o.get("seed", 9)),
    "bench": lambda n, o, c: bench(n, coll=c),
}


def build(kind, name, opts=None, coll=None):
    fn = BUILDERS.get(kind)
    if fn is None:
        fn = BUILDERS["package"]
    r = fn(name, opts or {}, coll)
    r["kind"] = kind
    return r
