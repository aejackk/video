"""Procedural character animation: locomotion, body actions, expressions, blinks and lip sync.

Each actor gets a timeline of *beats* ({action, start, end, target, emotion, ...}). Every frame we
evaluate the active beat's pose function (cross-fading from the previous beat), layer breathing,
talk gestures, blinks, emotion and visemes on top, and bake the result into real keyframes on the
armature, the face objects and the mouth shape keys. The result is an ordinary, editable Blender
animation: open the saved .blend and scrub, tweak or re-time anything.

Bone axis conventions (bones built with roll 0):
  up bones (hips/spine/chest/neck/head): +X leans forward, +Y turns left, +Z tilts to the right
  down bones (arms/legs):                -X swings forward, Z swings sideways (L outward = -Z, R outward = +Z)
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

from common import angle_to, ease, lerp, smooth_series

BODY_BONES = ["hips", "spine", "chest", "neck", "head",
              "upper_arm.L", "forearm.L", "hand.L", "upper_arm.R", "forearm.R", "hand.R",
              "thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R"]

SEAT_H = 0.34  # seat height of chairs/sofas built by props.py

ACTIONS = ["idle", "walk_to", "run_to", "talk", "wave", "point", "type", "use_phone", "scroll_phone", "pick_up",
           "put_down", "carry", "open_box", "unbox_reveal", "show_item", "give", "receive", "celebrate", "shocked",
           "think", "shrug", "nod", "shake_head", "facepalm", "thumbs_up", "clap", "laugh", "sad", "dance", "sit",
           "sit_type", "look_around", "jump", "excited", "lean_in", "cross_arms", "hands_on_hips", "sleep", "turn"]

EMOTIONS = {
    #             brow_z  brow_tilt lids  smile frown grin open  eye_scale
    "neutral":    (0.0,   0.0,      0.15, 0.25, 0.0,  0.0, 0.0,  1.0),
    "happy":      (0.012, 0.08,     0.0,  0.9,  0.0,  0.3, 0.0,  1.0),
    "excited":    (0.022, 0.12,     0.0,  0.5,  0.0,  0.8, 0.25, 1.15),
    "sad":        (0.006, -0.35,    0.35, 0.0,  0.9,  0.0, 0.0,  0.95),
    "angry":      (-0.012, 0.35,    0.3,  0.0,  0.7,  0.0, 0.0,  1.0),
    "surprised":  (0.03,  0.05,     0.0,  0.0,  0.0,  0.0, 0.7,  1.3),
    "shocked":    (0.035, 0.0,      0.0,  0.0,  0.2,  0.0, 1.0,  1.35),
    "confused":   (0.015, -0.2,     0.2,  0.0,  0.35, 0.0, 0.0,  1.0),
    "unimpressed": (-0.004, 0.1,    0.62, 0.0,  0.15, 0.0, 0.0,  1.0),
    "smug":       (0.004, 0.18,     0.5,  0.55, 0.0,  0.0, 0.0,  1.0),
    "worried":    (0.016, -0.3,     0.15, 0.0,  0.5,  0.0, 0.1,  1.05),
    "thinking":   (0.01,  -0.1,     0.3,  0.0,  0.2,  0.0, 0.0,  1.0),
    "determined": (-0.008, 0.25,    0.25, 0.3,  0.0,  0.0, 0.0,  1.0),
    "sleepy":     (-0.004, -0.05,   0.75, 0.1,  0.0,  0.0, 0.0,  1.0),
    "love":       (0.018, -0.1,     0.25, 0.9,  0.0,  0.2, 0.0,  1.1),
    "proud":      (0.01,  0.1,      0.35, 0.8,  0.0,  0.0, 0.0,  1.0),
}

VISEMES = {
    "a": (0.85, 0.15, 0.0), "h": (0.5, 0.1, 0.0),
    "e": (0.35, 0.65, 0.0), "i": (0.25, 0.7, 0.0), "y": (0.25, 0.6, 0.0),
    "o": (0.35, 0.0, 0.85), "u": (0.15, 0.0, 0.9), "w": (0.1, 0.0, 0.85), "q": (0.2, 0.0, 0.7),
    "m": (0.0, 0.0, 0.0), "b": (0.0, 0.0, 0.0), "p": (0.0, 0.0, 0.0),
    "f": (0.12, 0.35, 0.0), "v": (0.12, 0.35, 0.0),
}
CONSONANT = (0.35, 0.25, 0.0)


def viseme(ch):
    c = ch.lower()
    if c in VISEMES:
        return VISEMES[c]
    if c.isalpha() or c.isdigit():
        return CONSONANT
    return (0.0, 0.0, 0.0)


def osc(t, hz, phase=0.0):
    return math.sin((t * hz + phase) * math.tau)


class Pose(dict):
    """bone -> [rx, ry, rz]; plus 'hips_loc' (local), 'root_z' extra lift, 'face' overrides."""

    def r(self, bone):
        if bone not in self:
            self[bone] = [0.0, 0.0, 0.0]
        return self[bone]

    def add(self, bone, x=0.0, y=0.0, z=0.0):
        v = self.r(bone)
        v[0] += x
        v[1] += y
        v[2] += z
        return self

    def set(self, bone, x=None, y=None, z=None):
        v = self.r(bone)
        if x is not None:
            v[0] = x
        if y is not None:
            v[1] = y
        if z is not None:
            v[2] = z
        return self

    def copy(self):
        p = Pose({k: (list(v) if isinstance(v, list) else v) for k, v in self.items()})
        if "face" in self:
            p["face"] = dict(self["face"])
        return p


def blend(a, b, w):
    out = Pose()
    keys = set(a) | set(b)
    for k in keys:
        if k == "face":
            fa, fb = a.get("face", {}), b.get("face", {})
            out["face"] = {kk: lerp(fa.get(kk, 0.0), fb.get(kk, 0.0), w) for kk in set(fa) | set(fb)}
            continue
        va = a.get(k, [0.0, 0.0, 0.0])
        vb = b.get(k, [0.0, 0.0, 0.0])
        if isinstance(va, (int, float)) or isinstance(vb, (int, float)):
            out[k] = lerp(va if isinstance(va, (int, float)) else 0.0, vb if isinstance(vb, (int, float)) else 0.0, w)
        else:
            out[k] = [lerp(va[i], vb[i], w) for i in range(3)]
    return out


def arm(p, side, swing=0.0, out=0.0, elbow=0.0, twist=0.0, hand=0.0):
    """Arm helper in readable terms: swing forward (+), out sideways (+), elbow bend (+)."""
    s = 1 if side == "L" else -1
    p.set(f"upper_arm.{side}", -swing, twist, -out * s)
    p.set(f"forearm.{side}", -elbow, 0.0, 0.0)
    p.set(f"hand.{side}", -hand, 0.0, 0.0)
    return p


def leg(p, side, lift=0.0, knee=0.0, foot=0.0, out=0.0):
    s = 1 if side == "L" else -1
    p.set(f"thigh.{side}", -lift, 0.0, -out * s)
    p.set(f"shin.{side}", knee, 0.0, 0.0)
    p.set(f"foot.{side}", foot, 0.0, 0.0)
    return p


# ======================================================================= actor

class Actor:
    def __init__(self, ch, fps, seed=0, home=(0, 0, 0), yaw=0.0):
        self.ch = ch
        self.id = ch.id
        self.rig = ch.rig
        self.fps = fps
        self.P = ch.P
        self.rnd = random.Random(hash(ch.id) % 10000 + seed)
        self.beats = []
        self.lines = []          # [{start, end, chars, starts, ends, emotion}]
        self.home = Vector(home)
        self.home_yaw = yaw
        self.path = []           # [(t0, t1, p0, p1, speed_kind)]
        self.yaw_keys = []       # [(t, yaw)]
        self.blinks = []
        self.rig.location = self.home
        self.rig.rotation_euler = (0, 0, yaw)
        self.default_emotion = "neutral"
        self.seated_drop = max(0.0, self.P.get("bodyBottom", 0.4) - SEAT_H)

    def seated_at(self, t):
        b, _ = self.beat_at(t)
        return bool(b and b.get("seated"))

    # ---------------------------------------------------------------- planning
    def plan_blinks(self, duration):
        t = self.rnd.uniform(0.4, 1.8)
        while t < duration:
            self.blinks.append(t)
            t += self.rnd.uniform(1.8, 4.2)
            if self.rnd.random() < 0.15:
                self.blinks.append(t - 0.25)  # double blink

    def position_at(self, t):
        pos = Vector(self.home)
        for (t0, t1, p0, p1, kind) in self.path:
            if t >= t1:
                pos = Vector(p1)
            elif t >= t0:
                u = (t - t0) / max(1e-4, t1 - t0)
                # gentle accel/decel at the ends, constant speed in the middle
                acc = min(0.25, 0.35 / max(0.3, t1 - t0))
                if u < acc:
                    k = (u * u) / (2 * acc * (1 - acc))
                elif u > 1 - acc:
                    k = 1 - ((1 - u) ** 2) / (2 * acc * (1 - acc))
                else:
                    k = (u - acc / 2) / (1 - acc)
                return Vector(p0).lerp(Vector(p1), k)
        return pos

    def moving_at(self, t):
        for (t0, t1, p0, p1, kind) in self.path:
            if t0 <= t < t1:
                return kind, (t - t0), (t1 - t0), (Vector(p1) - Vector(p0)).length
        return None, 0, 0, 0

    def yaw_at(self, t):
        if not self.yaw_keys:
            return self.home_yaw
        ks = self.yaw_keys
        if t <= ks[0][0]:
            return ks[0][1]
        for (ta, ya), (tb, yb) in zip(ks, ks[1:]):
            if ta <= t <= tb:
                d = (yb - ya + math.pi) % math.tau - math.pi
                return ya + d * ease((t - ta) / max(1e-4, tb - ta))
        return ks[-1][1]

    def speaking_at(self, t):
        for ln in self.lines:
            if ln["start"] - 0.05 <= t <= ln["end"] + 0.1:
                return ln
        return None

    def beat_at(self, t):
        prev = None
        for b in self.beats:
            if b["start"] <= t < b["end"]:
                return b, prev
            if b["end"] <= t:
                prev = b
        return (self.beats[-1] if self.beats and t >= self.beats[-1]["end"] else None), prev


# ======================================================================= action poses

def idle_pose(a, t):
    p = Pose()
    br = osc(t, 0.28)
    sway = osc(t, 0.13, a.rnd.random())
    p.set("spine", 0.02 * br, 0.0, 0.015 * sway)
    p.set("chest", 0.025 * br, 0.0, 0.0)
    p.set("head", -0.02 * br, 0.03 * osc(t, 0.09, 0.3), -0.02 * sway)
    arm(p, "L", swing=0.02 * br, out=0.16 + 0.02 * br, elbow=0.18)
    arm(p, "R", swing=0.02 * br, out=0.16 + 0.02 * br, elbow=0.18)
    leg(p, "L", out=0.03)
    leg(p, "R", out=0.03)
    p["hips_z"] = 0.004 * br
    return p


def locomotion_pose(a, t, kind, elapsed, dur, dist):
    run = kind == "run"
    p = idle_pose(a, t)
    stride = (0.34 if run else 0.24) * a.P["h"]
    speed = dist / max(0.2, dur)
    cycles = elapsed * speed / (2 * stride)
    ph = cycles * math.tau
    amp = 0.75 if run else 0.5
    # fade the cycle in/out at the start and end of the move
    w = min(1.0, elapsed / 0.25, max(0.0, dur - elapsed) / 0.25)
    for side, off in (("L", 0.0), ("R", math.pi)):
        s = math.sin(ph + off)
        c = math.cos(ph + off)
        lift = amp * s * w
        knee = (max(0.0, -c) * (1.3 if run else 0.9) + 0.15) * w
        leg(p, side, lift=lift, knee=knee, foot=-0.2 * s * w)
        arm(p, side, swing=-0.9 * amp * s * w, out=0.15, elbow=(0.9 if run else 0.35) + 0.3 * w * max(0.0, s))
    p.add("spine", (0.22 if run else 0.06) * w, 0.12 * math.sin(ph) * w, 0.0)
    p.add("head", -(0.12 if run else 0.03) * w, -0.08 * math.sin(ph) * w, 0.0)
    p["hips_z"] = (0.035 if run else 0.018) * abs(math.cos(ph)) * w - 0.01 * w
    p.add("hips", 0.0, 0.1 * math.sin(ph) * w, 0.04 * math.cos(ph) * w)
    return p


def talk_layer(a, t, p, intensity=1.0):
    """Conversational gestures while speaking: head bobs, hand beats."""
    k = intensity
    p.add("head", 0.05 * osc(t, 1.7) * k, 0.06 * osc(t, 0.6, 0.2) * k, 0.03 * osc(t, 0.4) * k)
    p.add("chest", 0.03 * osc(t, 0.9) * k)
    side = "R" if int(t * 0.7 + a.rnd.random()) % 2 == 0 else "L"
    g = 0.5 + 0.5 * osc(t, 0.8)
    v = p.r(f"upper_arm.{side}")
    v[0] += -0.45 * g * k
    p.r(f"forearm.{side}")[0] += -0.9 * g * k
    return p


def action_pose(a, b, t, ctx):
    """Pose for beat b at absolute time t."""
    act = b["action"]
    lt = t - b["start"]
    dur = max(0.1, b["end"] - b["start"])
    u = min(1.0, lt / dur)
    p = idle_pose(a, t)
    face = {}
    if act in ("walk_to", "run_to"):
        kind, el, d, dist = a.moving_at(t)
        if kind:
            p = locomotion_pose(a, t, kind, el, d, dist)
        if getattr(a, "hangs", False):  # a garment on a hanger is carried up in front, not dragged
            arm(p, "R", swing=1.3, out=0.1, elbow=1.1)
        return p
    if act == "idle" or act == "turn":
        if getattr(a, "hangs", False):
            arm(p, "R", swing=1.3, out=0.1, elbow=1.1)
    elif act == "talk":
        talk_layer(a, t, p, 1.3)
    elif act == "wave":
        arm(p, "R", swing=0.2, out=2.5, elbow=0.5)
        p.add("forearm.R", 0.0, 0.0, 0.5 * osc(lt, 2.2))
        p.add("head", 0.0, 0.0, -0.08)
        face["smile"] = 0.8
    elif act == "point":
        arm(p, "R", swing=1.45, out=0.15, elbow=0.05)
        p.add("chest", 0.05, -0.15)
        p.add("head", 0.0, -0.1)
    elif act in ("type", "sit_type"):
        for side, ph in (("L", 0.0), ("R", 0.5)):
            arm(p, side, swing=0.75, out=0.05, elbow=0.95)
            p.add(f"hand.{side}", -0.15 * max(0.0, osc(lt, 4.5, ph)), 0, 0)
        p.add("spine", 0.12)
        p.add("head", 0.12 + 0.03 * osc(lt, 0.5))
    elif act in ("use_phone", "scroll_phone"):
        # phone held up at chest height, screen towards the face (short toon arms need a big swing)
        arm(p, "R", swing=1.05, out=0.12, elbow=1.55)
        p.add("hand.R", 0.15 * osc(lt, 2.5) if act == "scroll_phone" else 0.0)
        arm(p, "L", swing=0.15, out=0.2, elbow=0.3)
        p.add("head", 0.28)
        p.add("neck", 0.1)
    elif act == "pick_up":
        k = math.sin(min(1.0, u * 1.0) * math.pi)  # bend down then up
        p.add("spine", 0.65 * k)
        p.add("chest", 0.3 * k)
        p.add("head", -0.2 * k)
        p["hips_z"] = -0.06 * k
        leg(p, "L", lift=0.25 * k, knee=0.5 * k)
        leg(p, "R", lift=0.25 * k, knee=0.5 * k)
        carry = ease((u - 0.5) * 2) if u > 0.5 else 0.0
        for side in ("L", "R"):
            arm(p, side, swing=lerp(0.6 * k, 0.9, carry), out=lerp(0.05, -0.05, carry), elbow=lerp(0.1, 0.7, carry))
    elif act == "put_down":
        k = math.sin(min(1.0, u) * math.pi)
        p.add("spine", 0.6 * k)
        p.add("chest", 0.25 * k)
        p["hips_z"] = -0.05 * k
        leg(p, "L", lift=0.2 * k, knee=0.45 * k)
        leg(p, "R", lift=0.2 * k, knee=0.45 * k)
        for side in ("L", "R"):
            arm(p, side, swing=lerp(0.9, 0.6, ease(u * 2)), out=-0.05, elbow=lerp(0.7, 0.1, ease(u * 2)) if u < 0.6 else 0.18)
    elif act == "carry":
        for side in ("L", "R"):
            arm(p, side, swing=0.9, out=-0.05, elbow=0.7)
        p.add("spine", -0.05)
    elif act == "open_box":
        # crouch over the box on the floor and tear the flaps open
        k = ease(min(1.0, u * 3.0))
        p.add("spine", 0.55 * k)
        p.add("chest", 0.25 * k)
        p.add("head", -0.1 * k)
        p["hips_z"] = -0.07 * k
        leg(p, "L", lift=0.28 * k, knee=0.55 * k)
        leg(p, "R", lift=0.28 * k, knee=0.55 * k)
        for side, ph in (("L", 0.0), ("R", 0.5)):
            arm(p, side, swing=0.75 + 0.18 * osc(lt, 1.4, ph), out=0.08 + 0.4 * ease(max(0.0, u - 0.3) * 1.6), elbow=0.25)
        face["open"] = 0.3 * ease(u)
    elif act == "unbox_reveal":
        k = ease(u * 1.6)
        for side in ("L", "R"):
            arm(p, side, swing=lerp(0.9, 2.6, k), out=lerp(0.0, 0.2, k), elbow=lerp(0.6, 0.2, k))
        p.add("spine", -0.12 * k)
        p.add("head", -0.25 * k)
        p["hips_z"] = 0.03 * k * abs(osc(lt, 2.0))
    elif act == "show_item":
        arm(p, "R", swing=1.3, out=0.1, elbow=1.1)
        p.add("head", 0.0, -0.15)
    elif act == "give":
        k = ease(u * 2)
        for side in ("L", "R"):
            arm(p, side, swing=lerp(0.9, 1.35, k), out=-0.05, elbow=lerp(0.7, 0.15, k))
        p.add("spine", 0.15 * k)
    elif act == "receive":
        k = ease(u * 2)
        for side in ("L", "R"):
            arm(p, side, swing=lerp(0.2, 1.3, k) if u < 0.6 else lerp(1.3, 0.9, ease((u - 0.6) * 2.5)), out=-0.05, elbow=lerp(0.2, 0.7, k))
        face["smile"] = 0.7
    elif act in ("celebrate", "excited"):
        hop = abs(osc(lt, 1.8 if act == "celebrate" else 2.4))
        for side, ph in (("L", 0.0), ("R", 0.25)):
            if act == "celebrate":
                arm(p, side, swing=0.4, out=2.6 + 0.15 * osc(lt, 1.8, ph), elbow=0.3)
            else:
                arm(p, side, swing=0.9 + 0.5 * osc(lt, 2.4, ph), out=0.1, elbow=1.6)
        p["root_z"] = (0.09 if act == "celebrate" else 0.04) * hop
        leg(p, "L", lift=0.25 * hop, knee=0.5 * hop)
        leg(p, "R", lift=0.25 * hop, knee=0.5 * hop)
        p.add("head", -0.15)
        face["grin"] = 0.9
    elif act == "shocked":
        k = ease(min(1.0, lt / 0.25))
        for side in ("L", "R"):
            arm(p, side, swing=0.4 * k, out=0.7 * k, elbow=1.6 * k)
        p.add("spine", -0.18 * k)
        p.add("head", -0.15 * k)
        p["root_z"] = 0.06 * math.sin(min(1.0, lt / 0.35) * math.pi)
        face["open"] = 0.9 * k
    elif act == "think":
        arm(p, "R", swing=0.65, out=-0.3, elbow=2.15)
        arm(p, "L", swing=0.45, out=-0.25, elbow=1.4)
        p.add("head", -0.1, 0.12, 0.15)
        face["look_up"] = 1.0
    elif act == "shrug":
        k = math.sin(min(1.0, u * 1.3) * math.pi) if dur < 2.5 else ease(lt / 0.3)
        for side in ("L", "R"):
            arm(p, side, swing=0.4 * k, out=0.45 * k, elbow=1.35 * k)
        p.add("head", 0.0, 0.0, 0.2 * k)
        p["hips_z"] = 0.02 * k
    elif act == "nod":
        p.add("head", 0.22 * max(0.0, osc(lt, 2.2)))
    elif act == "shake_head":
        p.add("head", 0.0, 0.32 * osc(lt, 2.0), 0.0)
    elif act == "facepalm":
        k = ease(min(1.0, lt / 0.35))
        arm(p, "R", swing=1.05 * k, out=-0.35 * k, elbow=2.25 * k)
        p.add("head", 0.35 * k)
        p.add("chest", 0.12 * k)
    elif act == "thumbs_up":
        k = ease(min(1.0, lt / 0.3))
        arm(p, "R", swing=1.1 * k, out=0.1, elbow=1.0 * k)
        p.add("head", 0.0, 0.0, -0.12 * k)
        face["smile"] = 0.9
    elif act == "clap":
        for side in ("L", "R"):
            arm(p, side, swing=1.1, out=-0.2 + 0.28 * max(0.0, osc(lt, 3.0)), elbow=0.6)
        face["grin"] = 0.8
    elif act == "laugh":
        k = abs(osc(lt, 3.5))
        for side in ("L", "R"):
            arm(p, side, swing=0.4, out=-0.1, elbow=1.3)
        p.add("head", -0.25 - 0.06 * k)
        p.add("chest", -0.1)
        p["hips_z"] = 0.012 * k
        face["open"] = 0.4 + 0.4 * k
        face["grin"] = 0.7
    elif act == "sad":
        p.add("head", 0.35)
        p.add("chest", 0.15)
        for side in ("L", "R"):
            arm(p, side, out=0.06, elbow=0.05)
    elif act == "dance":
        b2 = osc(lt, 1.9)
        p.add("hips", 0.0, 0.25 * b2, 0.08 * b2)
        p.add("chest", 0.0, -0.3 * b2)
        p.add("head", 0.1 * abs(b2), 0.1 * b2)
        arm(p, "L", swing=0.6 + 0.6 * b2, out=0.5, elbow=1.2)
        arm(p, "R", swing=0.6 - 0.6 * b2, out=0.5, elbow=1.2)
        leg(p, "L", lift=0.3 * max(0.0, b2), knee=0.6 * max(0.0, b2))
        leg(p, "R", lift=0.3 * max(0.0, -b2), knee=0.6 * max(0.0, -b2))
        p["hips_z"] = 0.02 * abs(b2)
        face["grin"] = 0.7
    elif act in ("sit", "sleep"):
        k = 1.0 if b.get("instant") else ease(min(1.0, lt / 0.6))
        leg(p, "L", lift=1.5 * k, knee=1.5 * k, out=0.12)
        leg(p, "R", lift=1.5 * k, knee=1.5 * k, out=0.12)
        p["hips_z"] = -a.seated_drop * k
        p.add("spine", -0.06 * k)
        if act == "sleep":
            p.add("head", 0.4 * k, 0.0, 0.2 * k)
            face["lids"] = 1.0
    elif act == "look_around":
        p.add("head", 0.0, 0.55 * osc(lt, 0.45), 0.0)
        p.add("chest", 0.0, 0.15 * osc(lt, 0.45, -0.05), 0.0)
    elif act == "jump":
        k = math.sin(min(1.0, u) * math.pi)
        p["root_z"] = 0.35 * k
        leg(p, "L", lift=0.5 * k, knee=0.9 * k)
        leg(p, "R", lift=0.5 * k, knee=0.9 * k)
        for side in ("L", "R"):
            arm(p, side, swing=0.3, out=1.8 * k, elbow=0.4)
    elif act == "lean_in":
        p.add("spine", 0.25 * ease(min(1.0, lt / 0.4)))
        p.add("head", 0.1)
    elif act == "cross_arms":
        for side in ("L", "R"):
            arm(p, side, swing=0.75, out=-0.55, elbow=1.95)
        p.add("head", -0.05, 0.0, 0.08)
    elif act == "hands_on_hips":
        for side in ("L", "R"):
            arm(p, side, swing=-0.15, out=0.75, elbow=1.6, twist=0.6)
        p.add("chest", -0.06)
    if b.get("emotion") or face:
        p["face"] = face
    # sitting actions keep the actor seated if the scene says so
    if ctx.get("seated") and act not in ("sit", "sleep", "walk_to", "run_to", "jump"):
        leg(p, "L", lift=1.5, knee=1.5, out=0.12)
        leg(p, "R", lift=1.5, knee=1.5, out=0.12)
        p["hips_z"] = -a.seated_drop
    return p


# ======================================================================= baking

def plan_actor(a, beats, duration, marks, resolve):
    """Turn beats into a gap-free timeline and locomotion path.

    resolve(target, from_pos) -> world position (mark, prop or actor) or None.
    """
    beats = sorted(beats, key=lambda b: b["start"])
    out = []
    t = 0.0
    for b in beats:
        if b["start"] > t + 0.05:
            out.append({"action": "idle", "start": t, "end": b["start"]})
        b = dict(b)
        b["start"] = max(b["start"], t)
        b["end"] = max(b["end"], b["start"] + 0.3)
        out.append(b)
        t = b["end"]
    if t < duration:
        out.append({"action": "idle", "start": t, "end": duration + 1.0})
    a.beats = out
    # locomotion + facing
    pos = Vector(a.home)
    yaw = a.home_yaw
    a.yaw_keys = [(0.0, yaw)]
    seated = False
    for b in out:
        act = b["action"]
        if act in ("sit", "sit_type", "sleep"):
            seated = True
        elif act in ("walk_to", "run_to", "jump", "stand"):
            seated = False
        b["seated"] = seated and act not in ("sit", "sleep")
        if act in ("walk_to", "run_to"):
            dst = resolve(b.get("target"), pos, a)
            if dst is None:
                continue
            dst = Vector((dst[0], dst[1], 0))
            if (dst - pos).length < 0.05:
                continue
            kind = "run" if act == "run_to" else "walk"
            speed = (2.4 if kind == "run" else 1.05) * a.P["h"]
            dur_needed = (dst - pos).length / speed
            t0 = b["start"]
            t1 = min(b["end"], t0 + max(dur_needed, 0.5))
            if b["end"] - t0 < dur_needed * 0.6:
                kind = "run"  # not enough time to walk: hurry
            b["end_move"] = t1
            heading = angle_to(pos, dst)
            a.yaw_keys.append((t0, yaw))
            a.yaw_keys.append((t0 + 0.25, heading))
            a.path.append((t0, t1, Vector(pos), Vector(dst), kind))
            pos = dst
            yaw = heading
            face = b.get("face") or "camera"
            fy = facing_yaw(face, pos, resolve, a, yaw)
            a.yaw_keys.append((t1 - 0.05, heading))
            a.yaw_keys.append((t1 + 0.35, fy))
            yaw = fy
        elif b.get("face") or (b.get("target") and act in ("talk", "point", "give", "receive", "wave", "turn", "show_item", "look_at")):
            fy = facing_yaw(b.get("face") or b.get("target"), pos, resolve, a, yaw)
            if abs(((fy - yaw + math.pi) % math.tau) - math.pi) > 0.05:
                a.yaw_keys.append((b["start"], yaw))
                a.yaw_keys.append((b["start"] + 0.4, fy))
                yaw = fy
    a.yaw_keys.sort(key=lambda k: k[0])


def facing_yaw(face, pos, resolve, a, default):
    if face in (None, ""):
        return default
    if face == "camera":
        return 0.0
    if isinstance(face, (int, float)):
        return math.radians(face)
    dst = resolve(face, pos, a)
    if dst is None:
        return default
    d = Vector(dst) - pos
    d.z = 0
    if d.length < 0.05:
        return default
    # face the target, but cheat 35% towards camera (classic staging for vertical video)
    y = angle_to(pos, dst)
    return y * 0.75


def emotion_at(a, t):
    b, _ = a.beat_at(t)
    ln = a.speaking_at(t)
    e = (ln and ln.get("emotion")) or (b and b.get("emotion")) or a.default_emotion
    return e if e in EMOTIONS else "neutral"


def bake(actors, fps, duration, step=1):
    """Evaluate every actor at every frame and insert keyframes."""
    prefs = bpy.context.preferences.edit
    old_interp = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "LINEAR" if step == 1 else "BEZIER"
    n = int(round(duration * fps))
    for a in actors:
        a.plan_blinks(duration)
        pbs = a.rig.pose.bones
        mouth = a.ch.mouth
        keys = mouth.data.shape_keys.key_blocks if mouth and mouth.data.shape_keys else None
        brow_rest = [(b.location.copy(), b.rotation_euler.copy()) for b in a.ch.brows]
        lid_rest = [l.location.copy() for l in a.ch.lids]
        eye_rest = [e.scale.copy() for e in a.ch.eyes]
        mouth_state = [0.0, 0.0, 0.0]
        face_state = None
        frames = list(range(0, n + 1, step))
        if frames[-1] != n:
            frames.append(n)
        body = {}  # bone -> list of [x, y, z] per frame; smoothed before keying
        hips_z, roots, yaws = [], [], []
        for f in frames:
            t = f / fps
            b, prev = a.beat_at(t)
            ctx = {"seated": a.seated_at(t)}
            pose = action_pose(a, b, t, ctx) if b else idle_pose(a, t)
            if b and prev and t - b["start"] < BLEND_IN and prev["action"] != b["action"]:
                # ease out of the previous action into this one
                pp = action_pose(a, prev, min(t, prev["end"] - 1e-3), ctx)
                pose = blend(pp, pose, ease((t - b["start"]) / BLEND_IN))
            elif b and not prev and b["start"] > 0 and t - b["start"] < BLEND_IN:
                pose = blend(idle_pose(a, t), pose, ease((t - b["start"]) / BLEND_IN))
            elif not b and prev and t - prev["end"] < BLEND_OUT:
                # settle back to idle instead of snapping
                pp = action_pose(a, prev, prev["end"] - 1e-3, ctx)
                pose = blend(pp, pose, ease((t - prev["end"]) / BLEND_OUT))
            ln = a.speaking_at(t)
            if ln and (not b or b["action"] in ("idle", "talk", "sit", "carry", "hands_on_hips")):
                talk_layer(a, t, pose, 0.8)
            # body: collect, smoothed and keyed after the loop
            for name in BODY_BONES:
                body.setdefault(name, []).append(list(pose.get(name, [0.0, 0.0, 0.0])))
            hips_z.append(pose.get("hips_z", 0.0))
            p = a.position_at(t)
            roots.append([p.x, p.y, p.z + pose.get("root_z", 0.0)])
            y = a.yaw_at(t)
            if yaws:  # unwrap so smoothing never spins the long way round
                while y - yaws[-1] > math.pi:
                    y -= 2 * math.pi
                while y - yaws[-1] < -math.pi:
                    y += 2 * math.pi
            yaws.append(y)
            # face
            emo = EMOTIONS[emotion_at(a, t)]
            fo = pose.get("face", {})
            target = {
                "brow_z": emo[0], "brow_tilt": emo[1], "lids": fo.get("lids", emo[2]),
                "smile": max(emo[3], fo.get("smile", 0.0)), "frown": emo[4], "grin": max(emo[5], fo.get("grin", 0.0)),
                "open": max(emo[6], fo.get("open", 0.0)), "eye": emo[7], "look_up": fo.get("look_up", 0.0),
            }
            if face_state is None:
                face_state = dict(target)
            else:
                k = min(1.0, step / fps / 0.18)
                for kk, vv in target.items():
                    face_state[kk] += (vv - face_state[kk]) * k
            fs = face_state
            # visemes
            vis = (0.0, 0.0, 0.0)
            if ln and ln.get("chars"):
                lt = t
                for chh, cs, ce in zip(ln["chars"], ln["starts"], ln["ends"]):
                    if cs <= lt < ce + 0.02:
                        vis = viseme(chh)
                        break
            attack = min(1.0, step / fps / 0.05)
            for i in range(3):
                mouth_state[i] += (vis[i] - mouth_state[i]) * attack
            if keys:
                speaking = ln is not None
                vals = {
                    "open": max(fs["open"] * (0.3 if speaking else 1.0), mouth_state[0]),
                    "wide": mouth_state[1],
                    "round": mouth_state[2],
                    "smile": fs["smile"] * (0.6 if speaking else 1.0),
                    "frown": fs["frown"] * (0.6 if speaking else 1.0),
                    "grin": fs["grin"] * (0.4 if speaking else 1.0),
                }
                for kname, val in vals.items():
                    kb = keys.get(kname)
                    if kb:
                        kb.value = val
                        kb.keyframe_insert("value", frame=f)
            # blinks
            blink = 0.0
            for bt in a.blinks:
                if bt <= t < bt + 0.14:
                    blink = math.sin((t - bt) / 0.14 * math.pi)
            for e, rest in zip(a.ch.eyes, eye_rest):
                e.scale = (rest.x * fs["eye"], rest.y, rest.z * fs["eye"] * max(0.08, 1 - blink))
                e.keyframe_insert("scale", frame=f)
            for l, rest in zip(a.ch.lids, lid_rest):
                drop = l.get("drop", 0.02) * min(1.0, fs["lids"] + blink * 0.0)
                l.location = (rest.x, rest.y, rest.z - drop)
                l.keyframe_insert("location", frame=f)
            for br, (loc, rot) in zip(a.ch.brows, brow_rest):
                sign = br.get("sign", 1)
                br.location = (loc.x, loc.y, loc.z + fs["brow_z"] + 0.006 * fs["look_up"] + 0.012 * blink * 0)
                br.rotation_euler = (rot.x, rot.y + fs["brow_tilt"] * sign, rot.z)
                br.keyframe_insert("location", frame=f)
                br.keyframe_insert("rotation_euler", frame=f)
        # Light Gaussian smoothing over time: removes pops between poses while keeping gestures,
        # walk cycles and talk beats (~90% of a 2 Hz motion survives).
        sig = SMOOTH_SECONDS * fps / step
        for name, vals in body.items():
            pb = pbs.get(name)
            if pb is None:
                continue
            sm = [smooth_series([v[i] for v in vals], sig) for i in range(3)]
            for k, f in enumerate(frames):
                pb.rotation_euler = (sm[0][k], sm[1][k], sm[2][k])
                pb.keyframe_insert("rotation_euler", frame=f)
        hz = smooth_series(hips_z, sig)
        rs = [smooth_series([r[i] for r in roots], sig * 0.6) for i in range(3)]
        ys = smooth_series(yaws, sig * 1.5)
        hips = pbs["hips"]
        for k, f in enumerate(frames):
            hips.location = (0.0, hz[k], 0.0)
            hips.keyframe_insert("location", frame=f)
            a.rig.location = (rs[0][k], rs[1][k], rs[2][k])
            a.rig.rotation_euler = (0, 0, ys[k])
            a.rig.keyframe_insert("location", frame=f)
            a.rig.keyframe_insert("rotation_euler", frame=f)
    prefs.keyframe_new_interpolation_type = old_interp


BLEND_IN = 0.35
BLEND_OUT = 0.4
SMOOTH_SECONDS = 0.045




# ======================================================================= props in hands

def hand_world(rig, side, frame):
    bpy.context.scene.frame_set(frame)
    pb = rig.pose.bones[f"hand.{side}"]
    return rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length * 0.5, 0))


def attach_events(prop, events, fps):
    """events: [(t, rig or None, side)] in time order. Re-parents prop at those moments.

    Uses one Child Of constraint per (rig, hand) with keyed influence and re-keys the prop's own
    transform at each switch so the prop never jumps: real, editable constraints in the .blend.
    """
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "CONSTANT"
    cons = {}
    prop.keyframe_insert("location", frame=0)
    prop.keyframe_insert("rotation_euler", frame=0)
    for t, rig, side in events:
        f = max(1, int(round(t * fps)))
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        M = prop.matrix_world.copy()
        for c in cons.values():
            c.influence = 0.0
            c.keyframe_insert("influence", frame=f)
        if rig is not None:
            key = (rig.name, side)
            if key not in cons:
                c = prop.constraints.new("CHILD_OF")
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
            hw = rig.matrix_world @ rig.pose.bones[f"hand.{side}"].matrix
            basis = hw.inverted() @ M
        else:
            basis = M
        loc, rot, scl = basis.decompose()
        prop.location = loc
        prop.rotation_euler = rot.to_euler()
        prop.keyframe_insert("location", frame=f)
        prop.keyframe_insert("rotation_euler", frame=f)
    prefs.keyframe_new_interpolation_type = old
