"""Blender entry point: build, animate, save and render one job.

    blender -b --factory-startup --python engine/run.py -- job.json

Modes:
  scene             full animated scene -> editable .blend + PNG frames (resumable)
  storyboard        same scene, rendered as a few stills (fast draft look) for plan review
  character_preview one character in the studio -> front + three-quarter stills (+ optional .blend)

Progress is printed as single lines the server parses:  @@PROGRESS {"stage": ..., "done": n, "total": m}
"""
import json
import math
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import animate  # noqa: E402
import camera  # noqa: E402
import character  # noqa: E402
import common  # noqa: E402
import look  # noqa: E402
import props  # noqa: E402
import sets  # noqa: E402


def progress(stage, done=0, total=0, **extra):
    print("@@PROGRESS " + json.dumps({"stage": stage, "done": done, "total": total, **extra}), flush=True)


def load_job():
    argv = sys.argv
    path = argv[argv.index("--") + 1]
    with open(path) as f:
        return json.load(f)


def configure(job):
    common.reset_scene()
    fps = int(job.get("fps", 30))
    look.configure(job.get("preset", "draft"), int(job.get("width", 1080)), int(job.get("height", 1920)), fps)
    return fps


# ------------------------------------------------------------------ scene

HAND_PROPS = {"phone": "R", "sneaker": "R", "hoodie_folded": "R", "shopping_bag": "R", "mug": "R", "glass": "R", "shoebox": "R",
              "package": "R", "package_small": "R", "jacket_hanger": "R", "jeans_hanging": "R", "jeans_folded": "R",
              "chelsea_boots": "R", "leather_jacket": "R", "puffer_jacket": "R", "bomber_coat": "R", "camo_sweater": "R",
              "bst_black": "R", "bst_denim": "R", "bst_tan": "R", "bst_blue": "R", "dnk_black": "R", "dnk_worn": "R", "dnk_white": "R", "dnk_crosses": "R", "rov_suede": "R", "rov_nylon": "R", "rov_leather": "R", "rov_bumper": "R", "ram_jumbo": "R", "ram_low": "R", "ram_pony": "R", "ram_felt": "R", "geo_black": "R", "geo_white": "R", "geo_allblack": "R", "arena_black": "R", "arena_grey": "R", "arena_red": "R", "arena_blue": "R", "arena_white": "R", "af1_eyes": "R", "af1_plain": "R", "gat_white": "R", "gat_black": "R", "gat_vintage": "R", "gat_graffiti": "R", "ac_jeans": "R", "ac_jeans_back": "R", "felt_heart": "R",
              "bondage_pants": "R", "hightops": "R", "vc_crewneck": "R", "vc_hoodie": "R", "vc_raglan_tee": "R",
              "n9_hoodie": "R", "n9_hoodie_tan": "R", "n9_longsleeve": "R", "n9_longsleeve_green": "R", "n9_shorts": "R", "n9_cargo": "R", "n9_slipons": "R",
              **{f"uc68_{c}": "R" for c in ("red", "blue", "navy", "yellow", "black", "orange", "silver")}}


def phone_in_hand():
    # phone long axis along the hand bone, screen facing back towards the character's face
    return Matrix.Translation((0.0, 0.035, 0.0)) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((0, 0, -0.06))


HOOK_Z = {"jeans_hanging": 1.135, "leather_jacket": 0.735, "jacket_hanger": 0.62, "puffer_jacket": 0.86, "bomber_coat": 1.02,
          "camo_sweater": 0.7, "bondage_pants": 1.135, "vc_crewneck": 0.74, "vc_hoodie": 0.76, "vc_raglan_tee": 0.7,
          "n9_hoodie": 0.76, "n9_hoodie_tan": 0.76, "n9_longsleeve": 0.72, "n9_longsleeve_green": 0.72, "n9_shorts": 1.135, "n9_cargo": 1.135, "ac_jeans": 1.135, "ac_jeans_back": 1.135,
          **{f"uc68_{c}": 1.135 for c in ("red", "blue", "navy", "yellow", "black", "orange", "silver")}}


def item_in_hand(kind):
    if kind in HOOK_Z:
        # held by the hanger's hook; the garment hangs from the hand back along the forearm
        return Matrix.Translation((0.0, 0.05, 0.0)) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Translation((0, 0, -HOOK_Z[kind]))
    if kind == "phone":
        return phone_in_hand()
    if kind.startswith(("geo_", "ram_", "rov_", "dnk_", "bst_")):
        # a tall shoe: held lower, so the tongue stays under the chin
        turn = Matrix.Rotation(-0.95, 4, "Z") if kind == "dnk_crosses" else Matrix.Identity(4)  # turned so the cross on the tongue shows
        return Matrix.Translation((0.03, 0.03, 0.0)) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation((-0.13, 0, -0.2)) @ turn
    if kind.startswith(("af1_", "arena_")):
        # held up in front of the hand, so the printed side and the text face the camera
        return Matrix.Translation((0.03, 0.03, 0.0)) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation((-0.13, 0, -0.065))
    if kind.startswith("gat_"):
        # resting on the raised hand, outer side to the camera
        return Matrix.Translation((0.03, 0.03, 0.0)) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation((0, 0, -0.09))
    if kind == "felt_heart":
        return Matrix.Translation((0.0, 0.05, 0.0)) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Translation((0, 0, 0.06)) @ Matrix.Rotation(math.pi, 4, "Y")
    if kind in ("sneaker", "mug", "glass"):
        return Matrix.Translation((0.0, 0.06, -0.03)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    return Matrix.Translation((0.0, 0.08, 0.0)) @ Matrix.Rotation(math.pi / 2, 4, "X")


def build_scene(job, fps, for_storyboard=False):
    t_start = time.time()
    duration = float(job.get("duration", 4.0))
    seed = int(job.get("seed") or 1)
    scn = bpy.context.scene
    set_opts = dict(job.get("set") or {})
    set_opts.setdefault("seed", seed)
    progress("set", 0, 1)
    info = sets.build(set_opts.get("id", "bedroom"), set_opts)
    marks, surfaces, seats = info["marks"], info["surfaces"], info["seats"]
    floor_z = info.get("floor_z", 0.0)
    scene_props = dict(info["props"])

    # ---------------------------------------------------------------- actors
    progress("characters", 0, len(job.get("actors") or []))
    cast = job.get("cast") or {}
    actors = {}
    for i, a in enumerate(job.get("actors") or []):
        aid = a["id"]
        spec = cast.get(aid) or {}
        ch = character.build(aid, spec)
        mark = a.get("mark") or ["center", "left", "right", "front"][i % 4]
        if mark in seats:
            x, y, yaw = seats[mark]
        elif mark in marks:
            x, y, yaw = marks[mark]
        elif isinstance(mark, (list, tuple)):
            x, y, yaw = (list(mark) + [0, 0, 0])[:3]
        else:
            x, y, yaw = marks.get("center", (0, 0, 0))
        if a.get("yaw") is not None:
            yaw = a["yaw"]
        act = animate.Actor(ch, fps, seed=seed + i, home=(x, y, floor_z), yaw=math.radians(yaw))
        act.default_emotion = a.get("emotion") or "neutral"
        if a.get("sitting") or mark in seats:
            act.start_seated = True
        actors[aid] = act
        progress("characters", i + 1, len(job.get("actors") or []))

    # ---------------------------------------------------------------- props from the plan
    screens = set_opts.get("screens") or {}
    for p in job.get("props") or []:
        pid = p["id"]
        kind = p.get("type", "package")
        opts = dict(p.get("opts") or {})
        if kind == "phone" and screens.get("phone"):
            opts.setdefault("screen", screens["phone"])
        if kind == "laptop" and screens.get("laptop"):
            opts.setdefault("screen", screens["laptop"])
        if kind in ("shopping_bag", "logo_sign") and set_opts.get("logo"):
            opts.setdefault("logo", set_opts["logo"])
        obj = props.build(kind, pid, opts, info["collection"])
        at = p.get("at")
        loc, yaw = None, p.get("yaw", 0)
        if isinstance(at, (list, tuple)):
            loc = Vector((list(at) + [0, 0, 0])[:3])
        elif at in surfaces:
            loc = Vector(surfaces[at])
        elif at in marks:
            mx, my, myaw = marks[at]
            loc = Vector((mx, my, floor_z))
        elif at in actors:
            ap = actors[at].home
            loc = Vector((ap.x + 0.15, ap.y - 0.45, floor_z))
        else:
            loc = Vector(surfaces.get("floor", (0.4, -0.6, floor_z)))
        obj.location = loc
        obj.rotation_euler = (0, 0, math.radians(yaw))
        obj["kind"] = kind
        scene_props[pid] = obj
        # a hanging garment left on the floor (not on a surface, never held) gets a stand to hang from
        handled = any(b.get("prop") == pid or b.get("target") == pid for b in job.get("beats") or []) or \
            any(s.get("holding") == pid for s in job.get("actors") or [])
        if kind in props.HANGING and (at not in surfaces or at == "floor") and not handled:
            st = props.garment_stand(f"{pid}_stand", props.hook_height(obj), info["collection"])
            st.location = obj.location.copy()
            st.rotation_euler = obj.rotation_euler.copy()
            if p.get("hidden_until") is not None:  # appears together with the garment
                for o in [st] + list(st.children_recursive):
                    o.hide_render = True
                    o.keyframe_insert("hide_render", frame=0)
                    o.hide_render = False
                    o.keyframe_insert("hide_render", frame=int(float(p["hidden_until"]) * fps))
        if p.get("hidden_until") is not None:
            for o in [obj] + list(obj.children_recursive):
                o.hide_render = True
                o.keyframe_insert("hide_render", frame=0)
                o.hide_render = False
                o.keyframe_insert("hide_render", frame=int(float(p["hidden_until"]) * fps))

    # ---------------------------------------------------------------- resolve targets
    def resolve(target, from_pos, actor=None):
        if target is None:
            return None
        if isinstance(target, (list, tuple)):
            return Vector((target[0], target[1], 0))
        if target in seats:
            x, y, _ = seats[target]
            return Vector((x, y, 0))
        if target in marks:
            x, y, _ = marks[target]
            return Vector((x, y, 0))
        if target in actors:
            other = actors[target]
            op = other.home
            for (t0, t1, p0, p1, k) in other.path:
                op = p1
            if from_pos is None:
                return Vector(op)
            v = Vector(from_pos) - Vector(op)
            v.z = 0
            if v.length < 1e-3:
                v = Vector((1, 0, 0))
            return Vector(op) + v.normalized() * 0.7
        if target in scene_props:
            o = scene_props[target]
            op = o.matrix_world.translation.copy() if o.parent is None else o.location.copy()
            op.z = 0
            if from_pos is None:
                return op
            v = Vector(from_pos) - op
            v.z = 0
            if v.length < 1e-3:
                v = Vector((0, -1, 0))
            return op + v.normalized() * 0.5
        if target == "camera":
            return None
        return None

    # ---------------------------------------------------------------- beats & lines
    beats_by = {aid: [] for aid in actors}
    for b in job.get("beats") or []:
        if b.get("actor") in beats_by:
            nb = dict(b)
            nb["start"] = float(b.get("start", 0))
            nb["end"] = float(b.get("end", nb["start"] + 1.5))
            if nb.get("action") not in animate.ACTIONS:
                nb["action"] = "idle"
            beats_by[b["actor"]].append(nb)
    for aid, a in actors.items():
        bl = beats_by[aid]
        if getattr(a, "start_seated", False) and not any(b["action"] in ("sit", "sit_type") for b in bl):
            bl.insert(0, {"action": "sit", "start": 0.0, "end": 0.01, "instant": True})
        animate.plan_actor(a, bl, duration, marks, resolve)
    for ln in job.get("lines") or []:
        sp = ln.get("speaker")
        if sp in actors:
            actors[sp].lines.append(ln)
    progress("animate", 0, len(actors))
    step = int(job.get("anim_step", 1))
    kinds = {q.get("id"): q.get("type") for q in job.get("props") or []}
    for spec in job.get("actors") or []:
        if spec["id"] in actors and kinds.get(spec.get("holding")) in ("ac_jeans", "ac_jeans_back", "af1_eyes", "af1_plain", "bst_black", "bst_denim", "bst_tan", "bst_blue", "dnk_black", "dnk_worn", "dnk_white", "dnk_crosses", "rov_suede", "rov_nylon", "rov_leather", "rov_bumper", "ram_jumbo", "ram_low", "ram_pony", "ram_felt", "geo_black", "geo_white", "geo_allblack", "arena_black", "arena_grey", "arena_red", "arena_blue", "arena_white"):
            actors[spec["id"]].hangs = True
    animate.bake(list(actors.values()), fps, duration, step=step)
    progress("animate", len(actors), len(actors))

    # ---------------------------------------------------------------- prop interactions
    # A box that is opened out of reach is brought to the floor in front of whoever opens it.
    for aid, a in actors.items():
        for b in a.beats:
            pid = b.get("prop")
            if b["action"] != "open_box" or pid not in scene_props:
                continue
            obj = scene_props[pid]
            pos = a.position_at(b["start"])
            here = obj.location  # matrix_world is stale for freshly built objects
            if (Vector((here.x, here.y)) - Vector((pos.x, pos.y))).length > 0.75:
                yaw = a.yaw_at(b["start"])
                fwd = Vector((math.sin(yaw), -math.cos(yaw), 0))
                obj.location = Vector((pos.x, pos.y, floor_z)) + fwd * 0.42
                obj.rotation_euler = (0, 0, yaw)

    events = {}
    for aid, a in actors.items():
        for b in a.beats:
            act = b["action"]
            pid = b.get("prop") or (b.get("target") if b.get("target") in scene_props else None)
            if act in ("use_phone", "scroll_phone") and not pid:
                pid = f"{aid}_phone"
                if pid not in scene_props:
                    ph = props.build("phone", pid, {"screen": screens.get("phone")}, info["collection"])
                    ph.scale = (1.6, 1.6, 1.6)  # cartoon-sized so the screen reads on a phone display
                    scene_props[pid] = ph
                    ph.location = (0, 0, -5)
            if not pid or pid not in scene_props:
                continue
            obj = scene_props[pid]
            kind = obj.get("kind", "")
            if act in ("use_phone", "scroll_phone", "show_item"):
                events.setdefault(pid, []).append((b["start"], a.rig, "R", item_in_hand(kind)))
            elif act == "pick_up":
                events.setdefault(pid, []).append((b["start"] + (b["end"] - b["start"]) * 0.5, a.rig, "R", None))
            elif act == "put_down":
                dst = b.get("target")
                place = None
                if dst in surfaces:
                    place = Vector(surfaces[dst])
                events.setdefault(pid, []).append((b["start"] + (b["end"] - b["start"]) * 0.5, None, None, place))
            elif act == "give":
                rec = b.get("target") if b.get("target") in actors else None
                if rec:
                    events.setdefault(pid, []).append((b["start"] + (b["end"] - b["start"]) * 0.6, actors[rec].rig, "R", None))
            elif act in ("open_box",) and obj.get("openable"):
                props.open_flaps(obj, b["start"] + 0.3, min(b["end"], b["start"] + 1.1), fps)
            elif act == "unbox_reveal":
                events.setdefault(pid, []).append((b["start"] + 0.05, a.rig, "R", item_in_hand(kind)))
            elif act == "carry":
                events.setdefault(pid, []).append((b["start"], a.rig, "R", None))
    for aid, a in actors.items():
        hold = None
        for spec in job.get("actors") or []:
            if spec["id"] == aid:
                hold = spec.get("holding")
        if hold and hold in scene_props:
            kind = scene_props[hold].get("kind", "")
            events.setdefault(hold, []).insert(0, (0.0, a.rig, HAND_PROPS.get(kind, "R"), item_in_hand(kind)))
    for pid, evs in events.items():
        evs.sort(key=lambda e: e[0])
        if scene_props[pid].get("kind") in ("ac_jeans", "ac_jeans_back"):
            _hang(scene_props[pid], evs[0][1], int(round(duration * fps)))
            continue
        _attach(scene_props[pid], evs, fps)

    # ---------------------------------------------------------------- camera
    focus = {}
    bpy.context.view_layer.update()  # props were just placed: refresh world matrices before aiming at them
    for name, o in scene_props.items():
        if o is None:
            continue
        p = o.matrix_world.translation.copy()
        h = o.get("height", 0.2) if hasattr(o, "get") else 0.2
        focus[name] = p + Vector((float(o.get("focus_x", 0.0)) if hasattr(o, "get") else 0.0, 0, float(h) * 0.6 if isinstance(h, (int, float)) else 0.1))
    for name, (x, y, z) in surfaces.items():
        focus.setdefault(name, Vector((x, y, z + 0.1)))
    cam_spec = dict(job.get("camera") or {})
    camera.plan_shot(cam_spec, actors, info, duration, fps, focus, seed=seed)

    n = int(round(duration * fps))
    scn.frame_start = 0
    scn.frame_end = max(0, n - 1)
    scn.frame_set(0)
    progress("built", 1, 1, seconds=round(time.time() - t_start, 2))
    return actors, info, n


def _hang(obj, rig, n, k=0.76):
    """A garment held up by its hanger: it follows the right hand but always hangs straight down, out in
    front of the body and to the side, so the whole piece shows while the actor walks or stands."""
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR"
    obj.scale = (k, k, k)
    hook = float(obj.get("hook_z", 1.135)) * k
    pts = []
    for f in range(0, n + 1):
        bpy.context.scene.frame_set(f)
        hw = rig.matrix_world @ rig.pose.bones["hand.R"].matrix
        fw = rig.matrix_world.to_3x3() @ Vector((0, -1, 0))
        pts.append((hw.translation.copy(), math.atan2(fw.x, -fw.y)))
    for f, (h, yaw) in enumerate(pts):
        prev = pts[max(0, f - 4)][0]
        sway = max(-0.12, min(0.12, (h.x - prev.x) * 0.9))
        out = Vector((-0.03 * math.cos(yaw) + 0.1 * math.sin(yaw), -0.03 * math.sin(yaw) - 0.1 * math.cos(yaw), 0))
        obj.location = h + out + Vector((sway * hook, 0, 0.02 - hook))
        obj.rotation_euler = (0, sway, yaw)
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_euler", frame=f)
    obj["height"], obj["focus_x"] = 1.12 * k, 0.165 * k  # a close-up aimed at the piece lands on the torn heart
    prefs.keyframe_new_interpolation_type = old


def _attach(obj, evs, fps):
    """Like animate.attach_events, with optional explicit hand-space transforms and drop spots."""
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "CONSTANT"
    cons = {}
    obj.keyframe_insert("location", frame=0)
    obj.keyframe_insert("rotation_euler", frame=0)
    for t, rig, side, extra in evs:
        f = max(0, int(round(t * fps)))
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        M = obj.matrix_world.copy()
        for c in cons.values():
            c.influence = 0.0
            c.keyframe_insert("influence", frame=f)
        if rig is not None:
            key = (rig.name, side)
            if key not in cons:
                c = obj.constraints.new("CHILD_OF")
                c.target = rig
                c.subtarget = f"hand.{side}"
                c.name = f"hold_{rig.name}_{side}"
                c.set_inverse_pending = False
                c.inverse_matrix = Matrix.Identity(4)
                c.influence = 0.0
                c.keyframe_insert("influence", frame=0)
                cons[key] = c
            c = cons[key]
            c.influence = 1.0
            c.keyframe_insert("influence", frame=f)
            if isinstance(extra, Matrix):
                basis = extra
            else:
                hw = rig.matrix_world @ rig.pose.bones[f"hand.{side}"].matrix
                basis = hw.inverted() @ M
        else:
            basis = M
            if extra is not None:
                basis = Matrix.Translation(Vector(extra)) @ M.to_quaternion().to_matrix().to_4x4()
        loc, rot, _ = basis.decompose()
        obj.location = loc
        obj.rotation_euler = rot.to_euler()
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_euler", frame=f)
    prefs.keyframe_new_interpolation_type = old


# ------------------------------------------------------------------ rendering

def render_frames(out_dir, n, step=1):
    scn = bpy.context.scene
    os.makedirs(out_dir, exist_ok=True)
    scn.render.image_settings.file_format = "PNG"
    scn.render.image_settings.color_mode = "RGB"
    scn.render.image_settings.compression = 15
    total = len(range(0, n, step))
    done = 0
    t0 = time.time()
    for f in range(0, n, step):
        path = os.path.join(out_dir, f"frame_{f:05d}.png")
        if os.path.exists(path) and os.path.getsize(path) > 0:
            done += 1
            continue  # resume after a crash / cancel
        scn.frame_set(f)
        scn.render.filepath = path + ".tmp.png"
        bpy.ops.render.render(write_still=True)
        os.replace(path + ".tmp.png", path)
        done += 1
        el = time.time() - t0
        progress("render", done, total, eta=round(el / max(1, done) * (total - done), 1))
    return total


def render_still(path, frame):
    scn = bpy.context.scene
    scn.frame_set(frame)
    scn.render.image_settings.file_format = "PNG"
    scn.render.filepath = path
    bpy.ops.render.render(write_still=True)


def save_blend(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Make images travel with the .blend so it opens anywhere.
    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)


# ------------------------------------------------------------------ modes

def mode_scene(job):
    fps = configure(job)
    actors, info, n = build_scene(job, fps)
    look.finalize_lights(job.get("preset", "draft"))
    out = job.get("output") or {}
    if out.get("blend"):
        save_blend(out["blend"])
        progress("saved", 1, 1)
    if out.get("frames"):
        render_frames(out["frames"], n, int(job.get("frame_step", 1)))
    for st in out.get("stills") or []:
        render_still(st["path"], min(n - 1, int(float(st["time"]) * fps)))
    progress("done", 1, 1)


def mode_storyboard(job):
    job = dict(job)
    job.setdefault("preset", "draft")
    job["anim_step"] = 2
    fps = configure(job)
    actors, info, n = build_scene(job, fps, for_storyboard=True)
    look.finalize_lights(job.get("preset", "draft"))
    stills = (job.get("output") or {}).get("stills") or []
    for i, st in enumerate(stills):
        render_still(st["path"], min(max(0, n - 1), int(float(st["time"]) * fps)))
        progress("render", i + 1, len(stills))
    if (job.get("output") or {}).get("blend"):
        save_blend(job["output"]["blend"])
    progress("done", 1, 1)


def mode_character_preview(job):
    job = dict(job)
    fps = configure(job)
    spec = job.get("spec") or {}
    cid = job.get("id", "hero")
    info = sets.build("studio", {"color": job.get("backdrop", "#F2B58A"), "seed": 2})
    ch = character.build(cid, spec)
    a = animate.Actor(ch, fps, home=(0, 0, 0), yaw=0)
    a.default_emotion = job.get("emotion", "happy")
    animate.plan_actor(a, [{"action": job.get("action", "idle"), "start": 0, "end": 2.0}], 2.0, {}, lambda *x: None)
    animate.bake([a], fps, 2.0, step=2)
    cam, tgt = camera.make_camera(40)
    h = ch.P["height"]
    shots = job.get("shots") or [{"name": "front", "az": 0}, {"name": "three_quarter", "az": 35}]
    outs = job.get("output") or {}
    for i, s in enumerate(shots):
        az = math.radians(s.get("az", 0))
        dist = (h * 1.25 / 2) / math.tan(camera.vfov(40) / 2)
        c = Vector((0, 0, h * 0.5))
        cam.location = c + Vector((math.sin(az) * dist, -math.cos(az) * dist, 0.15))
        tgt.location = c
        cam.data.dof.use_dof = False
        p = outs.get(s["name"]) or os.path.join(outs.get("dir", "/tmp"), f"{cid}_{s['name']}.png")
        render_still(p, int(s.get("frame", 20)))
        progress("render", i + 1, len(shots))
    if outs.get("blend"):
        save_blend(outs["blend"])
    progress("done", 1, 1)


def mode_manifest(job):
    """Dump the engine's vocabulary (sets + their marks/seats/surfaces, actions, emotions, shots,
    moves, props, wardrobe options) as JSON, so the script writer and the server never drift
    from what the engine can actually do."""
    out = {"sets": {}, "actions": list(animate.ACTIONS), "emotions": list(animate.EMOTIONS.keys()),
           "shots": list(camera.SHOTS), "moves": list(camera.MOVES), "props": sorted(props.BUILDERS.keys()),
           "timeOfDay": list(look.TIME_OF_DAY.keys()), "tops": list(character.TOPS.keys()),
           "bottoms": ["sticks", "skirt"] + list(character.PANTS.keys()), "shoes": ["chunky", "hightops", "runners", "boots", "slides", "shearling_boots", "future", "gat", "af1", "arena", "geobasket", "ramones", "dunk", "strike"],
           "hairStyles": ["messy", "spiky", "buzz", "curly", "afro", "puffs", "buns", "long", "bob", "braids", "slick", "mohawk", "locs", "twists", "bald"],
           "accessories": list(character.ACCESSORIES), "patterns": list(character.PATTERNS), "layers": ["", "vest"], "metals": ["gold", "silver"],
           "species": ["human", "robot", "box"], "hats": sorted(character.HATS), "bodyTypes": list(character.BODY.keys()),
           "characterDefaults": character.DEFAULT}
    for i, sid in enumerate(sets.SETS):
        common.reset_scene()
        info = sets.build(sid, {"seed": 1})
        out["sets"][sid] = {"marks": sorted(info["marks"].keys()), "seats": sorted(info["seats"].keys()),
                            "surfaces": sorted(info["surfaces"].keys()),
                            "props": sorted((info.get("props") or {}).keys())}
        progress("manifest", i + 1, len(sets.SETS))
    with open(job["output"], "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    progress("done", 1, 1)


def mode_library(job):
    """Asset library: every cast character (rigged) and every prop in its own collection, marked
    as assets so they show up in Blender's Asset Browser, laid out in a grid for browsing."""
    configure(job)
    cast = job.get("cast") or {}
    total = len(cast) + len(props.BUILDERS)
    done = 0
    root_c = bpy.data.collections.new("Characters")
    bpy.context.scene.collection.children.link(root_c)
    for i, (cid, spec) in enumerate(cast.items()):
        coll = bpy.data.collections.new(f"char_{cid}")
        root_c.children.link(coll)
        ch = character.build(cid, spec, coll)
        ch.rig.location = (i * 1.4, 0, 0)
        coll.asset_mark()
        coll.asset_data.description = f"Rigged toon character '{cid}' (bones: hips/spine/chest/neck/head, arms, legs; face: eyes, lids, brows, mouth shape keys)"
        coll.asset_data.tags.new("character")
        done += 1
        progress("library", done, total)
    root_p = bpy.data.collections.new("Props")
    bpy.context.scene.collection.children.link(root_p)
    opts_for = {"logo_sign": {"logo": job.get("logo")}, "shopping_bag": {"logo": job.get("logo")}}
    for k, kind in enumerate(sorted(props.BUILDERS)):
        coll = bpy.data.collections.new(f"prop_{kind}")
        root_p.children.link(coll)
        try:
            r = props.build(kind, kind, opts_for.get(kind) or {}, coll)
            r.location = ((k % 10) * 1.6, 4 + (k // 10) * 2.0, 0)
            coll.asset_mark()
            coll.asset_data.tags.new("prop")
        except Exception as e:  # one broken prop must not lose the library
            print(f"prop {kind} failed: {e}")
        done += 1
        progress("library", done, total)
    save_blend(job["output"])
    progress("done", 1, 1)


def main():
    job = load_job()
    mode = job.get("mode", "scene")
    try:
        {"scene": mode_scene, "storyboard": mode_storyboard, "character_preview": mode_character_preview,
         "manifest": mode_manifest, "library": mode_library}[mode](job)
    except Exception as e:
        traceback.print_exc()
        print("@@ERROR " + json.dumps({"message": f"{type(e).__name__}: {e}"}), flush=True)
        sys.exit(3)


if __name__ == "__main__":
    main()
