"""Render presets, lighting and world setup."""
import math
import bpy

from common import SETTINGS, hex_rgb

PRESETS = {
    # Workbench: flat-shaded colour + outlines, ~1s/frame on CPU. For storyboards and previews.
    "draft": {"engine": "BLENDER_WORKBENCH", "scale": 0.5, "samples": 1},
    # EEVEE: true cel shading (Shader-to-RGB), key-light shadows. Fast on a GPU, a few s/frame on CPU.
    "final": {"engine": "BLENDER_EEVEE", "scale": 1.0, "samples": 16},
    # EEVEE at half resolution (upscaled by ffmpeg): ~4x faster than final on CPU.
    "standard": {"engine": "BLENDER_EEVEE", "scale": 0.5, "samples": 8},
    # Cycles: path traced, soft and slow; materials fall back to principled toon colours.
    "cycles": {"engine": "CYCLES", "scale": 0.5, "samples": 12},
}


def configure(preset="draft", width=1080, height=1920, fps=30):
    p = PRESETS.get(preset, PRESETS["draft"])
    SETTINGS["engine"] = p["engine"]
    SETTINGS["outline"] = True
    scn = bpy.context.scene
    r = scn.render
    r.engine = p["engine"]
    r.resolution_x = width
    r.resolution_y = height
    r.resolution_percentage = int(p["scale"] * 100)
    r.fps = fps
    r.film_transparent = False
    r.use_persistent_data = True
    try:
        scn.view_settings.view_transform = "Standard"
        scn.view_settings.look = "None"
    except Exception:
        pass
    if p["engine"] == "BLENDER_WORKBENCH":
        sh = scn.display.shading
        sh.light = "STUDIO"
        sh.color_type = "MATERIAL"
        sh.show_backface_culling = True
        sh.show_object_outline = False
        sh.show_cavity = True
        sh.cavity_type = "WORLD"
        sh.show_shadows = True
        sh.shadow_intensity = 0.35
        sh.show_specular_highlight = False
        scn.display.render_aa = "8"
    elif p["engine"] == "BLENDER_EEVEE":
        e = scn.eevee
        e.taa_render_samples = p["samples"]
        for attr, val in (("use_shadows", True), ("use_raytracing", False), ("shadow_ray_count", 1), ("shadow_step_count", 4)):
            if hasattr(e, attr):
                try:
                    setattr(e, attr, val)
                except Exception:
                    pass
    else:
        c = scn.cycles
        c.samples = p["samples"]
        c.use_denoising = True
        c.device = "CPU"
        c.max_bounces = 4
    return p


def finalize_lights(preset="draft"):
    """Call after the set is built. On CPU, EEVEE shadow maps dominate frame time: only the key light
    casts shadows (fill/bounce/practicals are soft toon fills anyway) and maps run at half resolution
    for the standard preset. Measured ~2.5x faster per frame with no visible loss in the toon look."""
    scn = bpy.context.scene
    if scn.render.engine != "BLENDER_EEVEE":
        return
    for o in scn.objects:
        if o.type == "LIGHT" and o.name != "key":
            o.data.use_shadow = False
    if hasattr(scn.eevee, "shadow_resolution_scale"):
        scn.eevee.shadow_resolution_scale = 0.5 if preset != "final" else 1.0


def lights(sky="#BFE3FF", ambient=0.6, sun_color="#FFF4E0", sun_energy=3.2, sun_angle=(52, 0, 35), fill=True):
    scn = bpy.context.scene
    world = bpy.data.worlds.new("world")
    scn.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = hex_rgb(sky)
    bg.inputs["Strength"].default_value = ambient
    world.color = hex_rgb(sky)[:3]
    sun_d = bpy.data.lights.new("key", "SUN")
    sun_d.energy = sun_energy
    sun_d.color = hex_rgb(sun_color)[:3]
    sun_d.angle = math.radians(8)
    sun = bpy.data.objects.new("key", sun_d)
    sun.rotation_euler = tuple(math.radians(a) for a in sun_angle)
    scn.collection.objects.link(sun)
    if fill:
        f = bpy.data.lights.new("rim", "SUN")
        f.energy = sun_energy * 0.35
        f.color = (0.75, 0.82, 1.0)
        f.use_shadow = False
        fo = bpy.data.objects.new("rim", f)
        fo.rotation_euler = (math.radians(65), 0, math.radians(200))
        scn.collection.objects.link(fo)
    return sun


def area_light(name, loc, energy=200, size=2.0, color="#FFFFFF", rot=(0, 0, 0)):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = energy
    d.size = size
    d.color = hex_rgb(color)[:3]
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o)
    return o


TIME_OF_DAY = {
    "morning": {"sky": "#CDE8FF", "sun_color": "#FFE9C7", "sun_energy": 3.0, "sun_angle": (60, 0, 60), "ambient": 0.65},
    "day": {"sky": "#BFE3FF", "sun_color": "#FFF6E8", "sun_energy": 3.4, "sun_angle": (45, 0, 30), "ambient": 0.7},
    "golden": {"sky": "#FFD6A8", "sun_color": "#FFC27A", "sun_energy": 3.0, "sun_angle": (70, 0, -50), "ambient": 0.6},
    "sunset": {"sky": "#E8875A", "sun_color": "#FF8A4A", "sun_energy": 2.0, "sun_angle": (82, 0, 170), "ambient": 0.42},
    "evening": {"sky": "#8E8CD8", "sun_color": "#FFB38A", "sun_energy": 2.2, "sun_angle": (75, 0, -40), "ambient": 0.5},
    "night": {"sky": "#27305C", "sun_color": "#9FB4FF", "sun_energy": 1.2, "sun_angle": (55, 0, 20), "ambient": 0.45},
}
