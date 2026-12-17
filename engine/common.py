"""Shared Blender helpers: toon materials, outlines, primitives, keyframing.

Everything in the engine is built from code so a production plan (JSON) fully determines
the scene. Units: metres-ish; characters are ~1.6 tall, facing -Y (towards the default camera).
"""
import math
import bmesh
import bpy
from mathutils import Matrix, Vector

FPS = 30
_mats = {}
SETTINGS = {"engine": "BLENDER_EEVEE", "outline": True}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    scn = bpy.context.scene
    scn.render.fps = FPS
    return scn


def hex_rgb(h, a=1.0):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    # sRGB -> linear
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), a)


def _scale(c, k):
    return (min(1, c[0] * k), min(1, c[1] * k), min(1, c[2] * k), 1)


def _pattern(nt, kind, scale=1.0):
    """Procedural fabric/surface pattern -> (factor socket, bump strength)."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    co = tc.outputs["Object"]
    if kind == "knit":
        # chevron knit: |fract(x*k) - .5| bends horizontal rows into Vs
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(co, sep.inputs[0])
        mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; mx.inputs[1].default_value = 28 * scale
        nt.links.new(sep.outputs[0], mx.inputs[0])
        pp = nt.nodes.new("ShaderNodeMath"); pp.operation = "PINGPONG"; pp.inputs[1].default_value = 0.5
        nt.links.new(mx.outputs[0], pp.inputs[0])
        mz = nt.nodes.new("ShaderNodeMath"); mz.operation = "MULTIPLY_ADD"
        mz.inputs[1].default_value = 34 * scale
        nt.links.new(sep.outputs[2], mz.inputs[0])
        nt.links.new(pp.outputs[0], mz.inputs[2])
        sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "SINE"
        m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = 6.2832
        nt.links.new(mz.outputs[0], m2.inputs[0]); nt.links.new(m2.outputs[0], sn.inputs[0])
        rng = nt.nodes.new("ShaderNodeMapRange"); rng.inputs["From Min"].default_value = -1
        nt.links.new(sn.outputs[0], rng.inputs["Value"])
        return rng.outputs["Result"], 0.35
    if kind == "denim":
        w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "DIAGONAL"
        w.inputs["Scale"].default_value = 90 * scale; w.inputs["Distortion"].default_value = 2.0
        nt.links.new(co, w.inputs["Vector"])
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 18 * scale
        nt.links.new(co, n.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMath"); mix.operation = "MULTIPLY_ADD"; mix.inputs[1].default_value = 0.55
        nt.links.new(w.outputs["Fac"], mix.inputs[0]); nt.links.new(n.outputs["Fac"], mix.inputs[2])
        return mix.outputs[0], 0.15
    if kind in ("rib", "cord"):
        w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "X"
        w.inputs["Scale"].default_value = (60 if kind == "rib" else 40) * scale
        nt.links.new(co, w.inputs["Vector"])
        return w.outputs["Fac"], 0.3
    if kind in ("paint", "plaster", "wood", "concrete", "fleece", "leather", "puffer", "canvas"):
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = {"paint": 2.5, "plaster": 4, "wood": 3, "concrete": 9, "fleece": 60, "leather": 30, "puffer": 6, "canvas": 120}[kind] * scale
        n.inputs["Detail"].default_value = 6 if kind in ("paint", "plaster", "concrete") else 2
        if kind == "wood":
            w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "RINGS"; w.inputs["Scale"].default_value = 2.5 * scale
            w.inputs["Distortion"].default_value = 6; w.inputs["Detail Scale"].default_value = 1.5
            nt.links.new(co, w.inputs["Vector"])
            return w.outputs["Fac"], 0.05
        nt.links.new(co, n.inputs["Vector"])
        return n.outputs["Fac"], {"paint": 0.02, "plaster": 0.08, "concrete": 0.1, "fleece": 0.15, "leather": 0.08, "puffer": 0.0, "canvas": 0.1}[kind]
    if kind == "camo":
        # blotchy 3-tone camouflage: noise quantised into flat steps
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 7 * scale
        n.inputs["Detail"].default_value = 3
        n.inputs["Distortion"].default_value = 0.6
        nt.links.new(co, n.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.interpolation_type = "STEPPED"
        mr.inputs["From Min"].default_value = 0.38
        mr.inputs["From Max"].default_value = 0.62
        mr.inputs["Steps"].default_value = 2
        nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
        return mr.outputs["Result"], 0.0
    if kind in ("plaid", "stripes"):
        wx = nt.nodes.new("ShaderNodeTexWave"); wx.wave_type = "BANDS"; wx.bands_direction = "Z"
        wx.wave_profile = "SAW" if kind == "plaid" else "SIN"
        wx.inputs["Scale"].default_value = (9 if kind == "plaid" else 11) * scale
        nt.links.new(co, wx.inputs["Vector"])
        st = nt.nodes.new("ShaderNodeMath"); st.operation = "GREATER_THAN"; st.inputs[1].default_value = 0.5
        nt.links.new(wx.outputs["Fac"], st.inputs[0])
        if kind == "stripes":
            return st.outputs[0], 0.0
        wz = nt.nodes.new("ShaderNodeTexWave"); wz.wave_type = "BANDS"; wz.bands_direction = "X"; wz.wave_profile = "SAW"
        wz.inputs["Scale"].default_value = 9 * scale
        nt.links.new(co, wz.inputs["Vector"])
        sz = nt.nodes.new("ShaderNodeMath"); sz.operation = "GREATER_THAN"; sz.inputs[1].default_value = 0.5
        nt.links.new(wz.outputs["Fac"], sz.inputs[0])
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"; add.inputs[1].default_value = 0.5
        nt.links.new(st.outputs[0], add.inputs[0]); nt.links.new(sz.outputs[0], add.inputs[2])
        add2 = nt.nodes.new("ShaderNodeMath"); add2.operation = "MULTIPLY"; add2.inputs[1].default_value = 0.5
        nt.links.new(sz.outputs[0], add2.inputs[0])
        nt.links.new(add2.outputs[0], add.inputs[2])
        return add.outputs[0], 0.04
    return None, 0


ROUGH = {"leather": 0.32, "puffer": 0.28, "plastic": 0.35, "metal": 0.25, "glass": 0.05, "skin": 0.55}


def toon(color, name=None, emission=0.0, rough=None, shade=0.58, rim=True, pattern=None, contrast=0.25, scale=1.0, metallic=0.0):
    """Stylised surface material.

    EEVEE / Cycles: soft principled shading with an optional procedural pattern (knit, denim,
    rib, leather, puffer, wood, painterly plaster...) that modulates colour and bump.
    Workbench (draft) just uses the flat viewport colour.
    """
    key = name or f"m_{color}_{emission}_{pattern}_{rough}_{scale}_{metallic}"
    if key in _mats:
        return _mats[key]
    base = hex_rgb(color) if isinstance(color, str) else color
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if emission > 0:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = base
        em.inputs["Strength"].default_value = emission
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    else:
        p = nt.nodes.new("ShaderNodeBsdfPrincipled")
        p.inputs["Roughness"].default_value = rough if rough is not None else ROUGH.get(pattern, 0.62)
        p.inputs["Metallic"].default_value = metallic
        try:
            p.inputs["Specular IOR Level"].default_value = 0.35
        except Exception:
            pass
        if pattern and pattern.startswith("img:"):
            # all-over printed fabric (e.g. a collection's camo): the image repeats over the garment,
            # box-projected in object space so it follows the piece as it moves
            import os as _os
            path, _, k = pattern[4:].partition("|")  # "img:<path>|<scale>"
            if k:
                scale *= float(k)
            if _os.path.exists(path):  # built even for Workbench boards, so the saved .blend renders the print
                tc = nt.nodes.new("ShaderNodeTexCoord")
                mp = nt.nodes.new("ShaderNodeMapping")
                mp.inputs["Scale"].default_value = (1.7 * scale, 1.7 * scale, 1.7 * scale)
                mp.inputs["Location"].default_value = (0.37, 0.21, 0.13)  # off-centre, so the mirror seam never lands mid-chest
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = bpy.data.images.load(path, check_existing=True)
                tex.projection = "BOX"
                tex.projection_blend = 0.35
                tex.extension = "MIRROR"
                nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
                nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
                hs = nt.nodes.new("ShaderNodeHueSaturation")  # prints read a touch dark, like dyed cotton
                hs.inputs["Value"].default_value = 0.92
                nt.links.new(tex.outputs["Color"], hs.inputs["Color"])
                nt.links.new(hs.outputs["Color"], p.inputs["Base Color"])
            else:
                p.inputs["Base Color"].default_value = base
            fac, bump_k = None, 0
            pattern = "__done__"
        elif SETTINGS["engine"] != "BLENDER_WORKBENCH" and pattern in ("planks", "tiles", "siding", "bricks"):
            br = nt.nodes.new("ShaderNodeTexBrick")
            tc = nt.nodes.new("ShaderNodeTexCoord")
            nt.links.new(tc.outputs["Object" if pattern != "siding" else "Object"], br.inputs["Vector"])
            br.inputs["Color1"].default_value = _scale(base, 0.88)
            br.inputs["Color2"].default_value = _scale(base, 1.08)
            br.inputs["Mortar"].default_value = _scale(base, 0.45)
            dims = {"planks": (1.0, 1.2, 0.16, 0.006), "tiles": (1.0, 0.5, 0.5, 0.01), "siding": (1.0, 4.0, 0.18, 0.012), "bricks": (1.0, 0.28, 0.09, 0.012)}[pattern]
            br.inputs["Scale"].default_value = dims[0] * scale
            br.inputs["Brick Width"].default_value = dims[1]
            br.inputs["Row Height"].default_value = dims[2]
            br.inputs["Mortar Size"].default_value = dims[3]
            br.offset = 0.5 if pattern != "planks" else 0.37
            br.inputs["Bias"].default_value = 0.0
            if pattern in ("planks",):
                grain = nt.nodes.new("ShaderNodeTexWave")
                grain.wave_type = "BANDS"
                grain.bands_direction = "X"
                grain.inputs["Scale"].default_value = 18 * scale
                grain.inputs["Distortion"].default_value = 8
                nt.links.new(tc.outputs["Object"], grain.inputs["Vector"])
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                mix.blend_type = "MULTIPLY"
                mix.inputs["Factor"].default_value = 0.18
                nt.links.new(br.outputs["Color"], mix.inputs["A"])
                rg = nt.nodes.new("ShaderNodeValToRGB")
                rg.color_ramp.elements[0].color = (0.75, 0.75, 0.75, 1)
                nt.links.new(grain.outputs["Fac"], rg.inputs["Fac"])
                nt.links.new(rg.outputs["Color"], mix.inputs["B"])
                nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
            else:
                nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
            b = nt.nodes.new("ShaderNodeBump")
            b.inputs["Strength"].default_value = 0.25
            b.inputs["Distance"].default_value = 0.005
            b.invert = True
            nt.links.new(br.outputs["Fac"], b.inputs["Height"])
            nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
            fac, bump_k = None, 0
            pattern = "__done__"
        elif SETTINGS["engine"] != "BLENDER_WORKBENCH" and pattern:
            fac, bump_k = _pattern(nt, pattern, scale)
        else:
            fac, bump_k = None, 0
        if fac is not None:
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].color = _scale(base, 1 - contrast)
            ramp.color_ramp.elements[1].color = _scale(base, 1 + contrast * 0.4)
            nt.links.new(fac, ramp.inputs["Fac"])
            nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
            if bump_k:
                b = nt.nodes.new("ShaderNodeBump")
                b.inputs["Strength"].default_value = bump_k
                b.inputs["Distance"].default_value = 0.01
                nt.links.new(fac, b.inputs["Height"])
                nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
        elif pattern != "__done__":
            p.inputs["Base Color"].default_value = base
        nt.links.new(p.outputs[0], out.inputs["Surface"])
    m.diffuse_color = base
    m.roughness = 0.8
    _mats[key] = m
    return m


def outline_mat():
    """Ink outline for the inverted hull. Faces of the hull pointing away from the camera are made
    transparent, so it works in EEVEE *and* Cycles (which ignores backface culling)."""
    if "outline" in _mats:
        return _mats["outline"]
    m = bpy.data.materials.new("outline")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.012, 0.008, 0.014, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mix = nt.nodes.new("ShaderNodeMixShader")
    lp = nt.nodes.new("ShaderNodeLightPath")
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lp.outputs["Is Camera Ray"], inv.inputs[1])
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    nt.links.new(geo.outputs["Backfacing"], mx.inputs[0])
    nt.links.new(inv.outputs[0], mx.inputs[1])
    # transparent for the near side of the hull and for every non-camera ray (no shadowing)
    nt.links.new(mx.outputs[0], mix.inputs[0])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = True
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    m.diffuse_color = (0, 0, 0, 1)
    _mats["outline"] = m
    return m


def image_mat(path, name, emission=1.0):
    """Unlit image material (screens, signage, logos). The image is used as-is, never altered."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Cubic"
    tex.extension = "CLIP"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = emission
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m, tex.image


def add_outline(obj, thickness=0.012):
    """Inverted-hull outline: a flipped, slightly inflated shell rendered back-faces only."""
    if not SETTINGS["outline"] or obj.type != "MESH":
        return
    obj.data.materials.append(outline_mat())
    mod = obj.modifiers.new("outline", "SOLIDIFY")
    mod.thickness = -abs(thickness)
    mod.offset = 1
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = len(obj.data.materials) - 1


def _finish(obj, color, name, smooth=True, subsurf=0, outline=0.012, mat=None):
    obj.name = name
    if smooth and obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
    if subsurf:
        m = obj.modifiers.new("subd", "SUBSURF")
        m.levels = subsurf
        m.render_levels = subsurf
    if mat is not None:
        obj.data.materials.append(mat)
    elif color is not None:
        obj.data.materials.append(toon(color))
    if outline:
        add_outline(obj, outline)
    return obj


def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def mesh_from_bm(bm, name):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return bpy.data.objects.new(name, me)


def sphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), color="#ffffff", segs=24, outline=0.01, mat=None, coll=None, cut_below=None, cut_above=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(8, segs // 2), radius=r)
    if cut_below is not None:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut_below * r], context="VERTS")
    if cut_above is not None:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > cut_above * r], context="VERTS")
    obj = mesh_from_bm(bm, name)
    obj.location = loc
    obj.scale = scale
    link(obj, coll)
    return _finish(obj, color, name, outline=outline, mat=mat)


def box(name, size, loc=(0, 0, 0), color="#cccccc", bevel=0.02, outline=0.008, mat=None, coll=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    obj = mesh_from_bm(bm, name)
    obj.location = loc
    obj.rotation_euler = rot
    link(obj, coll)
    if bevel:
        b = obj.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = 3
        b.limit_method = "NONE"
    return _finish(obj, color, name, smooth=bool(bevel), outline=outline, mat=mat)


def cylinder(name, r, depth, loc=(0, 0, 0), color="#cccccc", rot=(0, 0, 0), verts=24, outline=0.008, mat=None, coll=None, r2=None, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    obj = mesh_from_bm(bm, name)
    obj.location = loc
    obj.rotation_euler = rot
    link(obj, coll)
    if bevel:
        b = obj.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
    obj = _finish(obj, color, name, outline=outline, mat=mat)
    # Flat caps should not be smoothed into a blob.
    for p in obj.data.polygons:
        if len(p.vertices) > 4:
            p.use_smooth = False
    return obj


def capsule(name, r, length, loc=(0, 0, 0), color="#cccccc", rot=(0, 0, 0), outline=0.01, coll=None, r2=None, mat=None):
    """Rounded limb segment along local -Z from its origin (origin at the top joint)."""
    r2 = r if r2 is None else r2
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1)
    for v in bm.verts:
        t = (1 - v.co.z) / 2  # 0 at top, 1 at bottom
        rad = r + (r2 - r) * t
        top = v.co.z >= 0
        v.co.x *= rad
        v.co.y *= rad
        v.co.z = (v.co.z * rad) if top else (v.co.z * rad - length)
    obj = mesh_from_bm(bm, name)
    obj.location = loc
    obj.rotation_euler = rot
    link(obj, coll)
    return _finish(obj, color, name, outline=outline, mat=mat)


def torus(name, R, r, loc=(0, 0, 0), color="#cccccc", rot=(0, 0, 0), outline=0.006, coll=None, major_seg=32, minor_seg=10, mat=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=major_seg, minor_segments=minor_seg, location=loc, rotation=rot)
    obj = bpy.context.active_object
    if coll:
        for c in obj.users_collection:
            c.objects.unlink(obj)
        coll.objects.link(obj)
    return _finish(obj, color, name, outline=outline, mat=mat)


def cone(name, r, depth, loc=(0, 0, 0), color="#cccccc", rot=(0, 0, 0), coll=None, outline=0.006, mat=None):
    return cylinder(name, r, depth, loc, color, rot, r2=0.0, outline=outline, coll=coll, mat=mat)


def plane(name, w, h, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, color=None, coll=None):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=Vector((w, h, 1)), verts=bm.verts)
    obj = mesh_from_bm(bm, name)
    obj.location = loc
    obj.rotation_euler = rot
    link(obj, coll)
    # UVs so image textures map exactly once across the plane.
    me = obj.data
    uv = me.uv_layers.new()
    for loop in me.loops:
        co = me.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (co.x / w + 0.5, co.y / h + 0.5)
    if mat:
        me.materials.append(mat)
    elif color:
        me.materials.append(toon(color, rim=False))
    return obj


def empty(name, loc=(0, 0, 0), parent=None, coll=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    link(e, coll)
    if parent:
        e.parent = parent
    return e


def parent_keep(child, parent):
    mw = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    child.matrix_world = mw


def parent_to_bone(obj, arm, bone_name):
    """Rigidly attach an object to a bone, keeping its current world transform.

    Assumes the armature is in rest pose (characters are built at the origin, posed later).
    """
    if obj.parent is None:
        mw = obj.matrix_basis.copy()
    else:
        bpy.context.view_layer.update()
        mw = obj.matrix_world.copy()
    bone = arm.data.bones[bone_name]
    obj.parent = arm
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    obj.matrix_parent_inverse = (arm.matrix_basis @ bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted()
    obj.matrix_basis = mw


# ---------------------------------------------------------------- keyframes

def key(target, path, frame, value=None, index=-1):
    if value is not None:
        if index >= 0:
            getattr(target, path)[index] = value
        else:
            setattr(target, path, value)
    target.keyframe_insert(data_path=path, frame=frame, index=index)


def key_vis(obj, frame, visible):
    obj.hide_render = not visible
    obj.hide_viewport = not visible
    obj.keyframe_insert("hide_render", frame=frame)
    obj.keyframe_insert("hide_viewport", frame=frame)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp3(a, b, t):
    return Vector(a).lerp(Vector(b), t)


def angle_to(src, dst):
    """Z rotation that makes a -Y-facing object face from src towards dst."""
    d = Vector(dst) - Vector(src)
    return math.atan2(d.x, -d.y)


def set_interp_all(interp="BEZIER"):
    """Best-effort: works with both legacy and slotted (Blender 4.4+) actions."""
    for a in bpy.data.actions:
        curves = []
        try:
            curves = list(a.fcurves)
        except Exception:
            for layer in getattr(a, "layers", []):
                for strip in layer.strips:
                    for bag in getattr(strip, "channelbags", []):
                        curves.extend(bag.fcurves)
        for fc in curves:
            for kp in fc.keyframe_points:
                if fc.data_path.startswith("hide_"):
                    kp.interpolation = "CONSTANT"
                else:
                    kp.interpolation = interp


def smooth_series(xs, sigma):
    """Gaussian smoothing with clamped edges (pure Python; series are a few hundred samples)."""
    if sigma < 0.3 or len(xs) < 3:
        return list(xs)
    r = int(math.ceil(sigma * 3))
    w = [math.exp(-0.5 * (i / sigma) ** 2) for i in range(-r, r + 1)]
    n = len(xs)
    out = []
    for k in range(n):
        acc = tot = 0.0
        for j, wj in enumerate(w):
            i = min(n - 1, max(0, k + j - r))
            acc += xs[i] * wj
            tot += wj
        out.append(acc / tot)
    return out


def glitter_mat(color="#2B3448", flake="#8E949E", density=0.3, scale=300.0, name=None):
    """Glitter-coated denim under a fine mesh (the SS06 glitter jeans): a dark denim base, a field of
    tiny mirror flakes each tilted its own way (so they flash one by one as the leg or the light
    moves), and a faint mesh grid holding them on. Workbench gets the flat colour."""
    key = name or f"glitter_{color}_{flake}_{density}_{scale}"
    if key in _mats:
        return _mats[key]
    base = hex_rgb(color)
    m = bpy.data.materials.new(key)
    m.diffuse_color = _scale(base, 1.25)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    # built for every engine (Workbench boards use diffuse_color), so the saved .blend renders the glitter
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # --- denim base
    den = nt.nodes.new("ShaderNodeBsdfPrincipled")
    den.inputs["Roughness"].default_value = 0.7
    fac, _ = _pattern(nt, "denim", 1.0)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = _scale(base, 0.7)
    ramp.color_ramp.elements[1].color = _scale(base, 1.25)
    nt.links.new(fac, ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], den.inputs["Base Color"])
    # --- flakes: one Voronoi cell per flake; its random colour tilts the flake and decides if it is one
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor.outputs["Color"], sep.inputs["Color"])
    is_flake = nt.nodes.new("ShaderNodeMath")
    is_flake.operation = "GREATER_THAN"
    is_flake.inputs[1].default_value = 1.0 - density
    nt.links.new(sep.outputs["Red"], is_flake.inputs[0])
    tilt = nt.nodes.new("ShaderNodeVectorMath")
    tilt.operation = "SUBTRACT"
    tilt.inputs[1].default_value = (0.5, 0.5, 0.5)
    nt.links.new(vor.outputs["Color"], tilt.inputs[0])
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    sc.inputs["Scale"].default_value = 1.6
    nt.links.new(tilt.outputs[0], sc.inputs[0])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    addn = nt.nodes.new("ShaderNodeVectorMath")
    addn.operation = "ADD"
    nt.links.new(geo.outputs["Normal"], addn.inputs[0])
    nt.links.new(sc.outputs[0], addn.inputs[1])
    nrm = nt.nodes.new("ShaderNodeVectorMath")
    nrm.operation = "NORMALIZE"
    nt.links.new(addn.outputs[0], nrm.inputs[0])
    fl = nt.nodes.new("ShaderNodeBsdfPrincipled")
    fcol = hex_rgb(flake)
    hue = nt.nodes.new("ShaderNodeMix")  # flakes vary a little: silver, a touch of blue and gold
    hue.data_type = "RGBA"
    hue.inputs["A"].default_value = fcol
    hue.inputs["B"].default_value = (0.85, 0.8, 0.62, 1)
    nt.links.new(sep.outputs["Green"], hue.inputs["Factor"])
    nt.links.new(hue.outputs["Result"], fl.inputs["Base Color"])
    fl.inputs["Metallic"].default_value = 1.0
    fl.inputs["Roughness"].default_value = 0.08
    nt.links.new(nrm.outputs[0], fl.inputs["Normal"])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(is_flake.outputs[0], mix.inputs[0])
    nt.links.new(den.outputs[0], mix.inputs[1])
    nt.links.new(fl.outputs[0], mix.inputs[2])
    # --- the mesh layer: a faint dark square grid over everything
    grid = nt.nodes.new("ShaderNodeTexBrick")
    grid.inputs["Scale"].default_value = scale * 0.18
    grid.inputs["Mortar Size"].default_value = 0.06
    grid.offset = 0.0
    grid.squash = 1.0
    grid.inputs["Brick Width"].default_value = 0.5
    grid.inputs["Row Height"].default_value = 0.5
    grid.inputs["Color1"].default_value = (0, 0, 0, 1)
    grid.inputs["Color2"].default_value = (0, 0, 0, 1)
    grid.inputs["Mortar"].default_value = (1, 1, 1, 1)
    nt.links.new(tc.outputs["Object"], grid.inputs["Vector"])
    mesh = nt.nodes.new("ShaderNodeBsdfDiffuse")
    mesh.inputs["Color"].default_value = _scale(base, 0.45)
    gk = nt.nodes.new("ShaderNodeMath")
    gk.operation = "MULTIPLY"
    gk.inputs[1].default_value = 0.35
    nt.links.new(grid.outputs["Fac"], gk.inputs[0])
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(gk.outputs[0], mix2.inputs[0])
    nt.links.new(mix.outputs[0], mix2.inputs[1])
    nt.links.new(mesh.outputs[0], mix2.inputs[2])
    nt.links.new(mix2.outputs[0], out.inputs["Surface"])
    _mats[key] = m
    return m


def clawmark_mat(color="#4A73AE", paint="#0C0C0E", scale=1.0, amount=0.7, wax=False, name=None):
    """Dior Homme SS03 clawmark jeans: classic blue distressed denim painted over in matte black,
    the blue (and the white frayed weft) showing through in groups of 3-4 parallel diagonal
    scratches, like claw marks. wax=True gives the later glossy waxed black finish."""
    key = name or f"claw_{color}_{paint}_{scale}_{amount}_{wax}"
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(key)
    m.diffuse_color = hex_rgb(paint)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # --- the blue denim underneath, washed lighter where it was distressed
    den = nt.nodes.new("ShaderNodeBsdfPrincipled")
    den.inputs["Roughness"].default_value = 0.75
    fac, _ = _pattern(nt, "denim", 1.0)
    base = hex_rgb(color)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = _scale(base, 1.0)
    ramp.color_ramp.elements[1].color = (0.78, 0.84, 0.92, 1)  # white frayed weft
    ramp.color_ramp.elements[0].position = 0.72
    ramp.color_ramp.elements[1].position = 1.0
    L(fac, ramp.inputs["Fac"])
    L(ramp.outputs["Color"], den.inputs["Base Color"])
    # --- the black paint on top
    pb = nt.nodes.new("ShaderNodeBsdfPrincipled")
    pc = hex_rgb(paint)
    pb.inputs["Base Color"].default_value = pc
    pb.inputs["Roughness"].default_value = 0.18 if wax else 0.9
    if wax:
        pb.inputs["Coat Weight"].default_value = 0.6
    ptex = nt.nodes.new("ShaderNodeTexNoise")  # brush texture in the paint
    ptex.inputs["Scale"].default_value = 90 * scale
    L(tc.outputs["Object"], ptex.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    L(ptex.outputs["Fac"], bump.inputs["Height"])
    L(bump.outputs["Normal"], pb.inputs["Normal"])
    # --- claw scratches: thin parallel diagonal bands, kept only inside scattered claw patches
    oi = nt.nodes.new("ShaderNodeObjectInfo")  # every leg / stack ring gets its own scratches
    off = nt.nodes.new("ShaderNodeVectorMath")
    off.operation = "MULTIPLY_ADD"
    off.inputs[1].default_value = (0, 0, 0)
    L(tc.outputs["Object"], off.inputs[0])
    rv = nt.nodes.new("ShaderNodeCombineXYZ")
    L(oi.outputs["Random"], rv.inputs["X"])
    L(oi.outputs["Random"], rv.inputs["Z"])
    sc7 = nt.nodes.new("ShaderNodeVectorMath")
    sc7.operation = "SCALE"
    sc7.inputs["Scale"].default_value = 37.0
    L(rv.outputs[0], sc7.inputs[0])
    off.operation = "ADD"
    L(sc7.outputs[0], off.inputs[1])
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.55, 0.35)
    L(off.outputs[0], mp.inputs["Vector"])
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 26 * scale
    wave.inputs["Distortion"].default_value = 1.2
    wave.inputs["Detail"].default_value = 1.0
    L(mp.outputs["Vector"], wave.inputs["Vector"])
    band = nt.nodes.new("ShaderNodeMath")
    band.operation = "GREATER_THAN"
    band.inputs[1].default_value = 0.8
    L(wave.outputs["Fac"], band.inputs[0])
    sq = nt.nodes.new("ShaderNodeMapping")  # patches stretched along the scratch direction
    sq.inputs["Scale"].default_value = (2.5, 1.0, 0.45)
    L(mp.outputs["Vector"], sq.inputs["Vector"])
    patch = nt.nodes.new("ShaderNodeTexNoise")
    patch.inputs["Scale"].default_value = 7 * scale
    patch.inputs["Detail"].default_value = 3.0
    L(sq.outputs["Vector"], patch.inputs["Vector"])
    inpatch = nt.nodes.new("ShaderNodeMath")
    inpatch.operation = "GREATER_THAN"
    inpatch.inputs[1].default_value = 0.62 - 0.12 * amount
    L(patch.outputs["Fac"], inpatch.inputs[0])
    claw = nt.nodes.new("ShaderNodeMath")
    claw.operation = "MULTIPLY"
    L(band.outputs[0], claw.inputs[0])
    L(inpatch.outputs[0], claw.inputs[1])
    # rough edges: fine noise nibbles the scratch outlines
    fn = nt.nodes.new("ShaderNodeTexNoise")
    fn.inputs["Scale"].default_value = 260 * scale
    L(tc.outputs["Object"], fn.inputs["Vector"])
    edge = nt.nodes.new("ShaderNodeMath")
    edge.operation = "GREATER_THAN"
    edge.inputs[1].default_value = 0.38
    L(fn.outputs["Fac"], edge.inputs[0])
    keep = nt.nodes.new("ShaderNodeMath")
    keep.operation = "MULTIPLY"
    L(claw.outputs[0], keep.inputs[0])
    L(edge.outputs[0], keep.inputs[1])
    mix = nt.nodes.new("ShaderNodeMixShader")
    L(keep.outputs[0], mix.inputs[0])
    L(pb.outputs[0], mix.inputs[1])
    L(den.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs["Surface"])
    _mats[key] = m
    return m
