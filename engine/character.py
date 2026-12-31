"""Procedural, rigged 3D cartoon characters (bean-body streetwear style).

Look: big round head with a flat, drawn-on face (dot eyes, heavy lids, thick brows, tiny mouth),
chunky clumped hair, a bean-shaped body that *is* the outfit (knit sweater, puffer, varsity,
denim, leather...), thin ink-coloured "noodle" limbs, ball hands and chunky sneakers.

A character is fully determined by its appearance spec, and the random hair layout is seeded
from the character id, so the same spec always rebuilds the identical character. That is what
keeps recurring mascots visually consistent across scenes and videos.

Rig: a real Blender armature (root/hips/spine/chest/neck/head, arms, legs, feet). Body parts are
rigid meshes parented to bones (a toy-style rig: nothing to skin, nothing to tear).
Face: eyes (blink = squash), upper lids (sleepy / unimpressed), brows and a mouth mesh with
shape keys (open / wide / round / smile / frown / grin) for lip sync and expressions.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

from common import (glitter_mat, clawmark_mat, add_outline, hex_rgb, box, capsule, cone, cylinder, link, mesh_from_bm,
                    parent_to_bone, sphere, toon, torus)

INK = "#1D1620"

DEFAULT = {
    "species": "human",          # human | robot | box
    "bodyType": "average",       # slim | average | stocky | tall | kid | lanky
    "skinTone": "#F3E3D3",
    "hairStyle": "messy",        # messy | spiky | buzz | curly | afro | puffs | buns | long | bob | braids | slick | mohawk | locs | twists | dreads | bald
    "hairColor": "#3B2418",
    "browColor": "",             # defaults to a darker hair colour
    "eyeStyle": "dot",           # dot | round
    "top": "sweater",            # sweater | hoodie | puffer | varsity | denim_jacket | leather_jacket | tee | tracksuit | overshirt | trench | flannel | windbreaker | jersey
    "topPattern": "",            # override fabric: camo | plaid | stripes | denim | leather | knit ...
    "layer": "",                 # vest = puffer vest worn over the top
    "layerColor": "#1E1E24",
    "topColor": "#4F7A3A",
    "topColor2": "",             # sleeves / panels (varsity sleeves...)
    "innerColor": "#F4F1EA",     # shirt under open jackets
    "accentColor": "#F4F1EA",
    "topGraphic": "",            # image printed on the chest (absolute path), e.g. a collection graphic
    "topPrint": "",              # all-over printed fabric for the top (absolute image path), e.g. a camo
    "bottomPrint": "",           # all-over printed fabric for the trousers
    "bottomPhoto": "",           # a cut-out product photo of the trousers (abs path, with a .legs.json crop file next to it)
    "bottom": "sticks",          # sticks | baggy_jeans | cargo | joggers | shorts | skirt | wide_trousers
    "bottomColor": "#2E3A59",
    "bottomPattern": "",         # override fabric: camo | plaid | stripes ...
    "shoes": "chunky",           # chunky | hightops | runners | boots | slides | shearling_boots | future | gat | af1 | arena | ramones | geobasket | dunk | strike
    "shoeColor": "#F4F1EA",
    "shoeColor2": "#E2552B",
    "soleColor": "#FAFAF7",
    "accessories": [],           # see ACCESSORIES
    "metal": "gold",             # gold | silver (chains, rings, watch...)
    "hatColor": "",
    "gearColor": "#1F1F27",
    "limbColor": INK,
    "bodyColor": "#C9D2DE",      # robot / box body colour
    "screenColor": "#151B2A",
    "glowColor": "#6CF0FF",
}

TOPS = {
    # surface pattern, long sleeves
    "sweater": ("knit", False),
    "hoodie": ("fleece", True),
    "puffer": ("puffer", True),
    "varsity": ("fleece", True),
    "denim_jacket": ("denim", True),
    "leather_jacket": ("leather", True),
    "tee": ("canvas", False),
    "tracksuit": ("fleece", True),
    "overshirt": ("cord", True),
    "trench": ("canvas", True),
    "flannel": ("plaid", True),
    "windbreaker": ("canvas", True),
    "jersey": ("canvas", False),
}
PATTERNS = ["camo", "plaid", "stripes", "denim", "leather", "knit", "fleece", "cord", "canvas", "glitter", "clawmark"]
BOLD = {"camo": 0.5, "plaid": 0.45, "stripes": 0.55}
ACCESSORIES = ["chain", "chain_silver", "chains", "pendant", "sunglasses", "glasses", "goggles", "beanie", "bucket_hat", "cap",
               "cap_back", "durag", "headband", "headphones", "earrings", "stud", "bandana", "scarf", "watch", "rings", "bracelet",
               "crossbody", "backpack", "tote", "belt", "studded_belt", "wallet_chain", "socks",
               "felt_cap", "felt_hat", "felt_fur"]
OPEN_FRONT = {"puffer", "varsity", "denim_jacket", "leather_jacket", "tracksuit", "overshirt", "trench", "flannel"}
HATS = {"beanie", "cap", "cap_back", "bucket_hat", "durag", "felt_cap", "felt_hat"}

BODY = {
    #            height, width, head, leg
    "slim":    (1.00, 0.88, 1.00, 1.05),
    "average": (1.00, 1.00, 1.00, 1.00),
    "stocky":  (0.96, 1.18, 1.03, 0.92),
    "tall":    (1.10, 0.97, 0.98, 1.15),
    "kid":     (0.78, 0.92, 1.06, 0.80),
    "lanky":   (1.12, 0.84, 0.98, 1.22),
}


def shade(hexc, k):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % (int(min(255, r * k)), int(min(255, g * k)), int(min(255, b * k)))


def spec_with_defaults(spec):
    s = dict(DEFAULT)
    s.update({k: v for k, v in (spec or {}).items() if v not in (None, "")})
    if s["bodyType"] not in BODY:
        s["bodyType"] = "average"
    if s["top"] not in TOPS:
        s["top"] = "sweater"
    if not s["topColor2"]:
        s["topColor2"] = s["topColor"]
    if not s["hatColor"]:
        s["hatColor"] = shade(s["topColor"], 0.75)
    s["accessories"] = list(s.get("accessories") or [])
    if s["topPattern"] not in PATTERNS:
        s["topPattern"] = ""
    if s["bottomPattern"] not in PATTERNS:
        s["bottomPattern"] = ""
    return s


def fabric(s, part):
    """(pattern, contrast) for the top or bottom, honouring the pattern override."""
    if part == "top" and s.get("topPrint"):
        return "img:" + s["topPrint"] + "|1.6", 0
    if part != "top" and s.get("bottomPrint"):
        return "img:" + s["bottomPrint"] + "|1.6", 0
    if part == "top":
        pat = s["topPattern"] or TOPS[s["top"]][0]
    else:
        pat = s["bottomPattern"] or PANTS.get(s["bottom"], ("canvas",))[0]
    return pat, BOLD.get(pat, 0.25)


def metal_mat(s):
    if s.get("metal") == "silver":
        return toon("#D9DCE2", metallic=1.0, rough=0.2, name="silver")
    return toon("#E3B341", metallic=1.0, rough=0.25, name="gold")


def proportions(s):
    h, w, hs, leg = BODY[s["bodyType"]]
    P = {"w": w, "h": h}
    P["ankle"] = 0.075 * h
    P["knee"] = P["ankle"] + 0.18 * h * leg
    P["hipJ"] = P["knee"] + 0.2 * h * leg
    P["bodyBottom"] = P["hipJ"] - 0.07 * h
    P["bodyH"] = 0.6 * h
    P["bodyTop"] = P["bodyBottom"] + P["bodyH"]
    P["bodyR"] = 0.225 * w
    P["hips"] = P["hipJ"] + 0.04
    P["chest"] = P["bodyBottom"] + P["bodyH"] * 0.55
    P["neck"] = P["bodyTop"] - 0.03
    P["headR"] = 0.30 * hs
    P["headZ"] = P["neck"] + P["headR"] * 0.9
    P["shoulderX"] = P["bodyR"] * 0.88
    P["shoulderZ"] = P["bodyBottom"] + P["bodyH"] * 0.74
    P["upperArm"] = 0.2 * h
    P["foreArm"] = 0.2 * h
    P["hipX"] = 0.08 * w
    P["limbR"] = 0.021
    P["height"] = P["headZ"] + P["headR"]
    return P


def egg_k(z):
    """Bean profile: radius multiplier at local height z in -1..1 (wider bottom, rounder top)."""
    return 1 + 0.12 * (-z) - 0.18 * max(0.0, z) ** 3


def egg(name, R, H, depth, center, color=None, mat=None, coll=None, outline=0.01, segs=40):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=1)
    for v in bm.verts:
        k = egg_k(v.co.z)
        v.co.x *= R * k
        v.co.y *= R * k * depth
        v.co.z *= H / 2
    obj = mesh_from_bm(bm, name)
    obj.location = center
    link(obj, coll)
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.materials.append(mat or toon(color))
    if outline:
        add_outline(obj, outline)
    return obj


def _mouth_mesh(name, w, coll, color, emission=0.0):
    """Mouth = small dark lens with shape keys for visemes and expressions."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= 0.014
        v.co.z *= 0.005
    obj = mesh_from_bm(bm, name)
    link(obj, coll)
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.materials.append(toon(color, emission=emission, rough=0.4))
    obj.shape_key_add(name="Basis")

    def shape(key, fn):
        sk = obj.shape_key_add(name=key, from_mix=False)
        sk.value = 0.0
        sk.slider_min = -0.5
        sk.slider_max = 1.5
        for i, v in enumerate(obj.data.vertices):
            sk.data[i].co = fn(v.co.copy())

    zn = lambda c: c.z / 0.005
    xn = lambda c: c.x / w
    shape("open", lambda c: Vector((c.x * 0.8, c.y, zn(c) * w * 0.55 - w * 0.12)))
    shape("wide", lambda c: Vector((c.x * 1.3, c.y, zn(c) * w * 0.25)))
    shape("round", lambda c: Vector((c.x * 0.5, c.y, zn(c) * w * 0.42)))
    shape("smile", lambda c: Vector((c.x * 1.1, c.y, c.z * 1.3 + w * 0.42 * xn(c) ** 2 - w * 0.1)))
    shape("frown", lambda c: Vector((c.x * 0.9, c.y, c.z - w * 0.35 * xn(c) ** 2 + w * 0.12)))
    shape("grin", lambda c: Vector((c.x * 1.2, c.y, (zn(c) * w * 0.4 if zn(c) < 0 else zn(c) * 0.004) + w * 0.38 * xn(c) ** 2)))
    return obj


class Character:
    def __init__(self, cid, spec, coll):
        self.id = cid
        self.spec = spec_with_defaults(spec)
        self.P = proportions(self.spec)
        self.coll = coll
        self.eyes = []
        self.pupils = []
        self.lids = []
        self.brows = []
        self.mouth = None
        self.parts = {}
        self.rig = None
        self.rnd = random.Random(sum(ord(ch) * (i + 1) for i, ch in enumerate(cid)))
        self.dims = (self.P["headR"],) * 3
        self.head_center = Vector((0, 0, self.P["headZ"]))

    def attach(self, obj, bone):
        parent_to_bone(obj, self.rig, bone)
        self.parts.setdefault(bone, []).append(obj)
        return obj

    def head_point(self, d, lift=0.0):
        """Point on the head ellipsoid in direction d (from the head centre), pushed out by lift."""
        Rx, Ry, Rz = self.dims
        d = Vector(d).normalized()
        t = 1.0 / math.sqrt((d.x / Rx) ** 2 + (d.y / Ry) ** 2 + (d.z / Rz) ** 2)
        return self.head_center + d * (t + lift)


def _bones(rig, P):
    arm = rig.data
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones

    def bone(name, head, tail, parent=None, connect=False):
        b = eb.new(name)
        b.head, b.tail, b.roll = head, tail, 0
        if parent:
            b.parent = eb[parent]
            b.use_connect = connect
        return b

    bone("root", (0, 0, 0), (0, 0, 0.2))
    bone("hips", (0, 0, P["hipJ"]), (0, 0, P["hips"] + 0.06), "root")
    bone("spine", (0, 0, P["hips"] + 0.06), (0, 0, P["chest"]), "hips", True)
    bone("chest", (0, 0, P["chest"]), (0, 0, P["neck"]), "spine", True)
    bone("neck", (0, 0, P["neck"]), (0, 0, P["neck"] + 0.05), "chest", True)
    bone("head", (0, 0, P["neck"] + 0.05), (0, 0, P["height"]), "neck", True)
    for side, sign in (("L", 1), ("R", -1)):
        x = P["shoulderX"] * sign
        sz = P["shoulderZ"]
        e = sz - P["upperArm"]
        wr = e - P["foreArm"]
        bone(f"upper_arm.{side}", (x, 0, sz), (x, 0, e), "chest")
        bone(f"forearm.{side}", (x, 0, e), (x, 0, wr), f"upper_arm.{side}", True)
        bone(f"hand.{side}", (x, 0, wr), (x, 0, wr - 0.07), f"forearm.{side}", True)
        hx = P["hipX"] * sign
        bone(f"thigh.{side}", (hx, 0, P["hipJ"]), (hx, 0, P["knee"]), "hips")
        bone(f"shin.{side}", (hx, 0, P["knee"]), (hx, 0, P["ankle"]), f"thigh.{side}", True)
        bone(f"foot.{side}", (hx, 0, P["ankle"]), (hx, -0.12, 0.02), f"shin.{side}", True)
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"


def build(cid, spec, coll=None):
    s = spec_with_defaults(spec)
    if coll is None:
        coll = bpy.data.collections.new(f"char_{cid}")
        bpy.context.scene.collection.children.link(coll)
    ch = Character(cid, s, coll)
    arm = bpy.data.armatures.new(f"{cid}_rig")
    arm.display_type = "STICK"
    rig = bpy.data.objects.new(f"{cid}_rig", arm)
    rig.show_in_front = True
    coll.objects.link(rig)
    ch.rig = rig
    rig["litbuy_character"] = cid
    _bones(rig, ch.P)
    if s["species"] == "robot":
        _robot(ch)
    elif s["species"] == "box":
        _boxbody(ch)
    else:
        _body(ch)
        _arms(ch)
        _legs(ch)
        _head(ch)
        _hair(ch)
        _accessories(ch)
    rig["height"] = ch.P["height"]
    rig["eye_height"] = ch.head_center.z
    return ch


# ================================================================ body / outfit

def _chest_print(ch, path, z, front, R):
    """A flat printed graphic on the chest, sized to the torso and tilted to sit on the curve."""
    import os
    from common import image_mat
    if not os.path.exists(path):
        return
    mat, img = image_mat(path, f"{ch.id}_print_mat", emission=0.85)
    w = R * 1.05
    h = w * img.size[1] / max(1, img.size[0])
    bm = bmesh.new()
    nx, nz = 12, 6  # subdivided so it can wrap the body's curve
    verts = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / nz
            x = (u - 0.5) * w
            zz = z + (v - 0.5) * h
            # wrap around the egg: push back toward the surface as it moves sideways
            yy = front(zz) - 0.006 + (x * x) / (R * 1.6)
            row.append(bm.verts.new((x, yy, zz)))
        verts.append(row)
    uv = bm.loops.layers.uv.new()
    for j in range(nz):
        for i in range(nx):
            f = bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
            for loop, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (a / nx, b / nz)
    me = bpy.data.meshes.new(f"{ch.id}_print")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(f"{ch.id}_print", me)
    ch.coll.objects.link(ob)
    me.materials.append(mat)
    ch.attach(ob, "chest")


def _body(ch):
    P, s, c = ch.P, ch.spec, ch.coll
    top = s["top"]
    pattern, contrast = fabric(s, "top")
    col, col2, acc = s["topColor"], s["topColor2"], s["accentColor"]
    R, H = P["bodyR"], P["bodyH"]
    bottom = P["bodyBottom"]
    if top == "trench":
        bottom -= 0.12
        H += 0.12
    if top == "puffer":
        R *= 1.08
    cz = bottom + H / 2
    ch.attach(egg(f"{ch.id}_body", R, H, 0.84, (0, 0, cz), mat=toon(col, pattern=pattern, contrast=contrast), coll=c), "chest")

    def zl(z):
        return (z - cz) / (H / 2)

    def radius(z):
        q = max(-0.999, min(0.999, zl(z)))
        return R * egg_k(q) * math.sqrt(1 - q * q)

    def front(z, k=1.0):
        return -radius(z) * 0.84 * k

    def ring(name, z, r, mat, bone="chest", outline=0.0, thick=0.02):
        o = torus(name, radius(z) * r, thick, (0, 0, z), mat=mat, coll=c, outline=outline)
        o.scale = (1, 0.84, 1)
        ch.attach(o, bone)
        return o

    neck_z = bottom + H - 0.035
    if top in ("sweater", "tee"):
        # shirt collar peeking out of the neckline, like the reference's sweater
        ch.attach(torus(f"{ch.id}_collar", R * 0.4, 0.022, (0, 0, neck_z), s["innerColor"] if top == "sweater" else shade(col, 0.85), coll=c), "chest")
    if top == "sweater":
        ring(f"{ch.id}_hem", bottom + 0.05, 0.99, toon(shade(col, 0.85), pattern="rib"), "spine")
    if s.get("topGraphic"):
        _chest_print(ch, s["topGraphic"], bottom + H * 0.62, front, R)
    if top == "tee" and s.get("accentColor") != s.get("topColor"):  # same colour twice = a plain tee
        z = bottom + H * 0.6
        ch.attach(sphere(f"{ch.id}_graphic", R * 0.28, (0, front(z) + 0.012, z), (1, 0.12, 1), acc, coll=c, outline=0), "chest")
        ch.attach(cone(f"{ch.id}_graphic2", R * 0.16, 0.02, (0, front(z) - 0.004, z), shade(acc, 0.55), rot=(math.pi / 2, 0, 0), coll=c, outline=0), "chest")
    if top == "hoodie":
        hood = sphere(f"{ch.id}_hood", R * 0.62, (0, R * 0.42, bottom + H - 0.02), (1.15, 0.55, 0.65), None, mat=toon(col, pattern=pattern) if s.get("topPrint") else toon(shade(col, 0.95), pattern="fleece"), coll=c)
        hood.rotation_euler = (0.6, 0, 0)
        ch.attach(hood, "chest")
        z = bottom + H * 0.3
        ch.attach(box(f"{ch.id}_pocket", (R * 1.0, 0.03, H * 0.2), (0, front(z) + 0.012, z), None, mat=toon(col, pattern=pattern) if s.get("topPrint") else toon(shade(col, 0.92), pattern="fleece"), bevel=0.03, coll=c, outline=0.004), "spine")
        for sign in (1, -1):
            z0 = bottom + H - 0.14
            ch.attach(cylinder(f"{ch.id}_string{sign}", 0.006, 0.13, (0.045 * sign, front(z0) - 0.008, z0), acc, coll=c, outline=0), "chest")
        ring(f"{ch.id}_hem", bottom + 0.05, 0.99, toon(shade(col, 0.88), pattern="rib"), "spine")
    if top == "puffer":
        pm = toon(col, pattern="puffer")
        seam = toon(shade(col, 0.6), rough=0.5)
        for i in range(4):
            ring(f"{ch.id}_puff{i}", cz + (-0.62 + i * 0.4) * H / 2, 0.97, seam, thick=0.009)
        ch.attach(torus(f"{ch.id}_collar", R * 0.45, 0.05, (0, 0, neck_z), mat=pm, coll=c), "chest")
    if top in OPEN_FRONT:
        # open front: the shirt underneath shows through a narrow slice
        inner_col = shade(col, 0.82) if top in ("tracksuit", "puffer") else s["innerColor"]
        ch.attach(egg(f"{ch.id}_inner", R * 0.2, H * 0.86, 4.2 * 0.84, (0, 0, cz + H * 0.05), inner_col, coll=c, outline=0.004), "chest")
    if top == "varsity":
        rib = toon(acc, pattern="rib")
        ch.attach(torus(f"{ch.id}_collar", R * 0.44, 0.03, (0, 0, neck_z), mat=rib, coll=c), "chest")
        ring(f"{ch.id}_hem", bottom + 0.045, 1.0, rib, "spine")
        z = bottom + H * 0.62
        x = R * 0.48
        patch = cylinder(f"{ch.id}_patch", R * 0.17, 0.015, (x, front(z, 0.8) - 0.012, z), acc, coll=c, outline=0.003)
        patch.rotation_euler = (math.pi / 2, 0, 0.45)
        ch.attach(patch, "chest")
        _letter(ch, s.get("initial") or ch.id[0].upper(), (x, front(z, 0.8) - 0.024, z), R * 0.24, col2 if col2 != col else shade(col, 0.6), 0.45)
    if top == "denim_jacket":
        dm = toon(shade(col, 0.9), pattern="denim")
        ch.attach(torus(f"{ch.id}_collar", R * 0.48, 0.035, (0, 0, neck_z), mat=dm, coll=c), "chest")
        for sign in (1, -1):
            z = bottom + H * 0.66
            x = R * 0.45 * sign
            fl = box(f"{ch.id}_flap{sign}", (R * 0.38, 0.02, 0.05), (x, front(z, 0.86) - 0.012, z), None, mat=dm, bevel=0.012, coll=c, outline=0.003)
            fl.rotation_euler = (0, 0, -0.35 * sign)
            ch.attach(fl, "chest")
            ch.attach(sphere(f"{ch.id}_btn{sign}", 0.012, (x, front(z, 0.86) - 0.03, z - 0.01), (1, 1, 1), "#C9A24A", coll=c, outline=0), "chest")
        ring(f"{ch.id}_hem", bottom + 0.05, 1.0, dm, "spine")
    if top == "leather_jacket":
        lm = toon(col, pattern="leather")
        for sign in (1, -1):
            z = bottom + H * 0.82
            lap = box(f"{ch.id}_lapel{sign}", (R * 0.42, 0.025, R * 0.5), (R * 0.22 * sign, front(z, 0.85) - 0.01, z), None, mat=lm, bevel=0.015, coll=c, outline=0.004)
            lap.rotation_euler = (0.25, 0.0, 0.5 * sign)
            ch.attach(lap, "chest")
        ch.attach(box(f"{ch.id}_zip", (0.012, 0.012, H * 0.6), (R * 0.18, front(cz) - 0.006, cz - H * 0.05), None, mat=toon("#C8C8CC", metallic=1.0, rough=0.25, name="chrome"), bevel=0, coll=c, outline=0), "chest")
        ring(f"{ch.id}_hem", bottom + 0.05, 1.0, lm, "spine")
    if top == "tracksuit":
        for sign in (1, -1):
            ch.attach(egg(f"{ch.id}_stripe{sign}", R * 0.06, H * 0.9, 1.0, (R * 0.98 * sign, 0, cz), acc, coll=c, outline=0), "chest")
        ch.attach(torus(f"{ch.id}_collar", R * 0.42, 0.03, (0, 0, neck_z), col2, coll=c), "chest")
    if top == "trench":
        ring(f"{ch.id}_belt", cz - H * 0.05, 1.0, toon(shade(col, 0.8)), "spine")
        ch.attach(torus(f"{ch.id}_collar", R * 0.5, 0.04, (0, 0, neck_z), shade(col, 0.92), coll=c), "chest")
    if top == "overshirt":
        ch.attach(torus(f"{ch.id}_collar", R * 0.46, 0.03, (0, 0, neck_z), shade(col, 0.88), coll=c), "chest")
    if top == "flannel":
        fm = toon(col, pattern=pattern, contrast=contrast)
        ch.attach(torus(f"{ch.id}_collar", R * 0.47, 0.032, (0, 0, neck_z), mat=fm, coll=c), "chest")
        for sign in (1, -1):
            z = bottom + H * 0.66
            pk = box(f"{ch.id}_fpocket{sign}", (R * 0.32, 0.02, 0.07), (R * 0.45 * sign, front(z, 0.86) - 0.012, z), None, mat=fm, bevel=0.01, coll=c, outline=0.003)
            ch.attach(pk, "chest")
    if top == "windbreaker":
        # colour-blocked shell: contrasting yoke + half zip
        yoke = egg(f"{ch.id}_yoke", R * 0.985, H * 0.26, 0.84, (0, 0, bottom + H * 0.74), mat=toon(col2 if col2 != col else acc, pattern="canvas", rough=0.3), coll=c, outline=0.004)
        ch.attach(yoke, "chest")
        ch.attach(torus(f"{ch.id}_collar", R * 0.45, 0.04, (0, 0, neck_z), mat=toon(shade(col, 0.9), rough=0.3), coll=c), "chest")
        ch.attach(box(f"{ch.id}_zip", (0.012, 0.012, H * 0.3), (0, front(bottom + H * 0.8) - 0.008, bottom + H * 0.8), None, mat=toon("#C8C8CC", metallic=1.0, rough=0.25, name="chrome"), bevel=0, coll=c, outline=0), "chest")
        ring(f"{ch.id}_hem", bottom + 0.05, 1.0, toon(shade(col, 0.8)), "spine")
    if top == "jersey":
        trim = toon(acc)
        ch.attach(torus(f"{ch.id}_collar", R * 0.42, 0.026, (0, 0, neck_z), mat=trim, coll=c), "chest")
        for sign in (1, -1):
            ch.attach(egg(f"{ch.id}_side{sign}", R * 0.07, H * 0.85, 1.0, (R * 0.97 * sign, 0, cz - H * 0.04), acc, coll=c, outline=0), "chest")
        ring(f"{ch.id}_hem", bottom + 0.05, 1.0, trim, "spine")
    acc_set = set(s["accessories"])
    if acc_set & {"belt", "studded_belt"}:
        # sits on the hem line and follows the body's own profile (no floating hoop)
        silver = toon("#D9DCE2", metallic=1.0, rough=0.2, name="silver")
        bz = bottom + 0.045
        ring(f"{ch.id}_belt", bz, 1.015, toon("#141414", pattern="leather"), "spine", thick=0.017)
        ch.attach(box(f"{ch.id}_buckle", (0.075, 0.018, 0.05), (0, front(bz) - 0.012, bz), None, mat=silver, bevel=0.012, coll=c, outline=0.003), "spine")
        ch.attach(box(f"{ch.id}_buckle_in", (0.04, 0.02, 0.022), (0, front(bz) - 0.016, bz), "#141414", bevel=0.006, coll=c, outline=0), "spine")
        if "studded_belt" in acc_set:
            for i in range(10):
                a = (i - 4.5) * 0.24
                if abs(a) < 0.3:
                    continue
                rr = radius(bz) * 1.03
                ch.attach(sphere(f"{ch.id}_stud{i}", 0.008, (math.sin(a) * rr, -math.cos(a) * rr * 0.84, bz), (1, 1, 1), None, mat=silver, coll=c, outline=0, segs=8), "spine")
    if s.get("layer") == "vest":
        lc = s.get("layerColor") or "#1E1E24"
        vm = toon(lc, pattern="puffer")
        ch.attach(egg(f"{ch.id}_vest", R * 1.12, H * 0.86, 0.84, (0, 0, cz + H * 0.05), mat=vm, coll=c), "chest")
        seam = toon(shade(lc, 0.6), rough=0.5)
        for i in range(3):
            ring(f"{ch.id}_vpuff{i}", cz + (-0.45 + i * 0.42) * H / 2, 1.1, seam, thick=0.009)
        ch.attach(egg(f"{ch.id}_vgap", R * 0.18, H * 0.8, 4.2 * 0.84, (0, -0.012, cz + H * 0.07), s["topColor"], coll=c, outline=0.004), "chest")
        ch.attach(torus(f"{ch.id}_vcollar", R * 0.47, 0.05, (0, 0, neck_z), mat=vm, coll=c), "chest")


def _letter(ch, text, loc, size, color, rz=0.0):
    cu = bpy.data.curves.new(f"{ch.id}_letter", "FONT")
    cu.body = text[:1]
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.size = size
    cu.extrude = 0.006
    o = bpy.data.objects.new(f"{ch.id}_letter", cu)
    o.location = loc
    o.rotation_euler = (math.pi / 2, 0, rz)
    ch.coll.objects.link(o)
    cu.materials.append(toon(color))
    ch.attach(o, "chest")


def _arms(ch):
    P, s, c = ch.P, ch.spec, ch.coll
    top = s["top"]
    long_sleeve = TOPS[top][1]
    pattern, contrast = fabric(s, "top")
    sleeve = s["topColor2"]
    ink = s["limbColor"]
    smat = toon(sleeve, pattern=pattern if top != "varsity" else "leather", contrast=contrast)
    for side, sign in (("L", 1), ("R", -1)):
        x = P["shoulderX"] * sign
        sz = P["shoulderZ"]
        e = sz - P["upperArm"]
        wr = e - P["foreArm"]
        if long_sleeve:
            sr = 0.065 if top == "puffer" else 0.05
            ch.attach(capsule(f"{ch.id}_sleeve_u_{side}", sr, P["upperArm"], (x, 0, sz), None, coll=c, r2=sr * 0.88, outline=0.006, mat=smat), f"upper_arm.{side}")
            ch.attach(capsule(f"{ch.id}_sleeve_f_{side}", sr * 0.86, P["foreArm"] - 0.02, (x, 0, e), None, coll=c, r2=sr * 0.8, outline=0.006, mat=smat), f"forearm.{side}")
            cuff_col = s["accentColor"] if top in ("varsity", "tracksuit") else shade(sleeve, 0.85)
            ch.attach(torus(f"{ch.id}_cuff_{side}", sr * 0.75, 0.016, (x, 0, wr + 0.03), cuff_col, coll=c, outline=0), f"forearm.{side}")
            if top == "tracksuit":
                ch.attach(capsule(f"{ch.id}_slstripe_{side}", 0.012, P["upperArm"] - 0.02, (x + sr * 0.92 * sign, 0, sz - 0.01), s["accentColor"], coll=c, outline=0), f"upper_arm.{side}")
                ch.attach(capsule(f"{ch.id}_slstripe2_{side}", 0.011, P["foreArm"] - 0.04, (x + sr * 0.8 * sign, 0, e), s["accentColor"], coll=c, outline=0), f"forearm.{side}")
        else:
            if top in ("tee", "jersey"):
                ch.attach(capsule(f"{ch.id}_sleeve_u_{side}", 0.055, 0.07, (x, 0, sz), None, coll=c, r2=0.05, outline=0.006, mat=smat), f"upper_arm.{side}")
            ch.attach(capsule(f"{ch.id}_uarm_{side}", P["limbR"], P["upperArm"], (x, 0, sz), ink, coll=c, outline=0), f"upper_arm.{side}")
            ch.attach(capsule(f"{ch.id}_farm_{side}", P["limbR"], P["foreArm"], (x, 0, e), ink, coll=c, outline=0), f"forearm.{side}")
        ch.attach(sphere(f"{ch.id}_hand_{side}", 0.042, (x, -0.004, wr - 0.025), (1, 0.95, 1.05), None, mat=toon(ink, rough=0.3), coll=c, outline=0), f"hand.{side}")
        ch.attach(sphere(f"{ch.id}_handglint_{side}", 0.009, (x - 0.012 * sign, -0.04, wr - 0.012), (1, 1, 1), None, mat=toon("#FFFFFF", emission=1.5, name="glint"), coll=c, outline=0), f"hand.{side}")


PANTS = {
    # pattern, thigh radius, ankle radius
    "baggy_jeans": ("denim", 0.07, 0.07),
    "cargo": ("canvas", 0.068, 0.064),
    "joggers": ("fleece", 0.058, 0.045),
    "wide_trousers": ("canvas", 0.07, 0.085),
    "shorts": ("canvas", 0.068, 0.0),
    "stacked_jeans": ("denim", 0.052, 0.058),
}


def _photo_leg_mat(path, side, seg, r, thighL, shinL):
    """The real pair's photo projected onto one trouser segment: the front shows that leg's rips,
    sashiko and knee yarn; the back fades to the pair's own denim colour."""
    import json, os
    legs = path.replace(".png", "-legs.png")
    meta_p = path.replace(".png", ".legs.json")
    if not (os.path.exists(legs) and os.path.exists(meta_p)):
        return None
    key = f"photoleg_{os.path.basename(path)}_{side}_{seg}_{r:.3f}_{thighL:.3f}_{shinL:.3f}"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    M = json.load(open(meta_p))
    W, H = M["W"], M["H"]
    x0, x1 = M["imgRight" if side == "L" else "imgLeft"][seg]  # screen right = the photo's right leg
    # photo rows per segment: the shin's top quarter tucks under the thigh, so its crop starts high
    # enough that the knee yarn lands in the visible part
    top, bot = M["thighRows"] if seg == "thigh" else M["shinRows"]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])

    def madd(inp, a, b):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = "MULTIPLY_ADD"
        nt.links.new(inp, n.inputs[0])
        n.inputs[1].default_value = a
        n.inputs[2].default_value = b
        return n.outputs[0]
    u = madd(sep.outputs["X"], (x1 - x0) / W, x0 / W)
    v = madd(sep.outputs["Z"], (bot - top) / H, 1 - bot / H)
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(u, comb.inputs["X"])
    nt.links.new(v, comb.inputs["Y"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(legs, check_existing=True)
    tex.extension = "EXTEND"
    tex.interpolation = "Cubic"
    nt.links.new(comb.outputs[0], tex.inputs["Vector"])
    # front vs back: object-space normal y (-1 = facing the camera side)
    nsep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Normal"], nsep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.05
    mr.inputs["From Max"].default_value = 0.55
    nt.links.new(nsep.outputs["Y"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(mr.outputs[0], mix.inputs["Factor"])
    nt.links.new(tex.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (*hex_rgb(M.get("back", "#6A7684"))[:3], 1)
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (*hex_rgb(M.get("back", "#6A7684"))[:3], 1)
    return m


def _legs(ch):
    P, s, c = ch.P, ch.spec, ch.coll
    kind = s["bottom"]
    col = s["bottomColor"]
    ink = s["limbColor"]
    if kind == "skirt":
        ch.attach(cylinder(f"{ch.id}_skirt", P["bodyR"] * 0.95, 0.16, (0, 0, P["bodyBottom"] - 0.02), None, coll=c, verts=32, r2=P["bodyR"] * 1.25, outline=0.006, mat=toon(col, pattern="canvas")), "hips")
    for side, sign in (("L", 1), ("R", -1)):
        hx = P["hipX"] * sign
        thighL = P["hipJ"] - P["knee"]
        shinL = P["knee"] - P["ankle"]
        if kind in PANTS:
            _, r1, r2 = PANTS[kind]
            tuck = 0.0
            if s["shoes"] in ("geobasket", "dunk") and kind == "stacked_jeans":  # slim leg goes inside the padded collar, tongue in front of it
                r2, tuck = 0.034, 0.1
            if s["shoes"] == "strike" and kind == "stacked_jeans":  # slim leg goes down inside the tall boot
                r2, tuck = 0.034, 0.13
            pat, contrast = fabric(s, "bottom")
            cutoff = kind == "shorts" and s["shoes"] == "dunk"  # cut-off denim
            if cutoff:
                pat, contrast = "denim", 0.25
            pm = glitter_mat(col) if pat == "glitter" else clawmark_mat() if pat == "clawmark" else toon(col, pattern=pat, contrast=contrast)
            photo = s.get("bottomPhoto")
            pm_u = (photo and _photo_leg_mat(photo, side, "thigh", r1, thighL, shinL - 0.03)) or pm
            pm_l = (photo and _photo_leg_mat(photo, side, "shin", r1 * 0.95, thighL, shinL - 0.03)) or pm
            ch.attach(capsule(f"{ch.id}_pant_u_{side}", r1, thighL, (hx, 0, P["hipJ"]), None, coll=c, r2=r1 * 0.95, outline=0.006, mat=pm_u), f"thigh.{side}")
            if kind == "cargo":
                ch.attach(box(f"{ch.id}_cargo_{side}", (0.03, 0.08, 0.09), (hx + r1 * 0.95 * sign, 0, (P["hipJ"] + P["knee"]) / 2 - 0.02), None, mat=toon(shade(col, 0.9), pattern="canvas"), bevel=0.012, coll=c, outline=0.003), f"thigh.{side}")
            if cutoff:  # raw hem with white threads just under the knee
                ch.attach(capsule(f"{ch.id}_cut_{side}", r1 * 0.95, 0.03, (hx, 0, P["knee"] + 0.01), None, coll=c, outline=0.006, mat=pm), f"shin.{side}")
                fm = toon("#EDEFF2", pattern="canvas", rough=1.0, name="cut_fray")
                for q in range(26):
                    a = q * math.tau / 26
                    ch.attach(capsule(f"{ch.id}_fray{q}_{side}", 0.0035, 0.022 + 0.012 * (q * 7 % 5) / 4, (hx + r1 * 0.72 * math.cos(a), r1 * 0.72 * math.sin(a), P["knee"] - 0.065), None, coll=c, outline=0, mat=fm), f"shin.{side}")
            if kind == "shorts":
                ch.attach(capsule(f"{ch.id}_shin_{side}", P["limbR"], shinL, (hx, 0, P["knee"]), ink, coll=c, outline=0), f"shin.{side}")
            else:
                ch.attach(capsule(f"{ch.id}_pant_l_{side}", r1 * (0.86 if tuck else 0.95), shinL - 0.03 - tuck, (hx, 0, P["knee"]), None, coll=c, r2=r2, outline=0.006, mat=pm_l), f"shin.{side}")
                if photo and "uc68" in photo:  # the 68's one back pocket; a faded ghost outline where the other was
                    pz = P["hipJ"] - 0.07
                    if side == "R":
                        pk = box(f"{ch.id}_bpocket", (r1 * 1.25, 0.008, 0.085), (hx, r1 * 0.93, pz), None, mat=toon("#7C8A99", pattern="denim", scale=2.0, name="pocket_denim"), bevel=0.006, coll=c, outline=0.003)
                        ch.attach(pk, f"thigh.{side}")
                        for k, zz in enumerate((pz + 0.03, pz - 0.035)):
                            ch.attach(box(f"{ch.id}_bpstitch{k}", (r1 * 1.15, 0.003, 0.004), (hx, r1 * 0.93 + 0.006, zz), None, mat=toon("#D9B56E", name="stitch_gold"), bevel=0, coll=c, outline=0), f"thigh.{side}")
                    else:
                        gm = toon("#4E5B69", name="ghost_pocket")
                        for k, (dx, dz, sx_, sz_) in enumerate(((0, 0.045, 1.25, 0.006), (0, -0.045, 1.25, 0.006), (-0.6, 0, 0.006, 0.09), (0.6, 0, 0.006, 0.09))):
                            ch.attach(box(f"{ch.id}_ghost{k}", (r1 * sx_ if sx_ > 0.1 else 0.006, 0.003, sz_ if sz_ > 0.01 else 0.006), (hx + dx * r1, r1 * 0.95, pz + dz), None, mat=gm, bevel=0, coll=c, outline=0), f"thigh.{side}")
                if kind == "stacked_jeans" and not photo and s.get("stack", True):
                    # skinny leg that bunches up in stacks over the shoe/boot, with a few rips
                    sm = glitter_mat(col) if pat == "glitter" else clawmark_mat() if pat == "clawmark" else toon(shade(col, 0.92), pattern=pat)
                    for j in range(4):
                        ch.attach(torus(f"{ch.id}_stack{j}_{side}", r2 * (1.02 + 0.05 * (j % 2)), 0.016, (hx + 0.004 * (j % 2) * sign, 0, P["ankle"] + (0.165 if s["shoes"] == "strike" else 0.1) + j * 0.045), mat=sm, coll=c, outline=0), f"shin.{side}")
                    if s.get("distressed", True):
                        rip = toon(shade(col, 2.2), name=f"rip_{col}")
                        for j, (zz, xo) in enumerate(((0.62, -0.3), (0.35, 0.4), (0.85, 0.2))):
                            z = P["knee"] + (P["hipJ"] - P["knee"]) * zz if j != 1 else P["ankle"] + (P["knee"] - P["ankle"]) * 0.75
                            bone = f"thigh.{side}" if j != 1 else f"shin.{side}"
                            rr = r1 if j != 1 else r1 * 0.95
                            ch.attach(box(f"{ch.id}_rip{j}_{side}", (0.035, 0.004, 0.006), (hx + rr * xo * sign, -rr * 0.97, z), None, mat=rip, bevel=0.002, coll=c, outline=0), bone)
                if kind in ("baggy_jeans", "joggers"):
                    ch.attach(torus(f"{ch.id}_stack_{side}", r2 * 0.95, 0.018 if kind == "baggy_jeans" else 0.014, (hx, 0, P["ankle"] + 0.05), mat=toon(shade(col, 0.88), pattern=pat), coll=c, outline=0), f"shin.{side}")
        else:
            ch.attach(capsule(f"{ch.id}_thigh_{side}", P["limbR"], thighL, (hx, 0, P["hipJ"]), ink, coll=c, outline=0), f"thigh.{side}")
            ch.attach(capsule(f"{ch.id}_shin_{side}", P["limbR"], shinL, (hx, 0, P["knee"]), ink, coll=c, outline=0), f"shin.{side}")
        _shoe(ch, side, hx)


def _shoe(ch, side, hx):
    P, s, c = ch.P, ch.spec, ch.coll
    kind = s["shoes"]
    k = 0.85 + 0.15 * P["h"]
    main, acc, sole = s["shoeColor"], s["shoeColor2"], s["soleColor"]
    sole_h = {"chunky": 0.05, "hightops": 0.035, "runners": 0.04, "boots": 0.035, "slides": 0.03, "shearling_boots": 0.03}.get(kind, 0.04) * k
    up_h = {"chunky": 0.075, "hightops": 0.13, "runners": 0.065, "boots": 0.15, "slides": 0.03, "shearling_boots": 0.17}.get(kind, 0.07) * k
    w = 0.115 * k
    L = 0.25 * k
    y0 = -0.045 * k

    def add(o):
        ch.attach(o, f"foot.{side}")
        return o

    if kind == "ramones":
        import ram_shoe
        for o in ram_shoe.build(f"{ch.id}_{side}", hx, c, k=k * 1.04, variant=s.get("shoeVariant") or "jumbo"):
            o.location.y -= 0.045 * k
            add(o)
        if s["bottom"] == "baggy_jeans":  # wide hems piling up on the shoe, only the toe and lower laces stick out
            dm = toon(shade(s["bottomColor"], 0.93), pattern="denim")
            low_ = (s.get("shoeVariant") or "").startswith("v")
            for j, (z, r_, dx) in enumerate(((0.158, 0.068, 0.003), (0.194, 0.07, -0.003), (0.229, 0.065, 0.002)) if low_ else ((0.128, 0.077, 0.004), (0.166, 0.079, -0.004), (0.204, 0.073, 0.003), (0.24, 0.066, -0.002))):
                o = torus(f"{ch.id}_hem{j}_{side}", r_ * k, 0.027 * k, (hx + dx, (0.0 if low_ else -0.026 * k + 0.007 * j), z * k), None, mat=dm, coll=c, outline=0.004, rot=(0.16 if j % 2 else 0.05, 0, 0))
                o.scale = (1.0, 1.22 - 0.07 * j, 1.0)
                ch.attach(o, f"shin.{side}")
        return
    if kind == "strike":
        import strike_boot
        for o in strike_boot.build(f"{ch.id}_{side}", hx, c, k=k * 1.04, variant=s.get("shoeVariant") or "black"):
            o.location.y -= 0.03 * k  # the leg stands in the middle of the shaft
            add(o)
        return
    if kind in ("geobasket", "dunk"):
        import dunk_shoe
        import geo_shoe
        for o in (dunk_shoe if kind == "dunk" else geo_shoe).build(f"{ch.id}_{side}", hx, c, k=k * 1.04, variant=s.get("shoeVariant") or "black"):
            o.location.y -= 0.045 * k  # the leg stands at the back of the collar
            add(o)
        return
    if kind == "arena":
        import arena_shoe
        for o in arena_shoe.build(f"{ch.id}_{side}", hx, c, k=k, variant=s.get("shoeVariant") or "black"):
            add(o)
        return
    if kind == "af1":
        import af1_shoe
        for o in af1_shoe.build(f"{ch.id}_{side}", hx, c, k=k, variant=s.get("shoeVariant") or "eyes"):
            add(o)
        return
    if kind == "gat":
        import gat_shoe
        for o in gat_shoe.build(f"{ch.id}_{side}", hx, c, k=k, variant=s.get("shoeVariant") or "white"):
            add(o)
        return
    if kind == "future":
        import future_shoe
        for o in future_shoe.build(f"{ch.id}_future_{side}", hx, c, k=k, variant=s.get("shoeVariant") or "white", outer=1 if hx > 0 else -1):
            add(o)
        return
    add(box(f"{ch.id}_sole_{side}", (w * 1.08, L * 1.04, sole_h), (hx, y0, sole_h / 2), sole, bevel=0.018, coll=c, outline=0.005))
    if kind == "slides":
        add(box(f"{ch.id}_strap_{side}", (w * 1.02, L * 0.35, up_h), (hx, y0 - L * 0.18, sole_h + up_h / 2), main, bevel=0.012, coll=c, outline=0.004))
        return
    if kind == "shearling_boots":
        # rounded suede boot shaft with a soft toe and a small silver hardware charm on the side
        sm = toon(main, pattern="fleece", rough=0.9, contrast=0.12)
        add(capsule(f"{ch.id}_shaft_{side}", w * 0.56, up_h, (hx, y0 + L * 0.12, sole_h + up_h), None, mat=sm, coll=c, r2=w * 0.6, outline=0.006))
        add(sphere(f"{ch.id}_toe_{side}", w * 0.58, (hx, y0 - L * 0.22, sole_h + 0.035 * k), (1, 1.35, 0.72), None, mat=sm, coll=c, cut_below=-0.3, outline=0.006))
        silver = toon("#D9DCE2", metallic=1.0, rough=0.2, name="silver")
        sx = hx + w * 0.6 * (1 if side == "L" else -1)
        add(box(f"{ch.id}_charm_{side}", (0.006, 0.012, 0.05), (sx, y0 + L * 0.1, sole_h + up_h * 0.55), None, mat=silver, bevel=0.003, coll=c, outline=0))
        for zz in (0.3, 0.8):
            add(sphere(f"{ch.id}_charmend{zz}_{side}", 0.009, (sx, y0 + L * 0.1, sole_h + up_h * zz), (1, 1, 1), None, mat=silver, coll=c, outline=0, segs=8))
        return
    um = toon(main, pattern="leather" if kind == "boots" else None, rough=0.45)
    add(box(f"{ch.id}_shoe_{side}", (w, L * 0.92, up_h), (hx, y0 + L * 0.03, sole_h + up_h / 2), None, mat=um, bevel=0.035 * k, coll=c, outline=0.006))
    add(sphere(f"{ch.id}_toe_{side}", w * 0.52, (hx, y0 - L * 0.33, sole_h + 0.005), (1, 1.1, min(1.0, up_h / (w * 0.6))), None, mat=um, coll=c, cut_below=-0.05, outline=0.006))
    if kind in ("chunky", "runners", "hightops"):
        # colour-blocked side panels and heel tab (abstract shapes, never a real logo)
        for sgn in (1, -1):
            panel = box(f"{ch.id}_panel{sgn}_{side}", (0.008, L * 0.5, up_h * 0.45), (hx + (w / 2 + 0.002) * sgn, y0 + L * 0.06, sole_h + up_h * 0.42), acc, bevel=0.004, coll=c, outline=0)
            panel.rotation_euler = (0.35, 0, 0)
            add(panel)
        add(box(f"{ch.id}_heel_{side}", (w * 0.55, 0.02, up_h * 0.8), (hx, y0 + L * 0.48, sole_h + up_h * 0.5), acc, bevel=0.006, coll=c, outline=0))
        for i in range(3):
            add(box(f"{ch.id}_lace{i}_{side}", (w * 0.5, 0.012, 0.008), (hx, y0 - L * 0.12 + i * 0.03, sole_h + up_h + 0.002 - i * 0.004), "#FFFFFF", bevel=0.003, coll=c, outline=0))
    if kind == "boots" and s.get("bootStraps"):  # two buckled straps round the shaft
        for i, f in enumerate((0.5, 0.88)):
            z = sole_h + up_h * f
            add(box(f"{ch.id}_bstrap{i}_{side}", (w * 1.06, L * 0.96, 0.02), (hx, y0 + L * 0.03, z), main, bevel=0.008, coll=c, outline=0.004))
            add(box(f"{ch.id}_bbuckle{i}_{side}", (0.034, 0.012, 0.03), (hx + w * 0.2, y0 - L * 0.455, z), "#A9ACB0", bevel=0.004, coll=c, outline=0.002))
    if kind == "hightops":
        add(torus(f"{ch.id}_ankle_{side}", 0.04, 0.014, (hx, y0 + L * 0.1, sole_h + up_h), acc, coll=c, outline=0))


# ================================================================ head & face

def _head(ch):
    P, s, c = ch.P, ch.spec, ch.coll
    R = P["headR"]
    ch.dims = (R * 1.0, R * 0.94, R * 0.97)
    ch.attach(sphere(f"{ch.id}_head", 1.0, ch.head_center, ch.dims, None, mat=toon(s["skinTone"], rough=0.55), segs=40, outline=0.012, coll=c), "head")
    ch.attach(cylinder(f"{ch.id}_neck", 0.05, 0.1, (0, 0, P["neck"] + 0.02), s["skinTone"], coll=c, outline=0), "neck")
    _face(ch)


def _face(ch, glow=None, flat_front=None, bone="head"):
    """Drawn-on face. flat_front = y of a flat face plane (robot screen / box front)."""
    s, c = ch.spec, ch.coll
    R = ch.dims[0]
    cz = ch.head_center.z
    ink = "#17111A"
    eye_round = s.get("eyeStyle") == "round"
    ex, ez = R * 0.3, R * 0.06
    er = R * (0.12 if eye_round else 0.075)

    def surf(x, z, lift):
        if flat_front is not None:
            return Vector((x, flat_front - lift, cz + z))
        return ch.head_point((x / R, -1.0, z / R), lift)

    for sign in (1, -1):
        x = ex * sign
        p = surf(x, ez, -er * 0.35)
        if glow:
            eye = sphere(f"{ch.id}_eye_{sign}", er * 1.1, p, (0.8, 0.35, 1.2), None, mat=toon(glow, emission=3.0, name=f"glow_{glow}"), coll=c, outline=0)
        elif eye_round:
            eye = sphere(f"{ch.id}_eye_{sign}", er, p, (0.85, 0.5, 1.05), "#FFFFFF", coll=c, outline=0.006)
            pupil = sphere(f"{ch.id}_pupil_{sign}", er * 0.45, (0, -er * 0.92, 0), (1, 0.45, 1), None, mat=toon(ink, rough=0.2), coll=c, outline=0, segs=16)
            pupil.parent = eye
            ch.pupils.append(pupil)
        else:
            eye = sphere(f"{ch.id}_eye_{sign}", er, p, (0.78, 0.45, 1.25), None, mat=toon(ink, rough=0.2), coll=c, outline=0)
            ch.pupils.append(eye)
        if not glow:
            gl = sphere(f"{ch.id}_glint_{sign}", er * 0.28, (er * 0.25, -er * 1.05, er * 0.35), (1, 0.4, 1), None, mat=toon("#FFFFFF", emission=2.0, name="glint"), coll=c, outline=0, segs=12)
            gl.parent = eye
        ch.attach(eye, bone)
        ch.eyes.append(eye)
        if glow:
            continue
        # upper lid: a skin-coloured shell resting above the eye, lowered for sleepy / unimpressed looks
        lid_mat = toon(s["skinTone"], rough=0.55) if flat_front is None else toon(s.get("bodyColor", "#C98E55"), pattern="canvas", rough=0.8)
        lid = sphere(f"{ch.id}_lid_{sign}", er * 1.45, surf(x, ez + er * 1.7, -er * 0.55), (1.05, 0.5, 0.7), None, mat=lid_mat, coll=c, outline=0, cut_below=-0.25)
        lid["drop"] = er * 1.25
        ch.attach(lid, bone)
        ch.lids.append(lid)
    brow_col = glow or ((s.get("browColor") or shade(s["hairColor"], 0.8)) if s["species"] == "human" else ink)
    for sign in (1, -1):
        x = ex * sign * 1.05
        bz = ez + er * 2.4 + R * 0.05
        mat = toon(brow_col, emission=3.0, name=f"glow_{glow}") if glow else toon(brow_col, rough=0.5)
        brow = box(f"{ch.id}_brow_{sign}", (R * 0.3, 0.025, R * 0.075), surf(x, bz, 0.004), None, mat=mat, bevel=0.012, coll=c, outline=0)
        brow.rotation_euler = (0, -0.1 * sign, 0)
        brow["sign"] = sign
        ch.brows.append(brow)
        ch.attach(brow, bone)
    mouth = _mouth_mesh(f"{ch.id}_mouth", R * 0.12, c, glow or "#2A1018", emission=3.0 if glow else 0.0)
    mouth.location = surf(R * 0.04, -R * 0.32, 0.002)
    ch.attach(mouth, bone)
    ch.mouth = mouth


def _clump(ch, name, d, length, radius, mat, tilt=(0, 0, 0), lift=-0.02):
    """Elongated hair clump rooted on the scalp at direction d, pointing outward (+ tilt)."""
    d = Vector(d).normalized()
    root = ch.head_point(d, lift)
    axis = (d + Vector(tilt)).normalized()
    o = sphere(name, 1.0, root + axis * length * 0.42, (radius, radius * 0.8, length * 0.6), None, mat=mat, coll=ch.coll, segs=16, outline=0.008)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = axis.to_track_quat("Z", "Y")
    ch.attach(o, "head")
    return o


def _spike(ch, name, d, length, radius, mat, tilt=(0, 0, 0)):
    d = Vector(d).normalized()
    axis = (d + Vector(tilt)).normalized()
    t = cone(name, radius, length, ch.head_point(d, length * 0.3), None, coll=ch.coll, outline=0.006, mat=mat)
    t.rotation_mode = "QUATERNION"
    t.rotation_quaternion = axis.to_track_quat("Z", "Y")
    ch.attach(t, "head")
    return t


def _twists(ch, hmat, hat):
    """Long twists falling from the crown: a fringe down to the brows at the front, past the chin at
    the sides and back. Darker roots, lighter ends. Each twist is a chain of beads that hugs the head."""
    P, s, c = ch.P, ch.spec, ch.coll
    R = P["headR"]
    hc = s["hairColor"]
    ctr = ch.head_center
    Rx, Ry, Rz = ch.dims
    rnd = ch.rnd
    root = toon(shade(hc, 0.5), rough=0.6)
    cap = sphere(f"{ch.id}_hair", 1.0, (0, R * 0.03, ctr.z + R * 0.03), (Rx * 1.04, Ry * 1.04, Rz * 1.04), None, mat=root, coll=c, segs=36, cut_below=0.05, outline=0.01)
    cap.rotation_euler = (-0.35, 0, 0)
    ch.attach(cap, "head")
    if hat:
        return
    mid = toon(shade(hc, 0.8), rough=0.55)
    tip = hmat
    bead = R * 0.07
    step = bead * 1.05  # overlapping, elongated beads read as a twisted rope, not a bead string

    def outside(p):
        v = p - ctr
        q = Vector((v.x / (Rx * 1.08), v.y / (Ry * 1.08), v.z / (Rz * 1.08)))
        L = q.length
        return ctr + v * (1.0 / L) if L < 1.0 else p

    n = 0
    for ph, count in ((0.3, 8), (0.7, 13), (1.05, 16), (1.4, 16)):
        for j in range(count):
            th = -math.pi + (j + rnd.uniform(0.2, 0.8)) * (2 * math.pi / count)
            d = Vector((math.sin(ph) * math.sin(th), -math.sin(ph) * math.cos(th), math.cos(ph)))  # -y = face
            az = abs(math.degrees(math.atan2(d.x, -d.y)))  # 0 = straight at the camera / face
            if az < 85 and ph > 1.0:
                continue  # never grow out of the face
            if az < 70:
                end_z = ctr.z + R * rnd.uniform(0.3, 0.38)  # fringe stops at the brows
            elif az < 100:
                end_z = ctr.z - R * rnd.uniform(0.35, 0.55)  # sides frame the cheeks
            else:
                end_z = ctr.z - R * rnd.uniform(0.8, 1.1)  # back falls past the chin
            p = outside(ctr + Vector((d.x * Rx, d.y * Ry, d.z * Rz)))
            out = Vector((d.x, d.y, 0))
            out = out.normalized() if out.length > 1e-3 else Vector((0, 0, 0))
            k = 0
            twist = rnd.uniform(0, math.pi)
            while p.z > end_z and k < 26:
                u = k / 14
                mat = root if k < 2 else (mid if u < 0.5 else tip)
                o = sphere(f"{ch.id}_tw{n}_{k}", bead * (1 - 0.12 * min(1, u)), p, (1, 0.9, 1.55), None, mat=mat, coll=c, segs=10, outline=0.004 if k % 2 == 0 else 0)
                o.rotation_euler = (0, 0, twist + k * 0.9)
                ch.attach(o, "head")
                p = outside(p + out * step * 0.3 + Vector((0, 0, -step)))
                k += 1
            n += 1


def _dreads(ch, hmat, hat):
    """Thick shoulder-length dreads: swept back off the face from a clean hairline, falling past the
    jaw at the sides and onto the shoulders at the back. A few metal cuffs catch the light."""
    P, s, c = ch.P, ch.spec, ch.coll
    R = P["headR"]
    hc = s["hairColor"]
    ctr = ch.head_center
    Rx, Ry, Rz = ch.dims
    rnd = ch.rnd
    root = toon(shade(hc, 0.75), rough=0.7)
    cap = sphere(f"{ch.id}_hair", 1.0, (0, R * 0.04, ctr.z + R * 0.03), (Rx * 1.05, Ry * 1.05, Rz * 1.05), None, mat=root, coll=c, segs=36, cut_below=0.12, outline=0.01)
    cap.rotation_euler = (-0.5, 0, 0)
    ch.attach(cap, "head")
    if hat:
        return
    tip = toon(s["accentColor"], rough=0.6) if s.get("dyed") else hmat
    cuff = metal_mat(s)
    bead = R * 0.095
    step = bead * 1.1

    def outside(p):
        v = p - ctr
        q = Vector((v.x / (Rx * 1.1), v.y / (Ry * 1.1), v.z / (Rz * 1.1)))
        L = q.length
        return ctr + v * (1.0 / L) if L < 1.0 else p

    n = 0
    for ph, count in ((0.35, 7), (0.75, 11), (1.1, 13), (1.45, 13)):
        for j in range(count):
            th = -math.pi + (j + rnd.uniform(0.25, 0.75)) * (2 * math.pi / count)
            d = Vector((math.sin(ph) * math.sin(th), -math.sin(ph) * math.cos(th), math.cos(ph)))  # -y = face
            az = abs(math.degrees(math.atan2(d.x, -d.y)))  # 0 = the face
            if az < 95 and ph > 1.0:
                continue  # clean hairline: nothing grows from the forehead or cheeks
            if az < 60:
                end_z = ctr.z - R * rnd.uniform(0.5, 0.7)
                out = Vector((math.copysign(0.35, d.x if abs(d.x) > 1e-3 else rnd.uniform(-1, 1)), 1.0, 0)).normalized()  # swept back
            else:
                out = Vector((d.x, d.y, 0))
                out = out.normalized() if out.length > 1e-3 else Vector((0, 1, 0))
                end_z = ctr.z - R * (rnd.uniform(1.0, 1.25) if az < 120 else rnd.uniform(1.45, 1.8))
            p = outside(ctr + Vector((d.x * Rx, d.y * Ry, d.z * Rz)))
            k = 0
            cuff_at = rnd.choice((-1, -1, -1, 5, 7)) if az > 70 else -1
            front = az < 60
            while p.z > end_z and k < 44:
                drop = p.z - end_z
                mat = root if k < 2 else (tip if drop < R * 0.35 else hmat)
                o = sphere(f"{ch.id}_dr{n}_{k}", bead, p, (1, 0.95, 1.9), None, mat=mat, coll=c, segs=10, outline=0.005 if k % 3 == 0 else 0)
                if front:
                    o.rotation_euler = (-1.1, 0, 0)  # lying back over the scalp
                ch.attach(o, "head")
                if k == cuff_at:
                    ring = cylinder(f"{ch.id}_cuff{n}", bead * 1.15, bead * 1.1, p, None, mat=cuff, coll=c, outline=0)
                    ch.attach(ring, "head")
                if front and p.y < ctr.y + R * 0.25:
                    p = outside(p + out * step * 0.95 + Vector((0, 0, -step * 0.2)))  # swept back over the top first
                else:
                    front = False
                    p = outside(p + out * step * (0.5 if k < 4 else 0.1) + Vector((0, 0, -step * 1.3)))
                k += 1
            n += 1


def _hair(ch):
    P, s, c = ch.P, ch.spec, ch.coll
    style = s["hairStyle"]
    if style == "bald":
        return
    hc = s["hairColor"]
    R = P["headR"]
    hz = ch.head_center.z
    Rx, Ry, Rz = ch.dims
    rnd = ch.rnd
    hat = bool(HATS & set(s["accessories"]))
    hmat = toon(hc, rough=0.5)

    def add(o):
        ch.attach(o, "head")
        return o

    if style == "twists":
        _twists(ch, hmat, hat)
        return
    if style == "dreads":
        _dreads(ch, hmat, hat)
        return
    if style == "afro":
        add(sphere(f"{ch.id}_hair", R * 1.32, (0, R * 0.12, hz + R * 0.3), (1.05, 1.0, 0.92), None, mat=toon(hc, pattern="fleece", rough=0.8), coll=c, segs=32))
        return
    tight = style in ("buzz", "mohawk")
    k = 1.015 if tight else 1.05
    cap = sphere(f"{ch.id}_hair", 1.0, (0, R * 0.03, hz + R * 0.03), (Rx * k, Ry * k, Rz * k), None, mat=hmat, coll=c, segs=36, cut_below=0.12 if style != "slick" else 0.2, outline=0.01)
    cap.rotation_euler = (-0.55, 0, 0)  # high at the forehead, low at the nape
    add(cap)
    add(sphere(f"{ch.id}_hairback", 1.0, (0, R * 0.2, hz - R * 0.05), (Rx * k * 0.98, Ry * k * 0.85, Rz * 0.9), None, mat=hmat, coll=c, segs=28, outline=0.01))
    if style in ("messy", "spiky"):
        n = 16 if style == "messy" else 12
        for i in range(n):
            th = rnd.uniform(-math.pi, math.pi)
            ph = rnd.uniform(0.15, 1.15)
            d = Vector((math.sin(ph) * math.sin(th), math.sin(ph) * math.cos(th) * 0.9 + 0.15, math.cos(ph)))
            if hat and d.z > 0.1:
                continue
            if d.y < -0.25 and d.z < 0.8:
                continue  # keep the face clear
            if style == "messy":
                _clump(ch, f"{ch.id}_clump{i}", d, R * rnd.uniform(0.45, 0.7), R * rnd.uniform(0.17, 0.24), hmat, tilt=(rnd.uniform(-0.3, 0.3), 0.25, -0.35))
            else:
                _spike(ch, f"{ch.id}_spike{i}", d, R * 0.55, R * 0.2, hmat, tilt=(0, 0, 0.6))
        for i, x in enumerate((-0.5, -0.17, 0.17, 0.48)):
            if hat:
                break
            _clump(ch, f"{ch.id}_fringe{i}", (x, -0.55, 0.9), R * rnd.uniform(0.38, 0.48), R * 0.19, hmat, tilt=(x * 0.3, -0.5, -0.55))
        if not hat:
            for i, x in enumerate((-0.3, 0.35)):  # the signature tufts sticking up
                _spike(ch, f"{ch.id}_tuft{i}", (x, 0.1, 1), R * 0.42, R * 0.13, hmat, tilt=(x * 0.8, 0, 0.3))
    if style == "slick":
        q = sphere(f"{ch.id}_quiff", R * 0.5, ch.head_point((0, -0.5, 0.85), -R * 0.05), (1.3, 1.0, 0.65), None, mat=hmat, coll=c)
        q.rotation_euler = (-0.5, 0, 0)
        add(q)
    if style == "mohawk" and not hat:
        mm = toon(s["accentColor"]) if s.get("dyed") else hmat
        for i in range(6):
            _spike(ch, f"{ch.id}_mo{i}", (0, -0.6 + i * 0.3, 1), R * 0.5, R * 0.14, mm)
    if style == "curly" and not hat:
        for i in range(34):
            th = rnd.uniform(-math.pi, math.pi)
            ph = rnd.uniform(0.0, 1.2)
            d = Vector((math.sin(ph) * math.sin(th), math.sin(ph) * math.cos(th) * 0.9 + 0.12, math.cos(ph)))
            add(sphere(f"{ch.id}_curl{i}", R * rnd.uniform(0.16, 0.22), ch.head_point(d, R * 0.04), (1, 1, 1), None, mat=hmat, coll=c, segs=14, outline=0.006))
    if style in ("puffs", "buns") and not hat:
        for sign in (1, -1):
            r = R * (0.48 if style == "puffs" else 0.3)
            add(sphere(f"{ch.id}_bun{sign}", r, ch.head_point((0.62 * sign, 0.15, 0.85), r * 0.55), (1, 1, 1), None, mat=toon(hc, pattern="fleece" if style == "puffs" else None, rough=0.7), coll=c, outline=0.008))
    if style in ("long", "bob", "locs", "braids"):
        if style in ("long", "bob"):
            Lh = R * (0.9 if style == "bob" else 1.4)
            add(sphere(f"{ch.id}_hairlong", 1.0, (0, R * 0.42, hz + R * 0.2 - Lh * 0.5), (Rx * 0.98, Ry * 0.7, Lh * 0.62 + R * 0.3), None, mat=hmat, coll=c, segs=32, outline=0.01))
        if style == "locs":
            for i in range(14):
                th = -math.pi * 0.68 + i * (1.36 * math.pi / 13)
                d = Vector((math.sin(th), math.cos(th) * 0.9 + 0.1, 0.1))
                add(capsule(f"{ch.id}_loc{i}", R * 0.07, R * rnd.uniform(0.9, 1.3), ch.head_point(d, -0.02), None, coll=c, outline=0.004, mat=hmat))
        if style == "braids":
            for sign in (1, -1):
                for j in range(6):
                    add(sphere(f"{ch.id}_braid{sign}_{j}", R * (0.12 - j * 0.008), (R * 0.55 * sign, R * 0.55, hz - R * 0.35 - j * R * 0.2), (1, 1, 1.2), None, mat=hmat, coll=c, segs=12, outline=0.005))
        for i, x in enumerate((-0.45, 0.0, 0.45)):
            if hat:
                break
            _clump(ch, f"{ch.id}_fringe{i}", (x, -0.55, 0.9), R * 0.42, R * 0.2, hmat, tilt=(x * 0.3, -0.5, -0.55))


def _accessories(ch):
    P, s, c = ch.P, ch.spec, ch.coll
    R = P["headR"]
    hz = ch.head_center.z
    Rx, Ry, Rz = ch.dims
    acc = set(s["accessories"])
    gold = metal_mat(s)
    silver = toon("#D9DCE2", metallic=1.0, rough=0.2, name="silver")
    gear = s["gearColor"]
    hatc = s["hatColor"]
    ez = R * 0.06
    if "sunglasses" in acc:
        mat = toon("#0E0E14", rough=0.08, name="shades")
        for sign in (1, -1):
            lens = box(f"{ch.id}_shade{sign}", (R * 0.36, 0.02, R * 0.22), ch.head_point((0.3 * sign, -1, ez / R), 0.015), None, mat=mat, bevel=0.02, coll=c, outline=0.004)
            lens.rotation_euler = (0, 0, 0.28 * sign)
            ch.attach(lens, "head")
        ch.attach(box(f"{ch.id}_shadebridge", (R * 0.25, 0.015, 0.014), ch.head_point((0, -1, ez / R + 0.04), 0.02), None, mat=mat, bevel=0.004, coll=c, outline=0), "head")
        for sign in (1, -1):
            ch.attach(box(f"{ch.id}_shadearm{sign}", (0.01, R * 0.9, 0.012), (Rx * 0.97 * sign, -R * 0.35, hz + ez + 0.01), None, mat=mat, bevel=0, coll=c, outline=0), "head")
    if "glasses" in acc:
        for sign in (1, -1):
            ch.attach(torus(f"{ch.id}_lens{sign}", R * 0.16, 0.01, ch.head_point((0.3 * sign, -1, ez / R), 0.015), gear, rot=(math.pi / 2, 0, 0), coll=c, outline=0), "head")
    if "beanie" in acc:
        m = toon(hatc, pattern="rib", name=f"beanie_{hatc}")
        b = sphere(f"{ch.id}_beanie", 1.0, (0, R * 0.02, hz + R * 0.1), (Rx * 1.1, Ry * 1.12, Rz * 1.12), None, mat=m, coll=c, cut_below=0.2, segs=32, outline=0.01)
        b.rotation_euler = (-0.2, 0, 0)
        ch.attach(b, "head")
        f = torus(f"{ch.id}_beaniefold", Rx * 1.04, 0.045, (0, R * 0.04, hz + R * 0.3), mat=m, coll=c, outline=0.006)
        f.rotation_euler = (-0.2, 0, 0)
        ch.attach(f, "head")
    if "felt_cap" in acc or "felt_hat" in acc:  # Undercover fall 2005: hair cut out of felt, hugging the head like a doll's wig
        m = toon(s["hairColor"], pattern="fleece", rough=0.95, contrast=0.2, name=f"felthair_{s['hairColor']}")
        cap = sphere(f"{ch.id}_felthair", 1.0, (0, R * 0.04, hz + R * 0.08), (Rx * 1.07, Ry * 1.08, Rz * 1.08), None, mat=m, coll=c, cut_below=0.18, segs=32, outline=0.008)
        cap.rotation_euler = (-0.28, 0, 0)
        ch.attach(cap, "head")
        for k in range(7):  # swept felt locks laid over the brow
            a = -0.75 + k * 0.25
            q = ch.head_point((math.sin(a), -math.cos(a), 0.52 - 0.1 * abs(k - 2)), 0.012)
            ch.attach(box(f"{ch.id}_lock{k}", (R * 0.36, 0.02, R * 0.17), q, None, mat=m, bevel=0.012, coll=c, outline=0.003, rot=(0, 0.45, a)), "head")
    if "felt_hat" in acc:  # the tall crumpled felt fedora
        m = toon(hatc, pattern="fleece", rough=0.95, contrast=0.2, name=f"felthat_{hatc}")
        ch.attach(cylinder(f"{ch.id}_fhat", Rx * 1.02, R * 0.95, (0, R * 0.05, hz + R * 1.08), None, mat=m, coll=c, r2=Rx * 0.8, verts=36, outline=0.008, bevel=0.03), "head")
        dent = sphere(f"{ch.id}_fhatd", 1.0, (0, R * 0.05, hz + R * 1.55), (Rx * 0.74, Ry * 0.5, R * 0.16), None, mat=m, coll=c, outline=0)
        ch.attach(dent, "head")
        br = cylinder(f"{ch.id}_fbrim", Rx * 1.5, 0.025, (0, 0, hz + R * 0.62), None, mat=m, coll=c, verts=40, outline=0.005)
        br.rotation_euler = (0.1, 0.05, 0)
        ch.attach(br, "head")
        ch.attach(torus(f"{ch.id}_fband", Rx * 1.02, 0.018, (0, R * 0.05, hz + R * 0.72), mat=toon(shade(hatc, 0.6)), coll=c, outline=0), "head")
    if "felt_fur" in acc:  # the "fur" that is really rows of cut felt strips
        fm = [toon(shade(s["accentColor"], k), pattern="fleece", rough=0.95, name=f"feltfur_{s['accentColor']}_{k}") for k in (1.0, 0.84, 1.12)]
        import random as _r
        q = _r.Random(11)
        nz = 9
        for i in range(nz):
            z = P["bodyTop"] - 0.01 - i * (P["bodyH"] * 0.98 / nz)
            n = 26
            for k in range(n):
                a = 2 * math.pi * (k + 0.5 * (i % 2)) / n
                rr = P["bodyR"] * (0.62 if i == 0 else 0.9 if i == 1 else 1.03)
                o = box(f"{ch.id}_ff{i}_{k}", (0.032, 0.012, 0.085), (rr * math.sin(a), -rr * 0.92 * math.cos(a), z - 0.03), None, mat=fm[q.randrange(3)], bevel=0.005, coll=c, outline=0)
                o.rotation_euler = (q.uniform(-0.75, -0.25), q.uniform(-0.3, 0.3), a)
                ch.attach(o, "chest" if i < 5 else "spine")
    if "bucket_hat" in acc:
        m = toon(hatc, pattern="canvas")
        ch.attach(sphere(f"{ch.id}_bucket", 1.0, (0, 0, hz + R * 0.2), (Rx * 1.08, Ry * 1.1, Rz * 1.0), None, mat=m, coll=c, cut_below=0.15, segs=32, outline=0.01), "head")
        brim = cylinder(f"{ch.id}_brim", Rx * 1.08, 0.06, (0, 0, hz + R * 0.3), None, coll=c, r2=Rx * 1.45, verts=40, outline=0.006, mat=m)
        brim.rotation_euler = (math.pi, 0, 0)
        ch.attach(brim, "head")
    if "cap" in acc or "cap_back" in acc:
        m = toon(hatc, pattern="canvas")
        ch.attach(sphere(f"{ch.id}_cap", 1.0, (0, 0, hz + R * 0.18), (Rx * 1.07, Ry * 1.09, Rz * 1.0), None, mat=m, coll=c, cut_below=0.2, segs=32, outline=0.01), "head")
        back = "cap_back" in acc
        brim = cylinder(f"{ch.id}_brim", R * 0.55, 0.02, (0, (Ry * 1.05) * (1 if back else -1), hz + R * 0.4), None, coll=c, verts=32, outline=0.005, mat=toon(shade(hatc, 0.85)))
        brim.scale = (1.05, 0.95, 1)
        brim.rotation_euler = ((0.15 if back else -0.15), 0, 0)
        ch.attach(brim, "head")
    if "headphones" in acc:
        m = toon(gear, rough=0.3)
        ch.attach(torus(f"{ch.id}_band", Rx * 1.1, 0.022, (0, 0, hz + 0.02), mat=m, rot=(math.pi / 2, 0, 0), coll=c, outline=0.004), "head")
        for sign in (1, -1):
            ch.attach(cylinder(f"{ch.id}_cup{sign}", R * 0.24, 0.07, (Rx * 1.04 * sign, 0, hz), None, mat=m, rot=(0, math.pi / 2, 0), coll=c, outline=0.004), "head")
    def necklace(name, mat, size, drop, thick=0.009, pendant=True):
        chain = torus(f"{ch.id}_{name}", P["bodyR"] * size, thick, (0, -P["bodyR"] * 0.32 * (size / 0.5), P["bodyTop"] - drop), mat=mat, coll=c, outline=0, minor_seg=6)
        chain.rotation_euler = (1.05, 0, 0)
        ch.attach(chain, "chest")
        if pendant:
            ch.attach(sphere(f"{ch.id}_{name}_pendant", 0.028, (0, -P["bodyR"] * 0.82, P["bodyTop"] - drop - 0.12 * (size / 0.5)), (1, 0.4, 1), None, mat=mat, coll=c, outline=0), "chest")

    if "chain" in acc:
        necklace("chain", gold, 0.5, 0.05)
    if "chain_silver" in acc:
        necklace("chain_s", silver, 0.5, 0.05)
    if "chains" in acc:  # layered: short choker + long chain with a pendant
        necklace("choker", gold, 0.4, 0.02, thick=0.011, pendant=False)
        necklace("longchain", silver, 0.62, 0.08, thick=0.008)
    if "pendant" in acc:
        necklace("cord", toon("#1A1A1A"), 0.55, 0.06, thick=0.006, pendant=False)
        ch.attach(box(f"{ch.id}_dogtag", (0.04, 0.012, 0.06), (0, -P["bodyR"] * 0.86, P["bodyTop"] - 0.2), None, mat=silver, bevel=0.008, coll=c, outline=0), "chest")
    if "bandana" in acc:
        bm = toon(s["accentColor"], pattern="plaid", contrast=0.35)
        ch.attach(torus(f"{ch.id}_bandana", R * 0.42, 0.035, (0, 0, P["bodyTop"] - 0.03), mat=bm, coll=c, outline=0.004), "chest")
        tri = cone(f"{ch.id}_bandana_tip", 0.09, 0.14, (0, -P["bodyR"] * 0.72, P["bodyTop"] - 0.12), None, mat=bm, rot=(math.pi, 0, 0), coll=c, outline=0.004)
        tri.scale = (1, 0.25, 1)
        ch.attach(tri, "chest")
    if "durag" in acc:
        dm = toon(hatc, rough=0.2, name=f"durag_{hatc}")
        ch.attach(sphere(f"{ch.id}_durag", 1.0, (0, R * 0.02, hz + R * 0.06), (Rx * 1.04, Ry * 1.05, Rz * 1.06), None, mat=dm, coll=c, cut_below=0.12, segs=32, outline=0.01), "head")
        for sign in (1, -1):
            tail = box(f"{ch.id}_duragtail{sign}", (0.05, 0.012, R * 0.7), (0.03 * sign, Ry * 1.02, hz - R * 0.35), None, mat=dm, bevel=0.01, coll=c, outline=0.003)
            tail.rotation_euler = (-0.25, 0, 0.12 * sign)
            ch.attach(tail, "head")
    if "headband" in acc:
        hb = torus(f"{ch.id}_headband", Rx * 1.0, 0.03, (0, 0, hz + R * 0.42), mat=toon(s["accentColor"], pattern="rib"), coll=c, outline=0.004)
        hb.scale = (1, Ry / Rx, 1)
        ch.attach(hb, "head")
    if "goggles" in acc:  # ski goggles pushed up on the forehead
        gm = toon(gear, rough=0.3)
        band = torus(f"{ch.id}_gogband", Rx * 1.02, 0.025, (0, 0, hz + R * 0.48), mat=gm, coll=c, outline=0.004)
        band.scale = (1, Ry / Rx, 1)
        ch.attach(band, "head")
        lens = box(f"{ch.id}_goglens", (R * 0.9, 0.05, R * 0.3), ch.head_point((0, -1, 0.55), 0.03), None, mat=toon("#7FD3FF", rough=0.05, metallic=0.6, name="goglens"), bevel=0.04, coll=c, outline=0.006)
        lens.rotation_euler = (-0.35, 0, 0)
        ch.attach(lens, "head")
    if "stud" in acc:
        ch.attach(sphere(f"{ch.id}_stud", 0.016, (Rx * 0.99, -0.02, hz - R * 0.2), (1, 1, 1), None, mat=silver, coll=c, outline=0), "head")
    wr_z = P["shoulderZ"] - P["upperArm"] - P["foreArm"]
    if "rings" in acc:
        for side, sign in (("L", 1), ("R", -1)):
            for i in range(2):
                ch.attach(torus(f"{ch.id}_ring{side}{i}", 0.015, 0.006, (P["shoulderX"] * sign + 0.012 * (i - 0.5), -0.03, wr_z - 0.05 - 0.012 * i), mat=gold if i == 0 else silver, rot=(math.pi / 2, 0, 0), coll=c, outline=0), f"hand.{side}")
    if "bracelet" in acc:
        ch.attach(torus(f"{ch.id}_bracelet", 0.028, 0.01, (P["shoulderX"], 0, wr_z + 0.035), mat=silver, coll=c, outline=0, minor_seg=6), "forearm.L")
    if "wallet_chain" in acc:
        # silver chain looping from the belt down the side of the left leg
        x = P["hipX"] + 0.068
        wc = torus(f"{ch.id}_walletchain", 0.05, 0.005, (x, -0.01, P["hipJ"] - 0.06), mat=silver, rot=(math.pi / 2, 0, 0.35), coll=c, outline=0, minor_seg=5)
        wc.scale = (0.7, 1.5, 1)
        ch.attach(wc, "thigh.L")
    if "socks" in acc:
        for side, sign in (("L", 1), ("R", -1)):
            hx = P["hipX"] * sign
            ch.attach(capsule(f"{ch.id}_sock_{side}", P["limbR"] * 1.9, 0.12, (hx, 0, P["ankle"] + 0.12), "#F6F4EF", coll=c, outline=0.004), f"shin.{side}")
            ch.attach(torus(f"{ch.id}_sockstripe_{side}", P["limbR"] * 1.95, 0.007, (hx, 0, P["ankle"] + 0.1), s["accentColor"], coll=c, outline=0), f"shin.{side}")
    if "crossbody" in acc:
        strap = torus(f"{ch.id}_strap", P["bodyR"] * 1.02, 0.012, (0, 0, P["chest"]), gear, coll=c, outline=0)
        strap.rotation_euler = (0, 0.75, 0)
        strap.scale = (1, 0.88, 1.15)
        ch.attach(strap, "chest")
        ch.attach(box(f"{ch.id}_bag", (0.16, 0.06, 0.1), (-P["bodyR"] * 0.55, -P["bodyR"] * 0.85, P["bodyBottom"] + P["bodyH"] * 0.25), None, mat=toon(gear, pattern="canvas"), bevel=0.025, coll=c, outline=0.005), "spine")
    if "backpack" in acc:
        ch.attach(box(f"{ch.id}_backpack", (P["bodyR"] * 1.4, 0.14, P["bodyH"] * 0.6), (0, P["bodyR"] * 0.85 + 0.05, P["chest"]), None, mat=toon(gear, pattern="canvas"), bevel=0.05, coll=c, outline=0.006), "chest")
    if "scarf" in acc:
        ch.attach(torus(f"{ch.id}_scarf", R * 0.5, 0.06, (0, 0, P["bodyTop"] - 0.02), mat=toon(s["accentColor"], pattern="knit"), coll=c), "chest")
    if "earrings" in acc:
        for sign in (1, -1):
            ch.attach(torus(f"{ch.id}_hoop{sign}", 0.03, 0.006, (Rx * 0.98 * sign, -0.02, hz - R * 0.22), mat=gold, rot=(0, math.pi / 2, 0), coll=c, outline=0), "head")
    if "watch" in acc:
        x = -P["shoulderX"]
        wr = P["shoulderZ"] - P["upperArm"] - P["foreArm"]
        ch.attach(torus(f"{ch.id}_watch", 0.03, 0.014, (x, 0, wr + 0.04), mat=gold, coll=c, outline=0), "forearm.R")
    if "tote" in acc:
        x = P["shoulderX"]
        wr = P["shoulderZ"] - P["upperArm"] - P["foreArm"]
        ch.attach(box(f"{ch.id}_tote", (0.05, 0.22, 0.24), (x + 0.03, 0, wr - 0.16), None, mat=toon(s["accentColor"], pattern="canvas"), bevel=0.01, coll=c, outline=0.005), "hand.L")
        ch.attach(torus(f"{ch.id}_totestrap", 0.07, 0.008, (x + 0.03, 0, wr - 0.03), gear, rot=(0, math.pi / 2, 0), coll=c, outline=0), "hand.L")


# ================================================================ robot

def _robot(ch):
    P, s, c = ch.P, ch.spec, ch.coll
    accent = s["accentColor"] if s["accentColor"] != DEFAULT["accentColor"] else "#FF6A13"
    metal = toon(s["bodyColor"], rough=0.3, metallic=0.2)
    jm = toon("#2C303B", rough=0.3, metallic=0.3)
    R, H = P["bodyR"], P["bodyH"]
    cz = P["bodyBottom"] + H / 2
    ch.attach(box(f"{ch.id}_torso", (R * 2.0, R * 1.6, H * 0.9), (0, 0, cz), None, mat=metal, bevel=0.08, coll=c), "chest")
    ch.attach(box(f"{ch.id}_chestplate", (R * 1.0, 0.03, H * 0.3), (0, -R * 0.8, cz + H * 0.08), accent, bevel=0.02, coll=c, outline=0.004), "chest")
    ch.attach(sphere(f"{ch.id}_light", 0.025, (R * 0.3, -R * 0.84, cz + H * 0.15), (1, 0.5, 1), None, mat=toon(s["glowColor"], emission=3.0, name=f"glow_{s['glowColor']}"), coll=c, outline=0), "chest")
    hr = P["headR"]
    hz = ch.head_center.z
    ch.attach(box(f"{ch.id}_head", (hr * 2.1, hr * 1.7, hr * 1.6), (0, 0, hz), None, mat=metal, bevel=0.09, coll=c), "head")
    front = -hr * 0.85
    ch.attach(box(f"{ch.id}_screen", (hr * 1.75, 0.02, hr * 1.2), (0, front - 0.004, hz), None, mat=toon(s["screenColor"], rough=0.1), bevel=0.04, coll=c, outline=0), "head")
    ch.dims = (hr, hr, hr)
    for sign in (1, -1):
        ch.attach(cylinder(f"{ch.id}_earbolt{sign}", hr * 0.2, 0.06, (hr * 1.07 * sign, 0, hz), accent, rot=(0, math.pi / 2, 0), coll=c), "head")
    ch.attach(cylinder(f"{ch.id}_antenna", 0.012, hr * 0.5, (0, 0, hz + hr * 1.05), None, coll=c, outline=0, mat=jm), "head")
    ch.attach(sphere(f"{ch.id}_antennaball", 0.035, (0, 0, hz + hr * 1.32), (1, 1, 1), None, mat=toon(accent, emission=1.5, name=f"glow_{accent}"), coll=c), "head")
    _face(ch, glow=s["glowColor"], flat_front=front - 0.012)
    for side, sign in (("L", 1), ("R", -1)):
        x = P["shoulderX"] * sign * 1.05
        sz = P["shoulderZ"]
        e = sz - P["upperArm"]
        wr = e - P["foreArm"]
        ch.attach(sphere(f"{ch.id}_shoulder_{side}", 0.05, (x, 0, sz), (1, 1, 1), accent, coll=c), f"upper_arm.{side}")
        ch.attach(capsule(f"{ch.id}_uarm_{side}", 0.026, P["upperArm"], (x, 0, sz), None, coll=c, mat=jm), f"upper_arm.{side}")
        ch.attach(capsule(f"{ch.id}_farm_{side}", 0.026, P["foreArm"], (x, 0, e), None, coll=c, mat=jm), f"forearm.{side}")
        ch.attach(sphere(f"{ch.id}_hand_{side}", 0.045, (x, 0, wr - 0.025), (1, 0.85, 1), None, mat=metal, coll=c), f"hand.{side}")
        hx = P["hipX"] * sign * 1.2
        ch.attach(capsule(f"{ch.id}_thigh_{side}", 0.028, P["hipJ"] - P["knee"], (hx, 0, P["hipJ"]), None, coll=c, mat=jm), f"thigh.{side}")
        ch.attach(capsule(f"{ch.id}_shin_{side}", 0.028, P["knee"] - P["ankle"], (hx, 0, P["knee"]), None, coll=c, mat=jm), f"shin.{side}")
        ch.attach(box(f"{ch.id}_foot_{side}", (0.12, 0.22, 0.08), (hx, -0.04, 0.04), None, mat=metal, bevel=0.035, coll=c), f"foot.{side}")


# ================================================================ box mascot

def _boxbody(ch):
    P, s, c = ch.P, ch.spec, ch.coll
    body = s["bodyColor"] if s["bodyColor"] != DEFAULT["bodyColor"] else "#C98E55"
    s["bodyColor"] = body
    tape = s["accentColor"] if s["accentColor"] != DEFAULT["accentColor"] else "#E9C877"
    ink = s["limbColor"]
    bz0 = P["hipJ"] - 0.03
    H = P["height"] - bz0
    W = 0.6 * P["w"]
    D = 0.48 * P["w"]
    cz = bz0 + H / 2
    card = toon(body, pattern="canvas", rough=0.8)
    tm = toon(tape, rough=0.3)
    ch.attach(box(f"{ch.id}_box", (W, D, H), (0, 0, cz), None, mat=card, bevel=0.02, coll=c), "chest")
    ch.attach(box(f"{ch.id}_tape", (0.12, D + 0.01, 0.012), (0, 0, bz0 + H), None, mat=tm, bevel=0.004, coll=c, outline=0), "chest")
    ch.attach(box(f"{ch.id}_tape2", (0.12, 0.012, H * 0.3), (0, -D / 2 - 0.003, bz0 + H - H * 0.15), None, mat=tm, bevel=0.004, coll=c, outline=0), "chest")
    for sign in (1, -1):
        ch.attach(box(f"{ch.id}_flap{sign}", (W / 2 - 0.01, D, 0.012), (sign * W / 4, 0, bz0 + H + 0.008), None, mat=card, bevel=0.004, coll=c, outline=0.004), "chest")
    R = min(W, H) * 0.5
    ch.dims = (R, R, R)
    ch.head_center = Vector((0, 0, cz + H * 0.08))
    # the box *is* the head: the printed face rides on the chest bone
    _face(ch, flat_front=-D / 2 - 0.004, bone="chest")
    for side, sign in (("L", 1), ("R", -1)):
        x = (W / 2 + 0.02) * sign
        sz = P["shoulderZ"]
        e = sz - P["upperArm"]
        wr = e - P["foreArm"]
        ch.attach(capsule(f"{ch.id}_uarm_{side}", P["limbR"], P["upperArm"], (x, 0, sz), ink, coll=c, outline=0), f"upper_arm.{side}")
        ch.attach(capsule(f"{ch.id}_farm_{side}", P["limbR"], P["foreArm"], (x, 0, e), ink, coll=c, outline=0), f"forearm.{side}")
        ch.attach(sphere(f"{ch.id}_hand_{side}", 0.042, (x, 0, wr - 0.025), (1, 0.95, 1.05), None, mat=toon(ink, rough=0.3), coll=c, outline=0), f"hand.{side}")
        hx = P["hipX"] * sign * 1.4
        ch.attach(capsule(f"{ch.id}_thigh_{side}", P["limbR"], P["hipJ"] - P["knee"], (hx, 0, P["hipJ"]), ink, coll=c, outline=0), f"thigh.{side}")
        ch.attach(capsule(f"{ch.id}_shin_{side}", P["limbR"], P["knee"] - P["ankle"], (hx, 0, P["knee"]), ink, coll=c, outline=0), f"shin.{side}")
        _shoe(ch, side, hx)
