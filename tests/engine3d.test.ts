import assert from "node:assert/strict";
import { test } from "node:test";
import { manifest, sanitizeStage } from "../server/engine3d.js";
import { layoutDialogue, LEAD_IN, GAP_IN_SCENE, GAP_BETWEEN_SCENES } from "../server/pipeline/dialogue.js";
import { estimateAlignment } from "../server/providers/audio.js";

test("engine manifest lists the sets, actions and wardrobe the script writer may use", () => {
  const m = manifest();
  for (const s of ["bedroom", "doorstep", "warehouse", "store", "street"]) assert.ok(m.sets[s], s);
  for (const a of ["walk_to", "use_phone", "open_box", "unbox_reveal", "talk", "celebrate"]) assert.ok(m.actions.includes(a), a);
  for (const t of ["puffer", "varsity", "leather_jacket", "hoodie"]) assert.ok(m.tops.includes(t), t);
  assert.ok(m.sets.bedroom.marks.includes("center"));
});

test("stage sanitizer repairs unknown values instead of failing the render", () => {
  const { stage, fixes } = sanitizeStage(
    {
      set: "moon_base",
      timeOfDay: "teatime",
      actors: [{ id: "kai", mark: "nowhere" }, { id: "intruder" }, { id: "jax", mark: "nowhere" }],
      props: [{ id: "b", type: "package", at: "desk" }, { id: "x", type: "spaceship" }],
      beats: [
        { actor: "kai", action: "moonwalk", t0: 0.8, t1: 0.2 },
        { actor: "intruder", action: "wave", t0: 0, t1: 1 },
        { actor: "jax", action: "open_box", t0: 0.1, t1: 0.1, prop: "b", target: "nope" },
      ],
      camera: { shot: "imax", move: "warp" },
    },
    ["kai", "jax"],
  );
  assert.equal(stage.set, "bedroom");
  assert.equal(stage.timeOfDay, "day");
  assert.deepEqual(stage.actors.map((a) => a.id), ["kai", "jax"]);
  assert.notEqual(stage.actors[0].mark, stage.actors[1].mark, "actors never share a mark");
  assert.deepEqual(stage.props.map((p) => p.id), ["b"]);
  assert.equal(stage.beats.length, 2);
  const kai = stage.beats.find((b) => b.actor === "kai")!;
  assert.equal(kai.action, "talk");
  assert.ok(kai.t0 < kai.t1);
  const jax = stage.beats.find((b) => b.actor === "jax")!;
  assert.ok(jax.t1 - jax.t0 >= 0.05);
  assert.equal(jax.target, undefined);
  assert.equal(jax.prop, "b");
  assert.equal(stage.camera.shot, "medium");
  assert.equal(stage.camera.move, "static");
  assert.ok(fixes.length > 0);
});

test("dialogue lines are laid back to back with lip-sync timings on the shared timeline", () => {
  const scenes = [
    { lines: [{ speaker: "kai", text: "Wait, it shipped?" }, { speaker: "jax", text: "Told you." }] },
    { lines: [{ speaker: "kai", text: "No way!" }] },
  ];
  const rec = scenes.map((s) =>
    s.lines.map((l) => {
      const a = estimateAlignment(l.text, 1.2);
      // simulate TTS lead-in silence of 0.1s
      return { tts: { path: "x.mp3", duration: 1.4, alignment: { ...a, starts: a.starts.map((x) => x + 0.1), ends: a.ends.map((x) => x + 0.1) } } };
    }),
  );
  const out = layoutDialogue(scenes, rec);
  const [l1, l2] = out.lines[0];
  const [l3] = out.lines[1];
  assert.equal(l1.start, LEAD_IN);
  assert.ok(Math.abs(l1.starts![0] - LEAD_IN) < 1e-6, "speech starts exactly at the line start");
  assert.ok(Math.abs(l2.start! - (l1.end! + GAP_IN_SCENE)) < 1e-3);
  assert.ok(Math.abs(l3.start! - (l2.end! + GAP_BETWEEN_SCENES)) < 1e-3);
  assert.ok(l1.clipAt! < l1.start!, "audio file starts before speech (lead-in trimmed by offset)");
  assert.equal(out.words.filter((w) => w.scene === 1).map((w) => w.word).join(" "), "No way!");
  assert.ok(out.words.every((w, i) => i === 0 || w.start >= out.words[i - 1].start));
  assert.ok(out.duration > l3.end!);
});

test("3D script schema converts to JSON schema and model output normalises into renderable scenes", async () => {
  const { z } = await import("zod");
  const { schemas, normalizeStudioScript, soleSpeaker } = await import("../server/pipeline/story3d.js");
  const js = z.toJSONSchema(schemas()) as { properties: Record<string, unknown> };
  assert.ok(js.properties.scenes && js.properties.acts);
  const out = {
    title: "T", logline: "L", acts: { beginning: "b", middle: "m", end: "e" }, hookArchetype: "h", hookText: "WAIT", thumbnailText: "x",
    cta: "Sign up", caption: "c", hashtags: ["#Litbuy"], musicPrompt: "m",
    scenes: [
      {
        description: "d", act: "beginning" as const, estDuration: 3,
        lines: [{ speaker: "kai", text: "It shipped?", emotion: "shocked" }, { speaker: "ghost", text: "boo", emotion: "happy" }],
        stage: {
          set: "bedroom", timeOfDay: "night",
          actors: [{ id: "kai", mark: "desk", emotion: "worried", holding: "" }],
          props: [{ id: "p1", type: "package", at: "desk", appearAt: -1 }],
          beats: [{ actor: "kai", action: "open_box", t0: 0.2, t1: 0.6, target: "", prop: "p1", emotion: "" }],
          camera: { shot: "close_up", move: "push_in", subjects: ["kai"], target: "", angle: "left" as const },
          screen: "brand" as const,
        },
        transitionIn: "whip" as const, sfx: "", emphasis: ["shipped"], onScreenText: "", brandMoment: "device-popup" as const,
      },
    ],
  };
  const s = normalizeStudioScript(out as never, ["kai"]);
  const sc = s.scenes[0];
  assert.equal(sc.transitionIn, "cut");
  assert.equal(sc.brandMoment, "none", "no logo pop-up on the hook scene");
  const only = soleSpeaker()?.id;
  assert.equal(sc.lines![1].speaker, only ?? "narrator", "unknown speakers go to the sole speaker, or the narrator when everyone may talk");
  if (only) {
    assert.equal(sc.lines![0].speaker, only, "with a sole speaker nobody else talks");
    assert.ok((s.warnings ?? []).some((w) => w.includes("only")), "reassigned lines are flagged");
  }
  assert.equal(sc.narration, "It shipped? boo");
  assert.equal(sc.stage!.props[0].appearAt, undefined);
  assert.equal(sc.stage!.beats[0].prop, "p1");
  assert.equal(sc.cameraFx, "none");
  assert.deepEqual(s.hashtags, ["litbuy"]);
});

test("hand-written (Claude Code) scripts parse with defaults and the example passes cleanly", async () => {
  const fs = await import("node:fs");
  const { parseStudioScript, normalizeStudioScript } = await import("../server/pipeline/story3d.js");
  const raw = JSON.parse(fs.readFileSync(new URL("../scripts/videos/qc-wrong-color.json", import.meta.url), "utf8"));
  const res = parseStudioScript(raw);
  assert.ok(res.ok, res.ok ? "" : res.errors.join("\n"));
  const fixes: string[] = [];
  const script = normalizeStudioScript(res.out, raw.cast, fixes);
  assert.deepEqual(fixes, []);
  assert.deepEqual(script.warnings ?? [], []);
  assert.equal(script.scenes.length, 4);
  assert.equal(script.scenes[0].transitionIn, "cut");
  assert.equal(script.scenes[1].stage!.props[0].type, "hoodie_folded");
  // Minimal scene: only lines + set + actors; the rest is defaulted.
  const min = parseStudioScript({ title: "x", scenes: [{ lines: [{ speaker: "kai", text: "hi" }], stage: { set: "cafe", actors: [{ id: "kai" }] } }] });
  assert.ok(min.ok);
  // Wrong enum values are reported with their path.
  const bad = parseStudioScript({ title: "x", scenes: [{ lines: [], stage: { set: "moon", actors: [] } }] });
  assert.ok(!bad.ok && bad.errors.some((e) => e.startsWith("scenes.0.stage.set")));
});
