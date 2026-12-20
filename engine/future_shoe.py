"""The Future high-top, modelled from the product photos: a thin flat cupsole, a smooth swollen
leather upper with a rounded toe cap, no visible laces (a hidden strap folds across the tongue into
one smooth panel), a tall padded collar with a tan lining, a padded double-channel strap across the
ankle that closes on a tab on the outer side, and four small stitches on the back of the heel.

Variants are the versions the house made over the years: white, black, grey, a yellow sole,
metallic silver, pony hair, the cut-out pair, the see-through PVC pair, and the silver pair on the
SS26 runway. Every part is built in shoe space: origin at the ground under the ankle, toe toward -Y.
"""
import math

import bpy

from common import box, cylinder, sphere, torus, toon

VARIANTS = {
    # upper, sole, lining, pattern/finish
    "white": ("#F3F1EA", "#ECEAE2", "#C9A97A", None),
    "black": ("#151517", "#18181A", "#CDBF9E", None),
    "red": ("#A8161E", "#A0141C", "#E6DED0", None),
    "blue": ("#1E4FA6", "#1F4E78", "#E6DED0", None),
    "grey": ("#8C8C8E", "#ECEAE2", "#C9A97A", None),
    "yellow_sole": ("#F3F1EA", "#E6C21C", "#C9A97A", None),
    "metallic": ("#C9CCD2", "#ECEAE2", "#C9A97A", "metal"),
    "silver": ("#B9BCC2", "#E2E0DA", "#C9A97A", "metal"),
    "pony": ("#2E2420", "#ECEAE2", "#C9A97A", "pony"),
    "cutout": ("#F3F1EA", "#ECEAE2", "#C9A97A", "cutout"),
    "pvc": ("#F3F1EA", "#ECEAE2", "#C9A97A", "pvc"),
}


def _pvc_mat():
    key = "future_pvc"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.86, 0.9, 0.92, 1)
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Alpha"].default_value = 0.22
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
    m.diffuse_color = (0.86, 0.9, 0.92, 0.25)
    return m


def build(prefix, x, coll, k=1.0, variant="white", main=None, sole=None, outer=1):
    """One shoe centred on (x, 0). outer = +1 if the outer side is +X (left foot), -1 otherwise.
    Returns the list of created objects (world positions; the caller parents or attaches them)."""
    up_c, so_c, lin_c, fin = VARIANTS.get(variant, VARIANTS["white"])
    up_c = main or up_c
    so_c = sole or so_c
    w, L = 0.112 * k, 0.25 * k
    y0 = -0.045 * k
    sole_h = 0.028 * k
    o = []
    if fin == "metal":
        um = toon(up_c, metallic=0.9, rough=0.22, name=f"future_up_{variant}")
    elif fin == "pony":
        um = toon(up_c, pattern="fleece", rough=0.5, contrast=0.35, scale=3.0, name="future_pony")
    elif fin == "pvc":
        um = _pvc_mat()
    else:
        um = toon(up_c, pattern="leather", rough=0.34, contrast=0.08, name=f"future_up_{up_c}")
    cap_m = um if fin in ("pvc", "pony") else toon(up_c, pattern="leather", rough=0.3, contrast=0.06, name=f"future_cap_{up_c}") if fin != "metal" else um
    sm = toon(so_c, rough=0.6, pattern="concrete", scale=6.0, contrast=0.06, name=f"future_sole_{so_c}")
    seam_m = toon("#8E8A80" if fin != "metal" else "#7A7E86", rough=0.6, name=f"future_seamline_{variant}")

    # sole: thin flat cupsole with a rubber lip all round
    o.append(box(f"{prefix}_sole", (w * 1.07, L * 1.03, sole_h), (x, y0, sole_h / 2), None, mat=sm, bevel=0.009 * k, coll=coll, outline=0.004))
    o.append(box(f"{prefix}_lip", (w * 1.085, L * 1.045, 0.004 * k), (x, y0, sole_h - 0.002 * k), None, mat=sm, bevel=0.002, coll=coll, outline=0))
    # the serrated band round the top of the sole
    tm = toon(so_c, rough=0.7, name=f"future_teeth_{so_c}")
    n = 22
    for sd in (1, -1):
        for i in range(n):
            yy = y0 - L * 0.48 + L * 0.96 * (i + 0.5) / n
            o.append(box(f"{prefix}_tooth{sd}{i}", (0.004 * k, L * 0.96 / n * 0.6, 0.007 * k), (x + sd * w * 0.545, yy, sole_h * 0.62), None, mat=tm, bevel=0.001, coll=coll, outline=0))
    # the PVC pair: suede and foam sit visibly under the clear skin
    if fin == "pvc":
        suede = toon("#C2A27A", pattern="fleece", rough=0.9, contrast=0.2, name="future_pvc_suede")
        foam = toon("#E9E1CF", pattern="fleece", rough=0.95, contrast=0.1, name="future_pvc_foam")
        o.append(box(f"{prefix}_inner", (w * 0.86, L * 0.82, 0.062 * k), (x, y0 + L * 0.04, sole_h + 0.031 * k), None, mat=suede, bevel=0.025 * k, coll=coll, outline=0))
        o.append(cylinder(f"{prefix}_innershaft", 0.058 * k, 0.12 * k, (x, 0, sole_h + 0.12 * k), None, mat=foam, coll=coll, outline=0, r2=0.054 * k))
        o.append(box(f"{prefix}_heelfoam", (w * 0.7, 0.03 * k, 0.1 * k), (x, y0 + L * 0.42, sole_h + 0.08 * k), None, mat=suede, bevel=0.01, coll=coll, outline=0))
    # lower upper: a swollen, smooth leather body
    o.append(box(f"{prefix}_body", (w, L * 0.9, 0.074 * k), (x, y0 + L * 0.04, sole_h + 0.037 * k), None, mat=um, bevel=0.032 * k, coll=coll, outline=0.005))
    # rounded toe cap overlay
    cap = sphere(f"{prefix}_toecap", w * 0.535, (x, y0 - L * 0.3, sole_h + 0.006 * k), (1, 1.05, 0.62), None, mat=cap_m, coll=coll, cut_below=-0.05, outline=0.005)
    o.append(cap)
    # the hidden strap: one smooth panel folded across the tongue, from the toe cap up to the collar
    vp = box(f"{prefix}_vamp", (w * 0.88, L * 0.46, 0.03 * k), (x, y0 - L * 0.06, sole_h + 0.083 * k), None, mat=um, bevel=0.013 * k, coll=coll, outline=0.004)
    vp.rotation_euler = (0.5, 0, 0)
    o.append(vp)
    for sd in (1, -1):  # the panel's stitched edges
        e = box(f"{prefix}_vampseam{sd}", (0.003 * k, L * 0.44, 0.004 * k), (x + sd * w * 0.44, y0 - L * 0.06, sole_h + 0.1 * k), None, mat=seam_m, bevel=0, coll=coll, outline=0)
        e.rotation_euler = (0.5, 0, 0)
        o.append(e)
    # tall shaft round the ankle
    top = sole_h + 0.19 * k
    o.append(cylinder(f"{prefix}_shaft", 0.067 * k, 0.15 * k, (x, 0.004 * k, sole_h + 0.115 * k), None, mat=um, coll=coll, outline=0.005, r2=0.063 * k))
    o.append(box(f"{prefix}_heelcounter", (w * 0.82, 0.03 * k, 0.11 * k), (x, y0 + L * 0.45, sole_h + 0.06 * k), None, mat=cap_m, bevel=0.012 * k, coll=coll, outline=0.004))
    # padded collar and the tan lining showing at the top
    o.append(torus(f"{prefix}_collar", 0.064 * k, 0.012 * k, (x, 0.004 * k, top), None, mat=um, coll=coll, outline=0.003, major_seg=28, minor_seg=8))
    o.append(cylinder(f"{prefix}_lining", 0.058 * k, 0.03 * k, (x, 0.004 * k, top - 0.012 * k), None, mat=toon(lin_c, pattern="leather", rough=0.7, name=f"future_lining_{lin_c}"), coll=coll, outline=0))
    # the padded strap: a wide pillowed band across the front of the ankle, ending in a broad padded
    # flap on the outer side with a raised rounded border, closing on hidden Velcro
    for j, zz in enumerate((top - 0.03 * k, top - 0.062 * k)):
        b = torus(f"{prefix}_strap{j}", 0.07 * k, 0.015 * k, (x, -0.004 * k, zz), None, mat=um, coll=coll, outline=0.004, major_seg=28, minor_seg=10)
        b.scale = (1.0, 1.06, 1.0)
        o.append(b)
    o.append(torus(f"{prefix}_strapseam", 0.0755 * k, 0.0022 * k, (x, -0.004 * k, top - 0.046 * k), None, mat=seam_m, coll=coll, outline=0, major_seg=28, minor_seg=4))
    fx = x + outer * 0.079 * k
    o.append(box(f"{prefix}_flap", (0.02 * k, 0.11 * k, 0.074 * k), (fx, -0.012 * k, top - 0.046 * k), None, mat=um, bevel=0.009 * k, coll=coll, outline=0.003))
    for i, (dy, dz, ly, lz) in enumerate(((0, 0.03, 0.1, 0.012), (0, -0.03, 0.1, 0.012), (-0.048, 0, 0.012, 0.07), (0.048, 0, 0.012, 0.07))):
        o.append(box(f"{prefix}_flaprim{i}", (0.014 * k, ly * k, lz * k), (fx + outer * 0.008 * k, -0.012 * k + dy * k, top - 0.046 * k + dz * k), None, mat=um, bevel=0.005 * k, coll=coll, outline=0.002))
    o.append(box(f"{prefix}_flapedge", (0.003 * k, 0.112 * k, 0.076 * k), (fx - outer * 0.009 * k, -0.012 * k, top - 0.046 * k), None,
                 mat=toon(lin_c, rough=0.6, name=f"future_edge_{lin_c}"), bevel=0.004 * k, coll=coll, outline=0))
    # the back quarter seam running down from the collar
    for sd in (1, -1):
        o.append(box(f"{prefix}_qseam{sd}", (0.003 * k, 0.003 * k, 0.12 * k), (x + sd * 0.062 * k, 0.035 * k, sole_h + 0.09 * k), None, mat=seam_m, bevel=0, coll=coll, outline=0))
    # four small stitches on the back of the heel
    st = toon("#D9D4C8" if up_c != "#151517" else "#E8E4DA", name=f"future_stitch_{variant}")
    for i, (dx, dz) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        o.append(box(f"{prefix}_stitch{i}", (0.0035 * k, 0.003 * k, 0.009 * k), (x + dx * 0.008 * k, 0.07 * k, top - 0.075 * k + dz * 0.01 * k), None, mat=st, bevel=0, coll=coll, outline=0))
    # the cut-out pair: panels sliced away down the sides, as if with a utility knife
    if fin == "cutout":
        hole = toon("#1A1714", name="future_cut")
        for sd in (1, -1):
            for i, (yy, zz, sx, sz) in enumerate(((-0.02, 0.05, 0.08, 0.03), (0.04, 0.12, 0.05, 0.05), (-0.08, 0.03, 0.05, 0.02))):
                o.append(box(f"{prefix}_cut{sd}{i}", (0.004 * k, sx * k, sz * k), (x + sd * (w / 2 + 0.002 * k) if zz < 0.1 else x + sd * 0.067 * k, yy * k, sole_h + zz * k), None, mat=hole, bevel=0.004 * k, coll=coll, outline=0))
    return o


def pair(name, variant, coll, k=1.0, gap=0.075):
    """A pair standing side by side, for plinths and shelves. Returns the objects."""
    objs = []
    for sd in (-1, 1):
        objs += build(f"{name}{'L' if sd < 0 else 'R'}", sd * gap * k, coll, k=k, variant=variant, outer=sd)
    return objs
