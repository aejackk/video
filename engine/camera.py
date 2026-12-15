"""Cinematic vertical (9:16) camera: shot sizes, angles and moves, with depth of field.

The camera is a normal Blender camera with a Track To constraint aimed at a "cam_target" empty;
both are keyframed, so the framing is fully editable in the saved .blend.
"""
import math

import bpy
from mathutils import Vector

from common import ease, smooth_series

SHOTS = ["establishing", "wide", "full", "medium", "medium_close", "close_up", "extreme_close", "two_shot",
         "over_shoulder", "insert", "pov", "low_angle", "high_angle", "top_down"]
MOVES = ["static", "push_in", "pull_out", "pan_left", "pan_right", "orbit_left", "orbit_right", "dolly_left", "dolly_right",
         "crane_up", "crane_down", "follow", "handheld", "whip_in", "zoom_punch", "tilt_up", "tilt_down"]

# frame height (scene units) that should fill the vertical frame, and where on the body to aim (0 feet .. 1 top of head)
FRAMING = {
    # tuned for big-headed toon proportions in a narrow 9:16 frame (width = height * 9/16)
    "establishing": (5.0, 0.55), "wide": (3.4, 0.55), "full": (2.4, 0.52), "medium": (1.75, 0.7), "medium_close": (1.3, 0.76),
    "close_up": (0.98, 0.82), "extreme_close": (0.62, 0.84), "two_shot": (2.0, 0.62), "over_shoulder": (1.5, 0.78),
    "insert": (0.5, 0.0), "pov": (0.7, 0.0), "low_angle": (2.0, 0.66), "high_angle": (2.3, 0.5), "top_down": (2.4, 0.0),
}

SENSOR = 36.0


def vfov(lens):
    return 2 * math.atan((SENSOR / 2) / lens)


def make_camera(lens=35.0):
    cd = bpy.data.cameras.new("cam")
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = SENSOR
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 200
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    tgt = bpy.data.objects.new("cam_target", None)
    tgt.empty_display_size = 0.1
    bpy.context.scene.collection.objects.link(tgt)
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam, tgt


def subject_point(actor, t, aim):
    """World point on an actor at height fraction aim (0 feet, 1 head top)."""
    p = actor.position_at(t)
    h = actor.P["height"]
    return Vector((p.x, p.y, p.z + h * aim))


def plan_shot(spec, actors, set_info, duration, fps, focus_points=None, seed=0):
    """Compute and key the camera for one scene.

    spec: {shot, move, subjects: [actor ids], target: prop/mark name, angle: front|left|right|behind, lens, dof}
    actors: id -> Actor ; focus_points: name -> world Vector (props / surfaces)
    """
    shot = spec.get("shot") if spec.get("shot") in FRAMING else "medium"
    move = spec.get("move") if spec.get("move") in MOVES else "static"
    lens = float(spec.get("lens") or {"establishing": 24, "wide": 28, "full": 32, "two_shot": 32, "low_angle": 24, "high_angle": 28,
                                       "top_down": 28, "insert": 50, "extreme_close": 50, "close_up": 45, "pov": 35}.get(shot, 40))
    cam, tgt = make_camera(lens)
    subs = [actors[s] for s in (spec.get("subjects") or []) if s in actors]
    if not subs and actors and shot not in ("insert",):
        subs = list(actors.values())[:2]
    focus_points = focus_points or {}
    ftarget = spec.get("target")
    fp = focus_points.get(ftarget) if ftarget else None
    aim_h = float(spec["aim"]) if isinstance(spec.get("aim"), (int, float)) else FRAMING[shot][1]
    frame_h = float(spec["frame"]) if isinstance(spec.get("frame"), (int, float)) else FRAMING[shot][0]
    fov = vfov(lens)

    floor_acts = ("open_box", "pick_up", "put_down")

    def low_w(t):
        """0..1: how much a subject is busy at floor level around t (smoothed so the camera eases)."""
        if shot in ("insert", "pov", "top_down", "over_shoulder") or not subs:
            return 0.0
        hits = 0
        for k in range(9):
            tt = t + (k - 4) * 0.12
            for a in subs:
                b = a.beat_at(tt)[0] if hasattr(a, "beat_at") else None
                if b and b.get("start", 0) <= tt < b.get("end", 0) and b.get("action") in floor_acts:
                    hits += 1
                    break
        return ease(hits / 9)

    def center_at(t):
        if shot in ("insert", "pov", "top_down") and fp is not None:
            return Vector(fp)
        if not subs:
            st = set_info.get("camera", {}).get("target", (0, 0, 1))
            return Vector(st)
        w = low_w(t)
        ah = aim_h if shot != "two_shot" else 0.62
        pts = [subject_point(a, t, ah + (0.4 - ah) * w) for a in subs]
        c = sum(pts, Vector()) / len(pts)
        if shot in ("full", "wide", "establishing"):
            c.z = max(c.z, 0.75)
        return c

    # base frame height: two-shots must also fit the subjects' horizontal spread (9:16 frame)
    def height_needed(t):
        hgt = frame_h + max(0.0, 2.1 - frame_h) * low_w(t)
        if len(subs) >= 2 and shot in ("two_shot", "wide", "full", "medium", "low_angle", "high_angle"):
            xs = [a.position_at(t) for a in subs]
            spread = max((p - q).length for p in xs for q in xs)
            hgt = max(hgt, (spread + 0.9) * 16 / 9)
        return hgt

    # direction the camera looks from
    ang = spec.get("angle") or "front"
    base_az = {"front": 0.0, "left": -28.0, "right": 28.0, "three_quarter_left": -40.0, "three_quarter_right": 40.0, "behind": 180.0, "side_left": -85.0, "side_right": 85.0}.get(ang, 0.0)
    base_az += (seed % 7 - 3) * 2.5
    elev = {"low_angle": -0.32, "high_angle": 0.55, "top_down": 1.35}.get(shot, 0.06)

    def place(t):
        u = t / max(0.1, duration)
        e = ease(u)
        c = center_at(t)
        hgt = height_needed(t)
        dist = (hgt / 2) / math.tan(fov / 2)
        az = base_az
        el = elev
        off = Vector((0, 0, 0))
        if move == "push_in":
            dist *= 1.0 - 0.28 * e
        elif move == "pull_out":
            dist *= 0.75 + 0.3 * e
        elif move == "whip_in":
            dist *= 1.0 - 0.35 * ease(min(1.0, u * 4))
        elif move in ("orbit_left", "orbit_right"):
            az += (-1 if move == "orbit_left" else 1) * 32 * (e - 0.5)
        elif move in ("pan_left", "pan_right"):
            off.x = (-1 if move == "pan_left" else 1) * 0.6 * (e - 0.5)
        elif move in ("dolly_left", "dolly_right"):
            az += (-1 if move == "dolly_left" else 1) * 12 * (e - 0.5)
            off.x = (-1 if move == "dolly_left" else 1) * 0.5 * (e - 0.5)
        elif move in ("crane_up", "crane_down"):
            el += (0.45 if move == "crane_up" else -0.45) * (e - 0.5)
        elif move in ("tilt_up", "tilt_down"):
            c = c + Vector((0, 0, (0.4 if move == "tilt_up" else -0.4) * (e - 0.5)))
        a = math.radians(az)
        d = Vector((math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), math.sin(el)))
        if shot == "over_shoulder" and len(subs) >= 2:
            # behind subject 0's shoulder, looking at subject 1
            A = subject_point(subs[0], t, 0.8)
            B = subject_point(subs[1], t, 0.8)
            v = (B - A)
            v.z = 0
            v.normalize()
            side = Vector((-v.y, v.x, 0)) * 0.32
            loc = A - v * 0.75 + side + Vector((0, 0, 0.12))
            return loc, B
        if shot == "pov" and subs:
            A = subject_point(subs[0], t, 0.85)
            look = c if fp is not None else A + Vector((0, -1, -0.2))
            return A + (look - A).normalized() * 0.15, look
        if shot == "top_down":
            return c + Vector((0.01, -0.3, dist)), c
        loc = c + d * dist + off
        loc.z = max(0.25, loc.z)
        # stay inside the room (walls are only modelled where the set needs them)
        b = set_info.get("bounds")
        if b:
            loc.x = min(max(loc.x, b[0]), b[1])
            loc.y = min(max(loc.y, b[2]), b[3])
            loc.z = min(loc.z, b[4])
        return loc, c + off * 0.6

    handheld = move == "handheld" or spec.get("shake")
    n = int(round(duration * fps))
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    frames = list(range(0, n + 1))
    samples = [place(f / fps) for f in frames]
    # Camera operators don't jerk: heavy temporal smoothing of position and aim (subjects walking,
    # gesturing or bobbing no longer shake the frame). Shot moves are slow eases, so they survive.
    sig = 0.22 * fps
    if shot not in ("over_shoulder", "pov"):
        locs = [smooth_series([sm[0][i] for sm in samples], sig) for i in range(3)]
        aims = [smooth_series([sm[1][i] for sm in samples], sig * 0.8) for i in range(3)]
    else:
        locs = [smooth_series([sm[0][i] for sm in samples], sig * 0.5) for i in range(3)]
        aims = [smooth_series([sm[1][i] for sm in samples], sig * 0.5) for i in range(3)]
    for k, f in enumerate(frames):
        t = f / fps
        loc = Vector((locs[0][k], locs[1][k], locs[2][k]))
        aim = Vector((aims[0][k], aims[1][k], aims[2][k]))
        if handheld:
            kk = 0.012 if move == "handheld" else 0.006
            loc = loc + Vector((kk * math.sin(t * 7.1) + kk * 0.5 * math.sin(t * 13.3), kk * 0.4 * math.sin(t * 5.3), kk * math.sin(t * 9.7 + 1)))
            aim = aim + Vector((kk * 0.6 * math.sin(t * 6.1 + 2), 0, kk * 0.6 * math.sin(t * 8.3)))
        cam.location = loc
        cam.keyframe_insert("location", frame=f)
        tgt.location = aim
        tgt.keyframe_insert("location", frame=f)
    if move == "zoom_punch":
        cd = cam.data
        f0 = int(n * 0.35)
        cd.lens = lens
        cd.keyframe_insert("lens", frame=f0)
        cd.lens = lens * 1.45
        cd.keyframe_insert("lens", frame=f0 + 4)
    prefs.keyframe_new_interpolation_type = old
    # depth of field like the reference: subject crisp, room softly blurred
    if spec.get("dof", True):
        cam.data.dof.use_dof = True
        cam.data.dof.focus_object = tgt
        cam.data.dof.aperture_fstop = {"insert": 1.2, "extreme_close": 1.4, "close_up": 1.6, "medium_close": 1.8, "pov": 1.6}.get(shot, 2.4)
    return cam
