// Manual end-to-end check of the 3D pipeline (no script-writer key needed):
//   DATA_DIR=/tmp/x NODE_USE_ENV_PROXY=1 npx tsx tests/e2e3d.manual.ts [draft|standard]
// Hand-written 2-scene script → multi-voice dialogue → storyboard → Blender scene renders → final MP4.
import fs from "node:fs";
import path from "node:path";
import { DATA_DIR, saveBrand, saveSettings } from "../server/config.js";
import { newProject } from "../server/pipeline/batch.js";
import { produce3d, storyboard3d } from "../server/pipeline/produce.js";
import { studioScene } from "../server/pipeline/story3d.js";
import { sanitizeStage } from "../server/engine3d.js";
import { checkCompliance } from "../server/pipeline/script.js";
import { mustGetProject, saveProject } from "../server/store.js";

const quality = (process.argv[2] ?? "draft") as "draft" | "standard";
const logo = process.argv[3];
if (logo) {
  fs.mkdirSync(path.join(DATA_DIR, "brand"), { recursive: true });
  fs.copyFileSync(logo, path.join(DATA_DIR, "brand", "logo.png"));
  saveBrand({ logoPath: "brand/logo.png" });
}
saveSettings({ audio: { music: "none", sfx: "none", musicVolume: 0.16, sfxVolume: 0.5 }, blender: { path: "", quality, concurrency: 1, onTwos: true, timeoutMinutes: 60 } });

const p = newProject({ topic: "Kai's first haul arrives", category: "entertaining", duration: 15, castIds: ["kai", "nova"], engine: "blender", renderQuality: quality });
const s1 = sanitizeStage(
  {
    set: "bedroom",
    timeOfDay: "golden",
    actors: [{ id: "kai", mark: "center", emotion: "worried" }, { id: "nova", mark: "entrance" }],
    props: [],
    beats: [
      { actor: "kai", action: "scroll_phone", t0: 0, t1: 0.45 },
      { actor: "kai", action: "shocked", t0: 0.45, t1: 0.7, emotion: "shocked" },
      { actor: "nova", action: "walk_to", t0: 0.1, t1: 0.55, target: "left" },
      { actor: "nova", action: "wave", t0: 0.6, t1: 0.9 },
    ],
    camera: { shot: "two_shot", move: "push_in", subjects: ["kai", "nova"], angle: "front" },
    screen: "brand",
  },
  ["kai", "nova"],
).stage;
const s2 = sanitizeStage(
  {
    set: "doorstep",
    timeOfDay: "day",
    actors: [{ id: "kai", mark: "center", emotion: "excited" }],
    props: [{ id: "box1", type: "package", at: "porch" }, { id: "kicks", type: "sneaker", at: "porch", appearAt: 0.55 }],
    beats: [
      { actor: "kai", action: "open_box", t0: 0.05, t1: 0.5, prop: "box1" },
      { actor: "kai", action: "unbox_reveal", t0: 0.55, t1: 1, prop: "kicks", emotion: "love" },
    ],
    camera: { shot: "medium", move: "orbit_left", subjects: ["kai"] },
  },
  ["kai"],
).stage;
p.script = {
  title: "The haul is here",
  logline: "Kai doubts his first order until it lands on the porch.",
  acts: { beginning: "Kai panics over his order", middle: "Nova reassures him", end: "The box arrives" },
  hookArchetype: "reaction",
  hookText: "WAIT... IT CAME?",
  thumbnailText: "IT CAME",
  cta: "Sign up, link in bio",
  caption: "first haul feelings",
  hashtags: ["litbuy"],
  musicPrompt: "lofi hip hop",
  scenes: [
    studioScene({ transitionIn: "cut", visual: "Kai doubts", stage: s1, lines: [{ speaker: "kai", text: "Wait... my order actually shipped?", emotion: "shocked" }, { speaker: "nova", text: "Told you. Check the photos.", emotion: "smug" }] }),
    studioScene({ transitionIn: "whip", visual: "Unboxing", stage: s2, lines: [{ speaker: "kai", text: "No way. They're perfect!", emotion: "excited" }] }),
  ],
};
p.script.warnings = checkCompliance(p.script);
p.approved = true;
p.status = "approved";
saveProject(p);
const t0 = Date.now();
await storyboard3d(p.id);
console.log("storyboard", mustGetProject(p.id).script!.scenes.map((s) => s.storyboard?.stills), ((Date.now() - t0) / 1000).toFixed(1), "s");
await produce3d(p.id);
const done = mustGetProject(p.id);
console.log("render", done.render, ((Date.now() - t0) / 1000).toFixed(1), "s");
console.log(done.log.map((l) => `${l.level}: ${l.msg}`).join("\n"));
