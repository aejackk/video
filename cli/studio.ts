// Claude Code workflow for the 3D studio: Claude Code writes the script (no script-writer API key),
// this CLI validates it, stages storyboards and renders the video with Blender.
//
//   npm run studio -- guide [castId ...] [--duration 15|30|45|60]   rules + engine building blocks
//   npm run studio -- check <script.json>                           validate without creating anything
//   npm run studio -- new <script.json> [--quality q] [--fps 30|60]  create a project (prints its id)
//   npm run studio -- update <id> <script.json>                     replace a project's script
//   npm run studio -- storyboard <id> [sceneNo]                     draft stills to review
//   npm run studio -- render <id> [--quality q] [--scene n]         render scenes + final MP4
//   npm run studio -- make <script.json ...> [--quality q]          new + storyboard + render, per file
//   npm run studio -- list | show <id> | reset <id>
//   npm run studio -- config [key=value ...]                        e.g. blender.onTwos=true
//   npm run studio -- brand [logo=<file>] [offer=<text>] [name=<text>] [link=<url>]   brand kit, no dashboard needed
//
// Projects live in the same data folder as the dashboard, so they also show up there.
import fs from "node:fs";
import type { Category, DurationTarget, Project, RenderQuality, Scene } from "../shared/types.js";
import path from "node:path";
import sharp from "sharp";
import { DATA_DIR, dataPath, getBrand, getCharacters, getSettings, saveBrand, saveSettings } from "../server/config.js";
import { manifest } from "../server/engine3d.js";
import { newProject } from "../server/pipeline/batch.js";
import { cancel3d, preflight3d, produce3d, renderScene3d, storyboard3d } from "../server/pipeline/produce.js";
import { WORD_BUDGET } from "../server/pipeline/script.js";
import { normalizeStudioScript, parseStudioScript, studioSystemPrompt } from "../server/pipeline/story3d.js";
import { listProjects, mustGetProject, resetInterrupted, saveProject, updateProject } from "../server/store.js";
import { errMsg } from "../server/util.js";

const QUALITIES: RenderQuality[] = ["draft", "standard", "final", "cycles"];
const CATEGORIES: Category[] = ["educational", "entertaining", "promotional"];

function args() {
  const pos: string[] = [];
  const flags: Record<string, string> = {};
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) {
    if (a[i].startsWith("--")) flags[a[i].slice(2)] = a[i + 1]?.startsWith("--") || a[i + 1] == null ? "true" : a[++i];
    else pos.push(a[i]);
  }
  return { cmd: pos[0], pos: pos.slice(1), flags };
}

function fail(msg: string): never {
  console.error(`✖ ${msg}`);
  process.exit(1);
}

function quality(flags: Record<string, string>): RenderQuality | undefined {
  const q = flags.quality as RenderQuality | undefined;
  if (q && !QUALITIES.includes(q)) fail(`--quality must be one of ${QUALITIES.join(", ")}`);
  return q;
}

interface Loaded {
  file: string;
  meta: { topic: string; category: Category; duration: DurationTarget; cast: string[] };
  script: NonNullable<Project["script"]>;
  fixes: string[];
}

/** Read, default, validate and sanitize a script file. Exits with readable errors. */
function load(file: string): Loaded {
  if (!file) fail("Give a script .json file.");
  let raw: Record<string, unknown>;
  try {
    raw = JSON.parse(fs.readFileSync(file, "utf8"));
  } catch (e) {
    fail(`${file}: ${errMsg(e)}`);
  }
  const parsed = parseStudioScript(raw);
  if (!parsed.ok) fail(`${file} does not match the script format:\n  ${parsed.errors.slice(0, 25).join("\n  ")}`);
  const known = new Set(getCharacters().map((c) => c.id));
  const fromScenes = [...new Set(parsed.out.scenes.flatMap((s) => [...s.stage.actors.map((a) => a.id), ...s.lines.map((l) => l.speaker)]))];
  const cast = ((raw.cast as string[] | undefined) ?? fromScenes).filter((id) => known.has(id));
  const unknown = fromScenes.filter((id) => id !== "narrator" && !known.has(id));
  if (unknown.length) fail(`Unknown character id(s): ${unknown.join(", ")}. Known: ${[...known].join(", ")}`);
  const fixes: string[] = [];
  const script = normalizeStudioScript(parsed.out, cast, fixes);
  const dur = Number(raw.duration ?? 30);
  const category = (raw.category as Category) ?? "entertaining";
  if (!CATEGORIES.includes(category)) fail(`category must be one of ${CATEGORIES.join(", ")}`);
  return {
    file,
    meta: { topic: String(raw.topic ?? script.title), category, duration: ([15, 30, 45, 60].includes(dur) ? dur : 30) as DurationTarget, cast },
    script,
    fixes,
  };
}

function report(l: Loaded): void {
  const words = l.script.scenes.flatMap((s) => s.lines ?? []).reduce((n, x) => n + x.text.split(/\s+/).filter(Boolean).length, 0);
  const budget = WORD_BUDGET[l.meta.duration];
  console.log(`✔ ${l.file}: "${l.script.title}", ${l.script.scenes.length} scenes, ${words} spoken words (~${(words / 2.7).toFixed(0)} s), cast ${l.meta.cast.join(", ")}`);
  if (words < budget.words[0] * 0.7 || words > budget.words[1] * 1.3) console.log(`  ! ${l.meta.duration}s videos usually have ${budget.words[0]}-${budget.words[1]} words.`);
  for (const f of l.fixes) console.log(`  ~ auto-fixed: ${f}`);
  for (const w of l.script.warnings ?? []) console.log(`  ! compliance: ${w}`);
  if (l.script.branded !== false && !l.script.scenes.some((s) => s.brandMoment === "logo-reveal")) console.log(`  ! no scene has brandMoment "logo-reveal" (the end card still shows the logo).`);
}

function create(l: Loaded, flags: Record<string, string>): Project {
  const fps = flags.fps ? Number(flags.fps) : 30;
  if (fps !== 30 && fps !== 60) fail("--fps must be 30 or 60");
  const p = newProject({ topic: l.meta.topic, category: l.meta.category, duration: l.meta.duration, castIds: l.meta.cast, engine: "blender", renderQuality: quality(flags), fps });
  p.script = l.script;
  p.status = "script_ready";
  saveProject(p);
  return p;
}

/** Same scene = same plan. Keep its id and finished assets; anything changed is re-staged/re-rendered. */
function sceneKey(s: Scene): string {
  return JSON.stringify([s.stage, (s.lines ?? []).map((l) => [l.speaker, l.text, l.emotion]), s.transitionIn, s.onScreenText, s.brandMoment]);
}

function abs(rel?: string): string {
  return rel ? dataPath(rel) : "";
}

function show(p: Project): void {
  console.log(`${p.id}  "${p.script?.title ?? p.topic}"  status=${p.status}  quality=${p.renderQuality ?? "settings default"}  fps=${p.fps ?? 30}`);
  for (const [i, s] of (p.script?.scenes ?? []).entries()) {
    console.log(`  scene ${i + 1} [${s.stage?.set}] storyboard=${s.storyboard?.status ?? "none"} clip=${s.clip.status}${s.clip.model ? `(${s.clip.model})` : ""}`);
    for (const st of s.storyboard?.stills ?? []) console.log(`    still: ${abs(st)}`);
    if (s.clip.path) console.log(`    clip:  ${abs(s.clip.path)}`);
    if (s.blend) console.log(`    blend: ${abs(s.blend)}`);
    if (s.storyboard?.error) console.log(`    error: ${s.storyboard.error}`);
    if (s.clip.error) console.log(`    error: ${s.clip.error}`);
  }
  if (p.render.path) console.log(`  VIDEO: ${abs(p.render.path)}${p.render.thumbnail ? `\n  thumbnail: ${abs(p.render.thumbnail)}` : ""}`);
  if (p.script?.caption) {
    const link = getBrand().referralLink;
    console.log(`  caption: ${p.script.caption}${link ? `\n  link: ${link}` : ""}\n  hashtags: ${p.script.hashtags.map((h) => `#${h}`).join(" ")}`);
  }
}

let active: string | null = null;

/** Ctrl-C / kill: stop Blender, clear the project's in-flight markers (finished frames are kept). */
for (const sig of ["SIGINT", "SIGTERM"] as const) {
  process.on(sig, () => {
    if (active) {
      cancel3d(active);
      const p = mustGetProject(active);
      if (resetInterrupted(p, "Cancelled. Run render again to resume (finished frames are kept).")) saveProject(p);
      console.error(`\n✖ cancelled ${active}; run the same command again to resume.`);
    }
    process.exit(130);
  });
}

function ready(id?: string): void {
  const problems = preflight3d();
  if (problems.length) fail(problems.join(" "));
  if (id) {
    const p = mustGetProject(id);
    if (p.busy) fail(`Project ${id} is busy (${p.busy}). If nothing is running any more: npm run studio -- reset ${id}`);
    active = id;
  }
}

async function storyboard(id: string, sceneNo?: string): Promise<void> {
  ready(id);
  const p = mustGetProject(id);
  const scene = sceneNo ? p.script?.scenes[Number(sceneNo) - 1] : undefined;
  if (sceneNo && !scene) fail(`No scene ${sceneNo}.`);
  const t0 = Date.now();
  await storyboard3d(id, scene?.id);
  console.log(`✔ storyboard in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  show(mustGetProject(id));
}

async function renderProject(id: string, flags: Record<string, string>): Promise<void> {
  ready(id);
  const q = quality(flags);
  await updateProject(id, (x) => {
    x.approved = true;
    if (x.status === "script_ready" || x.status === "draft") x.status = "approved";
    if (q) x.renderQuality = q;
  });
  const t0 = Date.now();
  let lastMsg = "";
  const timer = setInterval(() => {
    const p = mustGetProject(id);
    const msg = (p.script?.scenes ?? []).map((s, i) => (s.clip.status === "running" ? `scene ${i + 1}: ${s.clip.message ?? "running"}` : "")).filter(Boolean).join(" | ");
    if (msg && msg !== lastMsg) console.log(`  … ${msg}`);
    lastMsg = msg;
  }, 30000);
  try {
    if (flags.scene) {
      const s = mustGetProject(id).script?.scenes[Number(flags.scene) - 1];
      if (!s) fail(`No scene ${flags.scene}.`);
      await renderScene3d(id, s.id);
    } else {
      await produce3d(id);
    }
  } finally {
    clearInterval(timer);
  }
  console.log(`✔ rendered in ${((Date.now() - t0) / 60000).toFixed(1)} min`);
  show(mustGetProject(id));
}

async function main(): Promise<void> {
  const { cmd, pos, flags } = args();
  switch (cmd) {
    case "guide": {
      const all = getCharacters();
      const cast = pos.length ? all.filter((c) => pos.includes(c.id)) : all;
      const d = (Number(flags.duration) || 30) as DurationTarget;
      const b = WORD_BUDGET[d] ?? WORD_BUDGET[30];
      const m = manifest();
      console.log(studioSystemPrompt(cast));
      console.log(`\n## Script file format (JSON) for a ${d}s video: ${b.words[0]}-${b.words[1]} spoken words over ${Math.max(3, b.scenes[0] - 2)}-${b.scenes[1] - 2} scenes`);
      console.log(`Top level: topic, category (${CATEGORIES.join("|")}), duration (15|30|45|60), cast [ids], title, logline, acts {beginning,middle,end}, hookArchetype, hookText (<=6 words, on screen), thumbnailText, cta, caption, hashtags [no #], musicPrompt, scenes [...].
Scene: description, act (beginning|middle|end), transitionIn, sfx, onScreenText, brandMoment (none|device-popup|logo-reveal),
  lines [{speaker (cast id or "narrator"), text, emotion}],
  stage {set, timeOfDay, screen (brand|neutral), actors [{id, mark, emotion, holding}], props [{id, type, at, appearAt (-1 or 0-1)}],
         beats [{actor, action, t0, t1, target, prop, emotion}], camera {shot, move, subjects [ids], target, angle (front|left|right|behind), aim (0-1, optional), frame (metres, optional)}}.
Optional fields may be left out; they get sensible defaults. Valid emotions: ${m.emotions.join(", ")}.
Example: scripts/videos/qc-wrong-color.json`);
      return;
    }
    case "check":
      if (!pos.length) fail("Give one or more script files.");
      for (const f of pos) report(load(f));
      return;
    case "new": {
      const l = load(pos[0]);
      report(l);
      const p = create(l, flags);
      console.log(`✔ project ${p.id} created. Next: npm run studio -- storyboard ${p.id}`);
      return;
    }
    case "update": {
      const id = pos[0];
      const l = load(pos[1]);
      report(l);
      await updateProject(id, (p) => {
        const old = new Map((p.script?.scenes ?? []).map((s) => [sceneKey(s), s]));
        l.script.scenes = l.script.scenes.map((s) => {
          const prev = old.get(sceneKey(s));
          return prev ? { ...s, id: prev.id, storyboard: prev.storyboard, blend: prev.blend, clip: prev.clip, keyframe: prev.keyframe, lines: prev.lines, sfxAudio: prev.sfxAudio } : s;
        });
        p.script = l.script;
        p.castIds = l.meta.cast;
        p.approved = false;
        p.status = "script_ready";
        p.render = { status: "idle" };
      });
      console.log(`✔ project ${id} updated (unchanged scenes keep their storyboard and renders).`);
      return;
    }
    case "storyboard":
      return storyboard(pos[0], pos[1]);
    case "render":
      return renderProject(pos[0], flags);
    case "make": {
      if (!pos.length) fail("Give one or more script files.");
      const loaded = pos.map(load);
      loaded.forEach(report);
      const results: string[] = [];
      for (const l of loaded) {
        const p = create(l, flags);
        console.log(`\n▶ ${l.file} → project ${p.id}`);
        try {
          await storyboard(p.id);
          await renderProject(p.id, flags);
          results.push(`✔ ${l.file}: ${abs(mustGetProject(p.id).render.path)}`);
        } catch (e) {
          results.push(`✖ ${l.file} (project ${p.id}): ${errMsg(e)}`);
        }
      }
      console.log(`\n${results.join("\n")}`);
      if (results.some((r) => r.startsWith("✖"))) process.exitCode = 1;
      return;
    }
    case "list":
      for (const p of listProjects()) console.log(`${p.id}  ${p.engine ?? "ai"}  ${p.status.padEnd(15)} ${p.script?.title ?? p.topic}${p.render.path ? `  → ${abs(p.render.path)}` : ""}`);
      return;
    case "config": {
      const s = getSettings() as unknown as Record<string, Record<string, unknown>>;
      for (const kv of pos) {
        const [key, val] = kv.split("=");
        const [group, field] = key.split(".");
        if (!field || !(group in s) || typeof s[group] !== "object" || group === "keys") fail(`Unknown setting ${key} (keys are set in the dashboard or environment).`);
        const v = val === "true" ? true : val === "false" ? false : val !== "" && !Number.isNaN(Number(val)) ? Number(val) : val;
        saveSettings({ [group]: { ...s[group], [field]: v } } as never);
      }
      const now = getSettings();
      console.log(JSON.stringify({ blender: now.blender, tts: now.tts, audio: now.audio }, null, 2));
      return;
    }
    case "brand": {
      // Same as the dashboard's Brand page: logo, confirmed offers, approved names, referral link.
      for (const kv of pos) {
        const i = kv.indexOf("=");
        const key = kv.slice(0, i);
        const val = kv.slice(i + 1).trim();
        if (i < 0 || !val) fail(`Use key=value, e.g. brand "offer=40% off shipping" (got ${kv}).`);
        const b = getBrand();
        if (key === "logo") {
          const ext = path.extname(val).toLowerCase();
          if (![".png", ".svg", ".webp", ".jpg", ".jpeg"].includes(ext)) fail("The logo must be a PNG, SVG, WEBP or JPG file.");
          if (!fs.existsSync(val)) fail(`No file at ${val}`);
          const dir = path.join(DATA_DIR, "brand");
          fs.mkdirSync(dir, { recursive: true });
          const original = path.join(dir, `logo-main-original${ext}`);
          fs.copyFileSync(val, original);
          const png = path.join(dir, `logo-main-${Date.now()}.png`);
          await sharp(original, { density: 400 }).png().toFile(png);
          saveBrand({ logoPath: path.relative(DATA_DIR, png).split(path.sep).join("/") });
        } else if (key === "offer") saveBrand({ offers: [...new Set([...(b.offers ?? []), val])] });
        else if (key === "name") saveBrand({ approvedNames: [...new Set([...(b.approvedNames ?? []), val])] });
        else if (key === "link") saveBrand({ referralLink: val });
        else fail(`Unknown brand setting "${key}". Use logo, offer, name or link.`);
      }
      const b = getBrand();
      console.log(JSON.stringify({ logo: b.logoPath ?? null, offers: b.offers, approvedNames: b.approvedNames ?? [], referralLink: b.referralLink }, null, 2));
      return;
    }
    case "reset": {
      const p = mustGetProject(pos[0]);
      resetInterrupted(p, "Reset from the CLI. Run render again to resume (finished frames are kept).");
      saveProject(p);
      console.log(`✔ ${p.id} reset`);
      return;
    }
    case "show":
      return show(mustGetProject(pos[0]));
    default:
      console.log(fs.readFileSync(new URL(import.meta.url), "utf8").split("\n").filter((x) => x.startsWith("//")).slice(0, 15).map((x) => x.slice(3)).join("\n"));
  }
}

main().catch((e) => fail(errMsg(e)));
