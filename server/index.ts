import fs from "node:fs";
import path from "node:path";
import express, { type NextFunction, type Request, type Response } from "express";
import multer from "multer";
import sharp from "sharp";
import type { BatchOptions, Category, Character, DurationTarget, NarratorConfig, Project, ProviderStatus, Scene, Script } from "../shared/types.js";
import { HOOK_ARCHETYPES, IMAGE_MODELS, OPENAI_VOICES, RECOMMENDED_VOICES, STYLES, TOPICS, VIDEO_MODELS } from "./catalog.js";
import {
  DATA_DIR,
  dataPath,
  getBrand,
  getCharacters,
  getSettings,
  maskedSettings,
  PORT,
  relData,
  ROOT,
  saveBrand,
  saveCharacters,
  saveSettings,
  upsertCharacter,
} from "./config.js";
import { listElevenVoices, previewVoice } from "./providers/audio.js";
import { newProject, runBatch } from "./pipeline/batch.js";
import {
  ensureCharacterSheet,
  estimateCost,
  generateScript,
  generateVoice,
  cancel3d,
  preflight,
  preflight3d,
  produce3d,
  renderScene3d,
  storyboard3d,
  produce,
  recheckCompliance,
  regenerateScene,
  render,
  resetLimiters,
  voiceHash,
  type Mode,
} from "./pipeline/produce.js";
import { publishKit } from "./pipeline/publish.js";
import { blenderInfo, buildAssetLibrary, renderCharacterPreview, resetBlenderLimiter, specHash } from "./pipeline/blender.js";
import { blankStudioScene, soleSpeaker, syncDerivedFields } from "./pipeline/story3d.js";
import { characterSpec, manifest, sanitizeStage, SET_DESCRIPTIONS } from "./engine3d.js";
import { blankScene, scriptWordCount, WORD_BUDGET } from "./pipeline/script.js";
import { deleteProject, getBatch, listBatches, listProjects, log, mustGetProject, newId, recoverInterrupted, saveProject, updateProject } from "./store.js";
import { errMsg, hashString } from "./util.js";

const app = express();
app.use(express.json({ limit: "5mb" }));

// Generated media. Only asset folders are exposed, never settings.json (which holds API keys).
for (const sub of ["projects", "brand", "characters", "music", "cache", "library"]) {
  app.use(`/media/${sub}`, express.static(path.join(DATA_DIR, sub), { fallthrough: false, maxAge: "1h" }));
}

const upload = multer({ dest: path.join(DATA_DIR, "tmp"), limits: { fileSize: 60 * 1024 * 1024 } });

type Handler = (req: Request, res: Response) => unknown | Promise<unknown>;
const h = (fn: Handler) => (req: Request, res: Response, next: NextFunction) =>
  Promise.resolve()
    .then(() => fn(req, res))
    .then((value) => {
      if (!res.headersSent) res.json(value ?? { ok: true });
    })
    .catch(next);

/** Start a long job in the background; failures are recorded on the project. */
function background(projectId: string, label: string, job: () => Promise<unknown>): void {
  job().catch((e) => log(projectId, "error", `${label} failed: ${errMsg(e)}`).catch(() => undefined));
}

function withMeta(p: Project) {
  return {
    ...p,
    meta: {
      cost: estimateCost(p),
      wordCount: p.script ? scriptWordCount(p.script) : 0,
      wordBudget: WORD_BUDGET[p.duration],
      voiceStale: !!(p.script && p.voice.status === "done" && p.voice.hash !== voiceHash(p)),
    },
  };
}

// ---------------------------------------------------------------- catalog / status

app.get(
  "/api/catalog",
  h(() => ({
    styles: STYLES,
    topics: TOPICS,
    hookArchetypes: HOOK_ARCHETYPES,
    videoModels: VIDEO_MODELS,
    imageModels: IMAGE_MODELS,
    recommendedVoices: RECOMMENDED_VOICES,
    openaiVoices: OPENAI_VOICES,
    durations: [15, 30, 45, 60],
    wordBudget: WORD_BUDGET,
    engine: { ...manifest(), setDescriptions: SET_DESCRIPTIONS },
    onlySpeaker: soleSpeaker()?.id ?? null,
  })),
);

app.get(
  "/api/status",
  h(() => {
    const s = getSettings();
    const providers: ProviderStatus[] = [
      { id: "llm", label: "Script writer", configured: s.llm.provider === "anthropic" ? !!s.keys.anthropic : !!s.keys.openai, detail: s.llm.provider === "anthropic" ? `Claude (${s.llm.anthropicModel})` : `OpenAI (${s.llm.openaiModel})` },
      {
        id: "image",
        label: "Keyframe artist",
        configured: s.image.provider === "fal" ? !!s.keys.fal : s.image.provider === "openai" ? !!s.keys.openai : false,
        detail: s.image.provider === "fal" ? `fal.ai: ${s.image.falEditModel}` : s.image.provider === "openai" ? `OpenAI ${s.image.openaiModel}` : "Draft storyboard cards only",
      },
      { id: "video", label: "Animator", configured: s.video.provider === "fal" && !!s.keys.fal, detail: s.video.provider === "fal" ? `fal.ai: ${s.video.falModel}` : "Animatic only" },
      { id: "tts", label: "Narrator", configured: s.tts.provider === "elevenlabs" ? true : !!s.keys.openai, detail: s.tts.provider === "elevenlabs" ? `ElevenLabs ${s.tts.elevenModel}${s.keys.elevenlabs ? "" : " (no key stored: relies on proxy)"}` : `OpenAI ${s.tts.openaiModel}` },
      { id: "audio", label: "Music & SFX", configured: true, detail: `Music: ${s.audio.music}, SFX: ${s.audio.sfx}` },
    ];
    const b = blenderInfo();
    providers.unshift({ id: "blender", label: "3D animation (Blender, local)", configured: !!b.path, detail: b.path ? `Blender ${b.version} · ${s.blender.quality} quality${s.blender.onTwos ? " · on twos" : ""}` : (b.error ?? "not found") });
    const brand = getBrand();
    return {
      providers,
      finalReady: preflight("final").length === 0,
      finalProblems: preflight("final"),
      blenderReady: preflight3d().length === 0,
      blenderProblems: preflight3d(),
      brandReady: !!brand.logoPath,
      referralSet: !!brand.referralLink,
    };
  }),
);

// ---------------------------------------------------------------- settings / brand

app.get("/api/settings", h(() => maskedSettings()));
app.put(
  "/api/settings",
  h((req) => {
    saveSettings(req.body);
    resetLimiters();
    resetBlenderLimiter();
    return maskedSettings();
  }),
);

app.get("/api/voices", h(async () => {
  const s = getSettings();
  let eleven: Awaited<ReturnType<typeof listElevenVoices>> = [];
  let elevenError: string | undefined;
  try {
    eleven = await listElevenVoices();
  } catch (e) {
    elevenError = errMsg(e);
  }
  return {
    eleven,
    elevenError,
    recommended: RECOMMENDED_VOICES,
    openai: s.keys.openai ? OPENAI_VOICES.map((v) => ({ id: v, name: v, provider: "openai" })) : [],
  };
}));

app.post(
  "/api/voices/preview",
  h(async (req) => {
    const n = req.body.narrator as NarratorConfig;
    const text = String(req.body.text ?? "Okay, so here's something nobody tells you about shopping from China.").slice(0, 300);
    const key = hashString(JSON.stringify([n, text, getSettings().tts]));
    const dest = path.join(DATA_DIR, "cache", `preview-${key}.mp3`);
    if (!fs.existsSync(dest)) await previewVoice(n, text, dest);
    return { url: `/media/${relData(dest)}` };
  }),
);

app.get("/api/brand", h(() => getBrand()));
app.put("/api/brand", h((req) => saveBrand(req.body)));
app.post(
  "/api/brand/logo",
  upload.single("file"),
  h(async (req) => {
    const f = req.file;
    if (!f) throw Object.assign(new Error("No file"), { status: 400 });
    const variant = req.query.variant === "light" ? "light" : "main";
    const ext = path.extname(f.originalname).toLowerCase();
    if (![".png", ".svg", ".webp", ".jpg", ".jpeg"].includes(ext)) throw Object.assign(new Error("Upload a PNG, SVG, WEBP or JPG logo (transparent PNG or SVG recommended)."), { status: 400 });
    // Keep the original file untouched; only a lossless PNG rendition is used for compositing.
    const dir = path.join(DATA_DIR, "brand");
    const original = path.join(dir, `logo-${variant}-original${ext}`);
    fs.renameSync(f.path, original);
    const png = path.join(dir, `logo-${variant}-${Date.now()}.png`);
    await sharp(original, { density: 400 }).png().toFile(png);
    const meta = await sharp(png).metadata();
    const brand = saveBrand(variant === "light" ? { logoLightPath: relData(png) } : { logoPath: relData(png) });
    return { brand, width: meta.width, height: meta.height, hasAlpha: meta.hasAlpha };
  }),
);

// ---------------------------------------------------------------- characters

app.get("/api/characters", h(() => getCharacters()));
app.put(
  "/api/characters/:id",
  h((req) => {
    const id = String(req.params.id);
    const body = req.body as Partial<Character>;
    const existing = getCharacters().find((c) => c.id === id);
    const appearanceChanged = existing && body.appearance && body.appearance !== existing.appearance;
    const next: Character = {
      id,
      name: body.name ?? existing?.name ?? id,
      role: body.role ?? existing?.role ?? "",
      personality: body.personality ?? existing?.personality ?? "",
      appearance: body.appearance ?? existing?.appearance ?? "",
      // A new look invalidates the old reference sheets.
      references: appearanceChanged ? {} : (existing?.references ?? {}),
      spec: body.spec !== undefined ? cleanSpec(body.spec) : existing?.spec,
      voice: body.voice !== undefined ? (body.voice ?? undefined) : existing?.voice,
      preview: existing?.preview,
    };
    return upsertCharacter(next);
  }),
);
app.post(
  "/api/characters",
  h((req) => {
    const body = req.body as Partial<Character>;
    if (!body.name || (!body.appearance && !body.spec)) throw Object.assign(new Error("Name and an appearance or 3D spec are required"), { status: 400 });
    const id = body.name.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "") || newId();
    if (id === "narrator" || getCharacters().some((c) => c.id === id)) throw Object.assign(new Error("A character with that name exists"), { status: 409 });
    return upsertCharacter({
      id,
      name: body.name,
      role: body.role ?? "",
      personality: body.personality ?? "",
      appearance: body.appearance ?? "",
      references: {},
      spec: body.spec ? cleanSpec(body.spec) : undefined,
      voice: body.voice,
    });
  }),
);
app.delete(
  "/api/characters/:id",
  h((req) => {
    const all = getCharacters();
    const c = all.find((x) => x.id === req.params.id);
    if (c?.builtIn) throw Object.assign(new Error("Built-in characters can't be deleted (edit them instead)."), { status: 400 });
    saveCharacters(all.filter((x) => x.id !== req.params.id));
    return getCharacters();
  }),
);
app.post(
  "/api/characters/:id/sheet",
  h(async (req) => {
    const c = getCharacters().find((x) => x.id === req.params.id);
    if (!c) throw Object.assign(new Error("Character not found"), { status: 404 });
    const styleId = String(req.body.styleId ?? getSettings().defaults.styleId);
    const out = await ensureCharacterSheet(c, styleId, true);
    if (!out) throw Object.assign(new Error("Configure an image provider (fal.ai or OpenAI) to generate reference sheets."), { status: 400 });
    return getCharacters();
  }),
);
app.post(
  "/api/characters/:id/reference",
  upload.single("file"),
  h(async (req) => {
    const c = getCharacters().find((x) => x.id === req.params.id);
    if (!c || !req.file) throw Object.assign(new Error("Character or file missing"), { status: 400 });
    const styleId = String(req.query.styleId ?? getSettings().defaults.styleId);
    const dir = path.join(DATA_DIR, "characters", c.id);
    fs.mkdirSync(dir, { recursive: true });
    const dest = path.join(dir, `${styleId}-upload-${Date.now()}.png`);
    await sharp(req.file.path).png().toFile(dest);
    fs.rmSync(req.file.path, { force: true });
    upsertCharacter({ ...c, references: { ...c.references, [styleId]: relData(dest) } });
    return getCharacters();
  }),
);

/** Keep only spec keys the engine knows, with values from its option lists. */
function cleanSpec(spec: Record<string, unknown>): Record<string, unknown> {
  const m = manifest();
  const defaults = m.characterDefaults;
  const lists: Record<string, string[]> = {
    species: m.species, bodyType: m.bodyTypes, hairStyle: m.hairStyles, top: m.tops, bottom: m.bottoms, shoes: m.shoes, eyeStyle: ["dot", "round"],
    topPattern: ["", ...(m.patterns ?? [])], bottomPattern: ["", ...(m.patterns ?? [])], layer: m.layers ?? [""], metal: m.metals ?? ["gold"],
  };
  const out: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(spec ?? {})) {
    if (!(k in defaults)) continue;
    if (lists[k] && !lists[k].includes(String(v))) continue;
    if (k === "accessories") {
      if (Array.isArray(v)) out[k] = v.map(String).filter((a) => m.accessories.includes(a)).slice(0, 10);
      continue;
    }
    if (k.toLowerCase().includes("color") || k === "skinTone") {
      if (typeof v === "string" && (v === "" || /^#[0-9a-fA-F]{6}$/.test(v))) out[k] = v;
      continue;
    }
    out[k] = v;
  }
  return out;
}

app.post(
  "/api/characters/:id/preview",
  h(async (req) => {
    const c = getCharacters().find((x) => x.id === req.params.id);
    if (!c) throw Object.assign(new Error("Character not found"), { status: 404 });
    const fresh = c.preview?.hash === specHash(c) && c.preview.front && fs.existsSync(dataPath(c.preview.front));
    if (!fresh || req.body?.force) {
      const r = await renderCharacterPreview(c);
      upsertCharacter({ ...c, preview: { front: relData(r.front), threeQuarter: relData(r.threeQuarter), blend: relData(r.blend), hash: r.hash } });
    }
    return getCharacters();
  }),
);

app.get("/api/characters/:id/spec", h((req) => characterSpec(getCharacters().find((x) => x.id === req.params.id))));

let libraryJob: Promise<string> | null = null;
app.post(
  "/api/library/build",
  h(async () => {
    libraryJob ??= buildAssetLibrary().finally(() => (libraryJob = null));
    const file = await libraryJob;
    return { path: relData(file), url: `/media/${relData(file)}` };
  }),
);

// ---------------------------------------------------------------- music library

app.get("/api/music", h(() => fs.readdirSync(path.join(DATA_DIR, "music")).filter((f) => /\.(mp3|wav|m4a|aac|ogg)$/i.test(f))));
app.post(
  "/api/music",
  upload.single("file"),
  h((req) => {
    if (!req.file) throw Object.assign(new Error("No file"), { status: 400 });
    const name = req.file.originalname.replace(/[^a-zA-Z0-9._-]/g, "_");
    fs.renameSync(req.file.path, path.join(DATA_DIR, "music", name));
    return fs.readdirSync(path.join(DATA_DIR, "music"));
  }),
);

// ---------------------------------------------------------------- projects

app.get(
  "/api/projects",
  h(() =>
    listProjects().map((p) => ({
      id: p.id,
      createdAt: p.createdAt,
      topic: p.topic,
      category: p.category,
      duration: p.duration,
      styleId: p.styleId,
      status: p.status,
      approved: p.approved,
      busy: p.busy,
      title: p.script?.title,
      hookText: p.script?.hookText,
      batchId: p.batchId,
      render: p.render,
      thumbnail: p.render.thumbnail,
      scenes: p.script?.scenes.length ?? 0,
      scenesDone: p.script?.scenes.filter((s) => s.clip.status === "done").length ?? 0,
      engine: p.engine ?? "ai",
      lastError: [...p.log].reverse().find((l) => l.level === "error")?.msg,
    })),
  ),
);

app.post(
  "/api/projects",
  h((req) => {
    const b = req.body as {
      topic: string;
      category: Category;
      duration?: DurationTarget;
      styleId?: string;
      castIds?: string[];
      narrator?: NarratorConfig;
      extraDirection?: string;
      generate?: boolean;
      blank?: boolean;
      engine?: "ai" | "blender";
      renderQuality?: "draft" | "standard" | "final" | "cycles";
      fps?: 30 | 60;
    };
    if (!b.topic?.trim()) throw Object.assign(new Error("Enter a topic"), { status: 400 });
    const p = saveProject(newProject({ ...b, topic: b.topic.trim() }));
    if (b.blank) {
      p.script = {
        title: b.topic.trim(),
        logline: "",
        hookArchetype: "",
        hookText: "",
        thumbnailText: "",
        cta: getBrand().ctaOptions[0] ?? "",
        caption: "",
        hashtags: ["litbuy"],
        musicPrompt: "upbeat playful hip-hop instrumental, bouncy bass, 100 bpm",
        scenes: [p.engine === "blender" ? blankStudioScene(p.castIds) : blankScene({ transitionIn: "cut" })],
      };
      p.status = "script_ready";
      saveProject(p);
    } else if (b.generate !== false) {
      background(p.id, "Script", () => generateScript(p.id));
    }
    return withMeta(mustGetProject(p.id));
  }),
);

app.get("/api/projects/:id", h((req) => withMeta(mustGetProject(String(req.params.id)))));

app.delete(
  "/api/projects/:id",
  h((req) => {
    const p = mustGetProject(String(req.params.id));
    if (p.busy) throw Object.assign(new Error("Wait for the current job to finish before deleting."), { status: 409 });
    deleteProject(p.id);
    return { ok: true };
  }),
);

app.patch(
  "/api/projects/:id",
  h(async (req) => {
    const allowed = ["topic", "category", "duration", "styleId", "castIds", "narrator", "extraDirection", "renderQuality", "fps"] as const;
    const p = await updateProject(String(req.params.id), (x) => {
      for (const k of allowed) if (k in req.body) (x as unknown as Record<string, unknown>)[k] = req.body[k];
      if ("styleId" in req.body) {
        // Changing the style invalidates every generated frame.
        for (const s of x.script?.scenes ?? []) {
          s.keyframe = { status: "idle" };
          s.clip = { status: "idle" };
        }
      }
    });
    return withMeta(p);
  }),
);

app.post(
  "/api/projects/:id/script/generate",
  h((req) => {
    const p = mustGetProject(String(req.params.id));
    if (p.busy) throw Object.assign(new Error(`Busy: ${p.busy}`), { status: 409 });
    if (req.body?.extraDirection !== undefined) void updateProject(p.id, (x) => void (x.extraDirection = req.body.extraDirection));
    background(p.id, "Script", () => generateScript(p.id));
    return { ok: true };
  }),
);

/** Save the edited script. Scene ids are preserved so generated assets stay attached. */
app.put(
  "/api/projects/:id/script",
  h(async (req) => {
    const incoming = req.body as Script;
    const p = await updateProject(String(req.params.id), (x) => {
      if (x.busy) throw Object.assign(new Error(`Busy: ${x.busy}`), { status: 409 });
      const old = new Map((x.script?.scenes ?? []).map((s) => [s.id, s]));
      const scenes: Scene[] = (incoming.scenes ?? []).map((s) => {
        const prev = s.id ? old.get(s.id) : undefined;
        const base = prev ?? blankScene();
        const merged: Scene = {
          ...base,
          ...pickSceneFields(s),
          id: base.id,
          keyframe: base.keyframe,
          clip: base.clip,
          sfxAudio: base.sfxAudio,
          timing: base.timing,
          storyboard: base.storyboard,
          blend: base.blend,
        };
        if (prev && prev.sfx !== merged.sfx) merged.sfxAudio = { status: "idle" };
        if (x.engine === "blender") {
          const cast = (merged.stage?.actors ?? []).map((a) => a.id).filter((id) => getCharacters().some((c) => c.id === id));
          merged.stage = sanitizeStage(merged.stage, cast, merged.stage?.set ?? "bedroom").stage;
          merged.lines = (merged.lines ?? [])
            .filter((l) => l && String(l.text ?? "").trim())
            .map((l) => {
              const keep = prev?.lines?.find((o) => o.text === l.text && o.speaker === l.speaker);
              const only = soleSpeaker(x.castIds)?.id;
              const speaker = only ?? String(l.speaker || "narrator");
              return keep && keep.speaker === speaker ? { ...keep, emotion: l.emotion } : { speaker, text: String(l.text).trim(), emotion: l.emotion };
            });
          syncDerivedFields(merged);
          // A changed plan makes the rendered scene and its storyboard stale.
          const sig = (sc?: Scene) => JSON.stringify([sc?.stage, (sc?.lines ?? []).map((l) => [l.speaker, l.text, l.emotion])]);
          if (prev && sig(prev) !== sig(merged)) {
            merged.clip = { status: "idle" };
            merged.storyboard = { ...(merged.storyboard ?? { status: "idle" }), status: merged.storyboard?.stills ? "done" : "idle", message: merged.storyboard?.stills ? "Plan changed: re-draw to update" : undefined };
          }
        }
        return merged;
      });
      x.script = {
        title: incoming.title ?? "",
        logline: incoming.logline ?? "",
        hookArchetype: incoming.hookArchetype ?? "",
        hookText: incoming.hookText ?? "",
        thumbnailText: incoming.thumbnailText ?? "",
        cta: incoming.cta ?? "",
        caption: incoming.caption ?? "",
        hashtags: (incoming.hashtags ?? []).map((t) => String(t).replace(/^#/, "")),
        musicPrompt: incoming.musicPrompt ?? "",
        acts: incoming.acts ?? x.script?.acts,
        scenes,
      };
      if (x.music.prompt && x.music.prompt !== x.script.musicPrompt) x.music = { status: "idle" };
      recheckCompliance(x);
      if (x.status === "draft") x.status = "script_ready";
    });
    return withMeta(p);
  }),
);

function pickSceneFields(s: Partial<Scene>): Partial<Scene> {
  const keys: (keyof Scene)[] = [
    "narration", "estDuration", "visual", "characters", "characterActions", "expressions", "camera", "environment",
    "props", "animation", "transitionIn", "cameraFx", "sfx", "emphasis", "onScreenText", "brandMoment", "promptNotes",
    "lines", "stage",
  ];
  const out: Partial<Scene> = {};
  for (const k of keys) if (k in s) (out as Record<string, unknown>)[k] = s[k];
  return out;
}

app.post(
  "/api/projects/:id/approve",
  h(async (req) => {
    const p = await updateProject(String(req.params.id), (x) => {
      if (!x.script?.scenes.length) throw Object.assign(new Error("Nothing to approve"), { status: 400 });
      if (x.engine === "blender") {
        const empty = x.script.scenes.findIndex((s) => !s.lines?.length || !s.stage);
        if (empty >= 0) throw Object.assign(new Error(`Scene ${empty + 1} needs at least one line and a stage plan.`), { status: 400 });
      } else {
        const empty = x.script.scenes.findIndex((s) => !s.narration.trim() || !s.visual.trim());
        if (empty >= 0) throw Object.assign(new Error(`Scene ${empty + 1} needs narration and a visual description.`), { status: 400 });
      }
      x.approved = req.body?.approved !== false;
      if (x.approved && (x.status === "script_ready" || x.status === "draft")) x.status = "approved";
      if (!x.approved) x.status = "script_ready";
    });
    return withMeta(p);
  }),
);

app.post(
  "/api/projects/:id/voice",
  h((req) => {
    const id = String(req.params.id);
    const p = mustGetProject(id);
    if (!p.script) throw Object.assign(new Error("No script"), { status: 400 });
    background(id, "Narration", () => generateVoice(id, !!req.body?.force));
    return { ok: true };
  }),
);

app.post(
  "/api/projects/:id/produce",
  h((req) => {
    const id = String(req.params.id);
    const mode: Mode = req.body?.mode === "animatic" ? "animatic" : "final";
    const p = mustGetProject(id);
    const problems = p.engine === "blender" ? preflight3d() : preflight(mode);
    if (problems.length) throw Object.assign(new Error(problems.join(" ")), { status: 400 });
    if (!p.approved) throw Object.assign(new Error("Approve the script first."), { status: 400 });
    if (p.busy) throw Object.assign(new Error(`Busy: ${p.busy}`), { status: 409 });
    if (p.engine === "blender") background(id, "3D production", () => produce3d(id, { render: req.body?.render !== false }));
    else background(id, "Production", () => produce(id, mode, { render: req.body?.render !== false }));
    return { ok: true };
  }),
);

app.post(
  "/api/projects/:id/render",
  h((req) => {
    const id = String(req.params.id);
    const p = mustGetProject(id);
    if (p.busy) throw Object.assign(new Error(`Busy: ${p.busy}`), { status: 409 });
    const missing = p.script?.scenes.findIndex((s) => s.clip.status !== "done");
    if (missing === undefined || missing >= 0) throw Object.assign(new Error(`Scene ${(missing ?? 0) + 1} isn't animated yet.`), { status: 400 });
    background(id, "Render", () => render(id));
    return { ok: true };
  }),
);

app.post(
  "/api/projects/:id/scenes/:sceneId/regenerate",
  h(async (req) => {
    const id = String(req.params.id);
    const sceneId = String(req.params.sceneId);
    if (mustGetProject(id).engine === "blender") {
      const problems = preflight3d();
      if (problems.length) throw Object.assign(new Error(problems.join(" ")), { status: 400 });
      if (req.body?.what === "storyboard") background(id, "Storyboard", () => storyboard3d(id, sceneId));
      else background(id, "Scene render", () => renderScene3d(id, sceneId));
      return { ok: true };
    }
    const what = (["keyframe", "clip", "both"].includes(req.body?.what) ? req.body.what : "both") as "keyframe" | "clip" | "both";
    const mode: Mode = req.body?.mode === "animatic" ? "animatic" : "final";
    const problems = preflight(mode);
    if (problems.length) throw Object.assign(new Error(problems.join(" ")), { status: 400 });
    if (typeof req.body?.promptNotes === "string") {
      await updateProject(id, (x) => {
        const s = x.script?.scenes.find((y) => y.id === sceneId);
        if (s) s.promptNotes = req.body.promptNotes;
      });
    }
    background(id, "Scene regeneration", () => regenerateScene(id, sceneId, what, mode));
    return { ok: true };
  }),
);

app.post(
  "/api/projects/:id/storyboard",
  h((req) => {
    const id = String(req.params.id);
    const p = mustGetProject(id);
    if (p.engine !== "blender") throw Object.assign(new Error("Storyboards are drawn by the 3D engine."), { status: 400 });
    const problems = preflight3d();
    if (problems.length) throw Object.assign(new Error(problems.join(" ")), { status: 400 });
    if (p.busy) throw Object.assign(new Error(`Busy: ${p.busy}`), { status: 409 });
    const sceneId = typeof req.body?.sceneId === "string" ? req.body.sceneId : undefined;
    background(id, "Storyboard", () => storyboard3d(id, sceneId));
    return { ok: true };
  }),
);

app.post(
  "/api/projects/:id/cancel",
  h(async (req) => {
    const id = String(req.params.id);
    const n = cancel3d(id);
    if (n) await log(id, "warn", "Blender render cancelled. Finished frames are kept; rendering again resumes where it stopped.");
    return { cancelled: n };
  }),
);

app.get(
  "/api/projects/:id/scenes/:sceneId/blend",
  h((req, res) => {
    const p = mustGetProject(String(req.params.id));
    const sc = p.script?.scenes.find((s) => s.id === req.params.sceneId);
    if (!sc?.blend || !fs.existsSync(dataPath(sc.blend))) throw Object.assign(new Error("No .blend for this scene yet (draw the storyboard first)."), { status: 404 });
    res.download(dataPath(sc.blend), `${p.id}-scene-${p.script!.scenes.indexOf(sc) + 1}.blend`);
  }),
);

app.get("/api/projects/:id/publish", h((req) => publishKit(mustGetProject(String(req.params.id)))));

app.get(
  "/api/projects/:id/download",
  h((req, res) => {
    const p = mustGetProject(String(req.params.id));
    if (p.render.status !== "done" || !p.render.path) throw Object.assign(new Error("Not rendered yet"), { status: 404 });
    res.download(dataPath(p.render.path));
  }),
);

// ---------------------------------------------------------------- batches

app.get("/api/batches", h(() => listBatches()));
app.get("/api/batches/:id", h((req) => getBatch(String(req.params.id)) ?? Promise.reject(Object.assign(new Error("Not found"), { status: 404 }))));
app.post(
  "/api/batches",
  h(async (req) => {
    const b = req.body as BatchOptions;
    const count = Math.min(20, Math.max(1, Number(b.count) || 1));
    if (b.autoRun !== "script") {
      const problems = (b.engine ?? "blender") === "blender" ? preflight3d() : preflight(b.autoRun === "final" ? "final" : "animatic");
      if (problems.length) throw Object.assign(new Error(problems.join(" ")), { status: 400 });
    }
    const s = getSettings();
    if (!(s.llm.provider === "anthropic" ? s.keys.anthropic : s.keys.openai)) {
      throw Object.assign(new Error("Batch generation needs a script-writer key (Anthropic or OpenAI) in Settings."), { status: 400 });
    }
    return runBatch({ ...b, count, duration: b.duration ?? s.defaults.duration, styleId: b.styleId ?? s.defaults.styleId, categories: b.categories ?? [] });
  }),
);

// ---------------------------------------------------------------- web app

const dist = path.join(ROOT, "dist");
if (fs.existsSync(dist)) {
  app.use(express.static(dist));
  app.get(/^\/(?!api|media).*/, (_req, res) => res.sendFile(path.join(dist, "index.html")));
}

app.use((err: Error & { status?: number }, _req: Request, res: Response, _next: NextFunction) => {
  const status = err.status ?? 500;
  if (status >= 500) console.error(err);
  res.status(status).json({ error: err.message });
});

recoverInterrupted();
const HOST = process.env.HOST ?? "127.0.0.1";
app.listen(PORT, HOST, () => {
  console.log(`Litbuy Toon Studio API on http://${HOST}:${PORT}  (data: ${DATA_DIR})`);
});
