import fs from "node:fs";
import path from "node:path";
import type { Character, GeneratedAsset, Project, Scene } from "../../shared/types.js";
import { styleById } from "../catalog.js";
import { DATA_DIR, dataPath, getBrand, getCharacters, getSettings, relData, upsertCharacter } from "../config.js";
import { music, soundEffect, synthesize } from "../providers/audio.js";
import { generateImage } from "../providers/image.js";
import { animate } from "../providers/video.js";
import { getProject, listProjects, log, mustGetProject, projectDir, updateProject } from "../store.js";
import { errMsg, hashString, limiter, ProviderError } from "../util.js";
import { characterSheetPrompt, keyframePrompt, motionPrompt } from "./prompts.js";
import { END_CARD_SECONDS, renderProject, transitionFor } from "./render.js";
import { checkCompliance, writeScript, projectAvoidList } from "./script.js";
import { alignWords, joinNarration, sceneWindows } from "./timing.js";
import { dialogueHash, recordDialogue } from "./dialogue.js";
import { writeStudioScript } from "./story3d.js";
import { blenderInfo, cancelBlender, renderScene, storyboardScene } from "./blender.js";

export type Mode = "final" | "animatic";

let imageLimit = limiter(getSettings().concurrency.images);
let videoLimit = limiter(getSettings().concurrency.videos);
export function resetLimiters(): void {
  const s = getSettings();
  imageLimit = limiter(s.concurrency.images);
  videoLimit = limiter(s.concurrency.videos);
}

const now = () => new Date().toISOString();

function sceneOf(p: Project, sceneId: string): Scene {
  const s = p.script?.scenes.find((x) => x.id === sceneId);
  if (!s) throw Object.assign(new Error("Scene not found"), { status: 404 });
  return s;
}

async function setSceneAsset(projectId: string, sceneId: string, key: "keyframe" | "clip" | "sfxAudio", patch: Partial<GeneratedAsset>, replace = false) {
  await updateProject(projectId, (p) => {
    const s = sceneOf(p, sceneId);
    s[key] = replace ? ({ status: "idle", ...patch } as GeneratedAsset) : { ...s[key], ...patch };
  });
}

/** Guard against two full runs on the same project. */
async function withBusy<T>(projectId: string, label: string, fn: () => Promise<T>): Promise<T> {
  const p = mustGetProject(projectId);
  if (p.busy) throw Object.assign(new Error(`Already working on: ${p.busy}`), { status: 409 });
  await updateProject(projectId, (x) => void (x.busy = label));
  try {
    return await fn();
  } finally {
    await updateProject(projectId, (x) => void (x.busy = null));
  }
}

// ---------------------------------------------------------------- preflight

export function preflight(mode: Mode): string[] {
  const s = getSettings();
  const problems: string[] = [];
  if (mode === "final") {
    if (s.image.provider === "fal" && !s.keys.fal) problems.push("Add a fal.ai key (FAL_KEY) for keyframe images, or pick another image provider.");
    if (s.image.provider === "openai" && !s.keys.openai) problems.push("Add an OpenAI key for keyframe images.");
    if (s.image.provider === "draft") problems.push("Final videos need a real image provider (Settings → Image).");
    if (s.video.provider !== "fal") problems.push("Final videos need a video model (Settings → Video → fal.ai).");
    else if (!s.keys.fal) problems.push("Add a fal.ai key (FAL_KEY) to animate scenes with Kling / Seedance / Veo.");
  }
  if (s.tts.provider === "openai" && !s.keys.openai) problems.push("Add an OpenAI key for narration, or switch narration to ElevenLabs.");
  return problems;
}

function imageAvailable(): boolean {
  const s = getSettings();
  if (s.image.provider === "fal") return !!s.keys.fal;
  if (s.image.provider === "openai") return !!s.keys.openai;
  return false;
}

// ---------------------------------------------------------------- script

export async function generateScript(projectId: string): Promise<void> {
  const p = mustGetProject(projectId);
  await updateProject(projectId, (x) => {
    x.status = "scripting";
    x.busy = "Writing script";
  });
  await log(projectId, "info", `Writing a ${p.duration}s ${p.category} script about "${p.topic}"`);
  try {
    const avoid = projectAvoidList(listProjects().filter((x) => x.id !== projectId));
    const script = await (p.engine === "blender" ? writeStudioScript : writeScript)({
      topic: p.topic,
      category: p.category,
      duration: p.duration,
      styleId: p.styleId,
      castIds: p.castIds,
      extraDirection: p.extraDirection,
      brief: p.brief,
      avoid,
    });
    await updateProject(projectId, (x) => {
      x.script = script;
      x.status = "script_ready";
      x.approved = false;
      x.voice = { status: "idle" };
      x.render = { status: "idle" };
    });
    await log(projectId, script.warnings?.length ? "warn" : "info", `Script ready: "${script.title}" (${script.scenes.length} scenes${script.warnings?.length ? `, ${script.warnings.length} claim warnings to review` : ""})`);
  } catch (e) {
    await updateProject(projectId, (x) => void (x.status = x.script ? "script_ready" : "draft"));
    await log(projectId, "error", `Script generation failed: ${errMsg(e)}`);
    throw e;
  } finally {
    await updateProject(projectId, (x) => void (x.busy = null));
  }
}

export function recheckCompliance(p: Project): void {
  if (p.script) p.script.warnings = checkCompliance(p.script);
}

// ---------------------------------------------------------------- voice

export function voiceHash(p: Project): string {
  if (p.engine === "blender") return dialogueHash(p);
  const s = getSettings();
  const text = joinNarration(p.script!.scenes.map((x) => x.narration)).text;
  return hashString(JSON.stringify([text, p.narrator, s.tts.elevenModel, s.tts.openaiModel]));
}

export async function generateVoice(projectId: string, force = false): Promise<void> {
  const p = mustGetProject(projectId);
  if (!p.script) throw new Error("No script yet");
  const hash = voiceHash(p);
  if (!force && p.voice.status === "done" && p.voice.hash === hash && p.voice.path && fs.existsSync(dataPath(p.voice.path))) {
    await applyTimings(projectId);
    return;
  }
  if (p.engine === "blender") return generateDialogueVoice(projectId, hash);
  const narr = joinNarration(p.script.scenes.map((s) => s.narration));
  if (!narr.text.trim()) throw new Error("The script has no narration.");
  await updateProject(projectId, (x) => void (x.voice = { status: "running", startedAt: now(), message: "Recording narration" }));
  await log(projectId, "info", `Recording narration with ${p.narrator.voiceName ?? p.narrator.voiceId} (${p.narrator.provider}, speed ${p.narrator.speed})`);
  try {
    const dest = path.join(projectDir(projectId), `voice-${hash}.mp3`);
    const tts = await synthesize(narr.text, p.narrator, dest);
    const words = alignWords(narr, tts.alignment);
    await updateProject(projectId, (x) => {
      x.voice = {
        status: "done",
        path: relData(dest),
        provider: tts.provider,
        model: tts.model,
        words,
        duration: tts.duration,
        hash,
        finishedAt: now(),
        message: tts.estimated ? "Word timings estimated (this TTS gives no timestamps)" : undefined,
      };
    });
    await applyTimings(projectId);
    await log(projectId, "info", `Narration ready (${tts.duration.toFixed(1)}s, ${words.length} words)`);
  } catch (e) {
    await updateProject(projectId, (x) => void (x.voice = { ...x.voice, status: "failed", error: errMsg(e) }));
    await log(projectId, "error", `Narration failed: ${errMsg(e)}`);
    throw e;
  }
}

/** 3D engine: every line in its speaker's voice, laid out and mixed into one track. */
async function generateDialogueVoice(projectId: string, hash: string): Promise<void> {
  const p = mustGetProject(projectId);
  await updateProject(projectId, (x) => void (x.voice = { status: "running", startedAt: now(), message: "Recording dialogue" }));
  const speakers = [...new Set(p.script!.scenes.flatMap((s) => (s.lines ?? []).map((l) => l.speaker)))];
  await log(projectId, "info", `Recording dialogue for ${speakers.join(", ")} (each with their own voice)`);
  try {
    const res = await recordDialogue(p, (done, total) => {
      void updateProject(projectId, (x) => void (x.voice = { ...x.voice, message: `Recording line ${done}/${total}` }));
    });
    await updateProject(projectId, (x) => {
      x.script!.scenes.forEach((s, i) => (s.lines = res.lines[i]));
      x.voice = { status: "done", path: res.path, words: res.words, duration: res.duration, hash, provider: "multi-voice", finishedAt: now() };
    });
    await applyTimings(projectId);
    await log(projectId, "info", `Dialogue ready (${res.duration.toFixed(1)}s, ${res.lines.flat().length} lines)`);
  } catch (e) {
    await updateProject(projectId, (x) => void (x.voice = { ...x.voice, status: "failed", error: errMsg(e) }));
    await log(projectId, "error", `Dialogue recording failed: ${errMsg(e)}`);
    throw e;
  }
}

async function applyTimings(projectId: string): Promise<void> {
  await updateProject(projectId, (p) => {
    if (!p.script || !p.voice.words || !p.voice.duration) return;
    const brand = getBrand();
    const tail = brand.showEndCard ? Math.max(0.8, END_CARD_SECONDS - 0.9) : 0.6;
    const windows = sceneWindows(p.voice.words, p.script.scenes.length, p.voice.duration, tail);
    p.script.scenes.forEach((s, i) => (s.timing = windows[i]));
  });
}

// ---------------------------------------------------------------- characters

export async function ensureCharacterSheet(c: Character, styleId: string, force = false): Promise<string | null> {
  const existing = c.references[styleId];
  if (!force && existing && fs.existsSync(dataPath(existing))) return dataPath(existing);
  if (!imageAvailable()) return null;
  const dir = path.join(DATA_DIR, "characters", c.id);
  fs.mkdirSync(dir, { recursive: true });
  const dest = path.join(dir, `${styleId}-${Date.now()}.png`);
  console.log(`[characters] generating ${c.name} reference sheet (${styleId})`);
  const res = await imageLimit(() => generateImage({ prompt: characterSheetPrompt(c, styleById(styleId)), refs: [], aspect: "16:9", dest }));
  const fresh = getCharacters().find((x) => x.id === c.id) ?? c;
  upsertCharacter({ ...fresh, references: { ...fresh.references, [styleId]: relData(res.path) } });
  return res.path;
}

// ---------------------------------------------------------------- keyframes + clips

export async function generateKeyframe(projectId: string, sceneId: string, mode: Mode, styleFrame?: string): Promise<void> {
  const p = mustGetProject(projectId);
  const scene = sceneOf(p, sceneId);
  const idx = p.script!.scenes.indexOf(scene);
  const style = styleById(p.styleId);
  const cast = getCharacters().filter((c) => scene.characters.includes(c.id));
  await setSceneAsset(projectId, sceneId, "keyframe", { status: "queued", error: undefined, message: "Waiting for an image slot" });
  // A new keyframe invalidates the clip that was animated from the old one.
  await setSceneAsset(projectId, sceneId, "clip", { status: "idle" }, true);
  try {
    await imageLimit(async () => {
      const useDraft = !imageAvailable();
      if (mode === "final" && useDraft) throw new ProviderError("No image provider configured", "image");
      const refs: string[] = [];
      const refNames: string[] = [];
      if (!useDraft) {
        for (const c of cast) {
          const sheet = await ensureCharacterSheet(c, p.styleId);
          if (sheet) {
            refs.push(sheet);
            refNames.push(c.name);
          }
        }
      }
      const hasStyleRef = !!styleFrame && fs.existsSync(styleFrame) && !useDraft;
      if (hasStyleRef) refs.push(styleFrame!);
      const prompt = keyframePrompt(scene, style, cast, refNames, hasStyleRef);
      const attempts = (scene.keyframe.attempts ?? 0) + 1;
      await setSceneAsset(projectId, sceneId, "keyframe", { status: "running", startedAt: now(), prompt, attempts, message: useDraft ? "Drawing storyboard card" : "Painting keyframe" });
      const dest = path.join(projectDir(projectId), "scenes", `${String(idx + 1).padStart(2, "0")}-${sceneId}-key-${attempts}.png`);
      fs.mkdirSync(path.dirname(dest), { recursive: true });
      const res = await generateImage(
        { prompt: useDraft ? `${scene.visual} ${scene.characterActions}` : prompt, refs, aspect: "9:16", dest, draftTitle: `Scene ${idx + 1}` },
        { forceDraft: useDraft },
      );
      await setSceneAsset(projectId, sceneId, "keyframe", {
        status: "done",
        path: relData(res.path),
        provider: res.provider,
        model: res.model,
        draft: res.draft,
        finishedAt: now(),
        message: undefined,
        error: undefined,
      });
    });
  } catch (e) {
    await setSceneAsset(projectId, sceneId, "keyframe", { status: "failed", error: errMsg(e), message: undefined });
    await log(projectId, "error", `Scene ${idx + 1} keyframe failed: ${errMsg(e)}`);
    throw e;
  }
}

export async function generateClip(projectId: string, sceneId: string, mode: Mode): Promise<void> {
  const p = mustGetProject(projectId);
  const scene = sceneOf(p, sceneId);
  const idx = p.script!.scenes.indexOf(scene);
  if (scene.keyframe.status !== "done" || !scene.keyframe.path) throw new Error(`Scene ${idx + 1} needs a keyframe first`);
  const style = styleById(p.styleId);
  const next = p.script!.scenes[idx + 1];
  const overlap = next ? transitionFor(next.transitionIn).dur : 0;
  const need = scene.timing ? scene.timing.end - scene.timing.start + overlap : scene.estDuration + overlap;
  const resume = scene.clip.requestId && scene.clip.requestEndpoint && mode === "final" ? { requestId: scene.clip.requestId, endpoint: scene.clip.requestEndpoint } : undefined;
  await setSceneAsset(projectId, sceneId, "clip", { status: "queued", error: undefined, message: "Waiting for an animation slot" });
  try {
    await videoLimit(async () => {
      const prompt = motionPrompt(scene, style);
      const attempts = (scene.clip.attempts ?? 0) + 1;
      await setSceneAsset(projectId, sceneId, "clip", { status: "running", startedAt: now(), prompt, attempts, message: mode === "animatic" ? "Building animatic shot" : "Submitting to video model" });
      const dest = path.join(projectDir(projectId), "scenes", `${String(idx + 1).padStart(2, "0")}-${sceneId}-clip-${attempts}.mp4`);
      const res = await animate({
        image: dataPath(scene.keyframe.path!),
        prompt,
        negative: style.negative,
        duration: Math.ceil(need * 10) / 10,
        dest,
        mode,
        resume,
        cameraHint: scene.camera,
        onQueued: (requestId, endpoint) => setSceneAsset(projectId, sceneId, "clip", { requestId, requestEndpoint: endpoint }),
        onProgress: (msg) => void setSceneAsset(projectId, sceneId, "clip", { message: msg }),
      });
      await setSceneAsset(projectId, sceneId, "clip", {
        status: "done",
        path: relData(res.path),
        provider: res.provider,
        model: res.model,
        draft: res.draft,
        finishedAt: now(),
        message: undefined,
        error: undefined,
        requestId: undefined,
        requestEndpoint: undefined,
      });
    });
  } catch (e) {
    await setSceneAsset(projectId, sceneId, "clip", { status: "failed", error: errMsg(e), message: undefined });
    await log(projectId, "error", `Scene ${idx + 1} animation failed: ${errMsg(e)}`);
    throw e;
  }
}

// ---------------------------------------------------------------- audio

export function findOwnSfx(name: string): string | undefined {
  const dir = path.join(DATA_DIR, "sfx");
  if (!fs.existsSync(dir)) return undefined;
  const files = fs.readdirSync(dir).filter((f) => /\.(mp3|wav|m4a|aac|ogg|flac)$/i.test(f));
  const hit = files.find((f) => f === name) ?? files.find((f) => f.replace(/\.[^.]+$/, "").toLowerCase() === name.toLowerCase());
  return hit ? path.join(dir, hit) : undefined;
}

async function generateSceneSfx(projectId: string, sceneId: string): Promise<void> {
  const p = mustGetProject(projectId);
  const scene = sceneOf(p, sceneId);
  // "none" = silence, even on transitions that would otherwise get a whoosh
  const cue = scene.sfx.trim().toLowerCase() === "none" ? "" : scene.sfx.trim() || (["whip", "slide", "zoom", "wipe"].includes(scene.transitionIn) ? "quick cartoon whoosh transition" : "");
  // "file:<name>" plays your own sound from data/sfx (any audio extension) instead of generating one.
  const own = /^file:\s*(.+)$/i.exec(cue);
  if (own) {
    const file = findOwnSfx(own[1].trim());
    if (file) await setSceneAsset(projectId, sceneId, "sfxAudio", { status: "done", path: relData(file), prompt: cue, provider: "file" });
    else {
      await setSceneAsset(projectId, sceneId, "sfxAudio", { status: "failed", error: `No sound named "${own[1].trim()}" in data/sfx` });
      await log(projectId, "warn", `Sound effect ${cue}: no matching file in data/sfx`);
    }
    return;
  }
  if (!cue || getSettings().audio.sfx === "none") {
    await setSceneAsset(projectId, sceneId, "sfxAudio", { status: "idle" }, true);
    return;
  }
  const cacheFile = path.join(DATA_DIR, "cache", `sfx-${hashString(cue)}.mp3`);
  try {
    if (!fs.existsSync(cacheFile)) {
      await setSceneAsset(projectId, sceneId, "sfxAudio", { status: "running", prompt: cue });
      await soundEffect(`${cue}, cartoon sound effect, clean, no music`, 1.4, cacheFile);
    }
    await setSceneAsset(projectId, sceneId, "sfxAudio", { status: "done", path: relData(cacheFile), prompt: cue, provider: "elevenlabs" });
  } catch (e) {
    // SFX are a nice-to-have: log and carry on.
    await setSceneAsset(projectId, sceneId, "sfxAudio", { status: "failed", error: errMsg(e) });
    await log(projectId, "warn", `Sound effect "${cue}" failed: ${errMsg(e)}`);
  }
}

async function generateMusic(projectId: string): Promise<void> {
  const p = mustGetProject(projectId);
  const s = getSettings();
  const total = p.script!.scenes[p.script!.scenes.length - 1]?.timing?.end ?? p.duration;
  if (s.audio.music === "none") {
    await updateProject(projectId, (x) => void (x.music = { status: "idle" }));
    return;
  }
  if (s.audio.music === "library") {
    const dir = path.join(DATA_DIR, "music");
    const files = fs.readdirSync(dir).filter((f) => /\.(mp3|wav|m4a|aac|ogg)$/i.test(f));
    if (!files.length) {
      await log(projectId, "warn", "Music library is empty (data/music). Rendering without music.");
      await updateProject(projectId, (x) => void (x.music = { status: "idle" }));
      return;
    }
    const pick = files[Math.floor(Math.random() * files.length)];
    await updateProject(projectId, (x) => void (x.music = { status: "done", path: relData(path.join(dir, pick)), provider: "library" }));
    return;
  }
  if (p.music.status === "done" && p.music.path && fs.existsSync(dataPath(p.music.path)) && p.music.prompt === p.script!.musicPrompt) return;
  await updateProject(projectId, (x) => void (x.music = { status: "running", prompt: p.script!.musicPrompt, message: "Composing music" }));
  try {
    const dest = path.join(projectDir(projectId), "music.mp3");
    await music(p.script!.musicPrompt, total + 2, dest);
    await updateProject(projectId, (x) => void (x.music = { status: "done", path: relData(dest), prompt: p.script!.musicPrompt, provider: "elevenlabs" }));
  } catch (e) {
    await updateProject(projectId, (x) => void (x.music = { status: "failed", error: errMsg(e) }));
    await log(projectId, "warn", `Music failed (${errMsg(e)}); the video will render without music.`);
  }
}

// ---------------------------------------------------------------- full production

/**
 * Voice → timings → keyframes (scene 1 first, used as the style frame) → clips → SFX and
 * music → render. Finished, non-draft assets are reused, so re-running only pays for
 * what is missing or failed.
 */
export async function produce(projectId: string, mode: Mode, opts: { render?: boolean } = {}): Promise<void> {
  if (mustGetProject(projectId).engine === "blender") return produce3d(projectId, opts);
  const problems = preflight(mode);
  if (problems.length) throw Object.assign(new Error(problems.join(" ")), { status: 400 });
  const p0 = mustGetProject(projectId);
  if (!p0.script?.scenes.length) throw Object.assign(new Error("Generate and approve a script first."), { status: 400 });
  if (!p0.approved) throw Object.assign(new Error("Approve the script before generating."), { status: 400 });

  await withBusy(projectId, mode === "final" ? "Producing animated video" : "Producing animatic", async () => {
    await updateProject(projectId, (x) => {
      x.status = "generating";
      x.lastMode = mode;
    });
    try {
      await log(projectId, "info", `Production started (${mode}).`);
      await generateVoice(projectId);

      const p = mustGetProject(projectId);
      const scenes = p.script!.scenes;
      const needsKey = (s: Scene) => s.keyframe.status !== "done" || !s.keyframe.path || (mode === "final" && s.keyframe.draft);
      const needsClip = (s: Scene) => s.clip.status !== "done" || !s.clip.path || (mode === "final" && s.clip.draft);

      // Style frame: scene 1 is painted first and used as a reference for every other scene.
      if (needsKey(scenes[0])) await generateKeyframe(projectId, scenes[0].id, mode);
      const styleFrame = (() => {
        const s0 = mustGetProject(projectId).script!.scenes[0];
        return s0.keyframe.path && !s0.keyframe.draft ? dataPath(s0.keyframe.path) : undefined;
      })();

      const failures: string[] = [];
      const musicJob = generateMusic(projectId);
      await Promise.all(
        scenes.map(async (s, i) => {
          try {
            if (i > 0 && needsKey(mustGetProject(projectId).script!.scenes[i])) await generateKeyframe(projectId, s.id, mode, styleFrame);
            const fresh = mustGetProject(projectId).script!.scenes[i];
            if (needsClip(fresh)) await generateClip(projectId, s.id, mode);
            await generateSceneSfx(projectId, s.id);
          } catch (e) {
            failures.push(`Scene ${i + 1}: ${errMsg(e)}`);
          }
        }),
      );
      await musicJob;

      if (failures.length) {
        await updateProject(projectId, (x) => void (x.status = "failed"));
        throw new Error(`${failures.length} scene(s) failed. Fix or retry them from the Scenes tab. ${failures[0]}`);
      }
      await updateProject(projectId, (x) => void (x.status = "ready_to_render"));
      await log(projectId, "info", "All scenes generated.");
    } catch (e) {
      await updateProject(projectId, (x) => void (x.status = "failed"));
      throw e;
    }
  });
  if (opts.render !== false) await render(projectId);
}

export async function render(projectId: string): Promise<void> {
  await withBusy(projectId, "Rendering video", async () => {
    await generateVoice(projectId); // re-applies timings; no cost if unchanged
    await updateProject(projectId, (x) => {
      x.status = "rendering";
      x.render = { ...x.render, status: "running", progress: 0, error: undefined, message: "Preparing" };
    });
    try {
      const p = mustGetProject(projectId);
      for (const s of p.script!.scenes) {
        if (s.sfxAudio.status === "idle" && (s.sfx || s.transitionIn !== "cut")) await generateSceneSfx(projectId, s.id);
      }
      if (p.music.status !== "done" || getSettings().audio.music === "none") await generateMusic(projectId);
      let last = 0;
      const res = await renderProject(mustGetProject(projectId), {
        progress: async (pct, msg) => {
          if (pct - last < 2 && pct < 99) return;
          last = pct;
          await updateProject(projectId, (x) => void (x.render = { ...x.render, progress: Math.round(pct), message: msg }));
        },
      });
      await updateProject(projectId, (x) => {
        x.render = { status: "done", path: res.video, thumbnail: res.thumb, duration: res.duration, containsDraft: res.draft, progress: 100, finishedAt: now() };
        x.status = "rendered";
      });
      await log(projectId, "info", `Rendered ${res.duration.toFixed(1)}s video${res.draft ? " (contains draft-quality shots)" : ""}.`);
    } catch (e) {
      await updateProject(projectId, (x) => {
        x.render = { ...x.render, status: "failed", error: errMsg(e), message: undefined };
        x.status = "failed";
      });
      await log(projectId, "error", `Render failed: ${errMsg(e)}`);
      throw e;
    }
  });
}

/** Regenerate one scene's keyframe and/or clip (used by the per-scene retry buttons). */
export async function regenerateScene(projectId: string, sceneId: string, what: "keyframe" | "clip" | "both", mode: Mode): Promise<void> {
  const problems = preflight(mode);
  if (problems.length) throw Object.assign(new Error(problems.join(" ")), { status: 400 });
  const p = mustGetProject(projectId);
  if (!p.voice.words) await generateVoice(projectId);
  const s0 = p.script!.scenes[0];
  const styleFrame = s0.id !== sceneId && s0.keyframe.path && !s0.keyframe.draft ? dataPath(s0.keyframe.path) : undefined;
  if (what !== "clip") await generateKeyframe(projectId, sceneId, mode, styleFrame);
  if (what !== "keyframe") await generateClip(projectId, sceneId, mode);
  await updateProject(projectId, (x) => {
    const all = x.script!.scenes.every((s) => s.clip.status === "done");
    if (all && x.status !== "rendering") x.status = "ready_to_render";
  });
}

export function estimateCost(p: Project): { images: number; videoSeconds: number; usd: number } {
  const s = getSettings();
  const scenes = p.script?.scenes ?? [];
  const images = scenes.filter((x) => x.keyframe.status !== "done" || x.keyframe.draft).length;
  const videoSeconds = scenes
    .filter((x) => x.clip.status !== "done" || x.clip.draft)
    .reduce((n, x) => n + Math.max(3, Math.ceil((x.timing ? x.timing.end - x.timing.start : x.estDuration) + 0.4)), 0);
  return { images, videoSeconds, usd: Math.round((images * s.pricing.imagePerFrame + videoSeconds * s.pricing.videoPerSecond) * 100) / 100 };
}

// ---------------------------------------------------------------- 3D engine (Blender)

export function preflight3d(): string[] {
  const problems: string[] = [];
  const b = blenderInfo();
  if (!b.path) problems.push(b.error ?? "Blender is not installed.");
  const s = getSettings();
  if (s.tts.provider === "openai" && !s.keys.openai) problems.push("Add an OpenAI key for voices, or switch voices to ElevenLabs.");
  return problems;
}

function ensure3dReady(projectId: string, needApproval: boolean): Project {
  const problems = preflight3d();
  if (problems.length) throw Object.assign(new Error(problems.join(" ")), { status: 400 });
  const p = mustGetProject(projectId);
  if (p.engine !== "blender") throw Object.assign(new Error("This project uses the AI engine."), { status: 400 });
  if (!p.script?.scenes.length) throw Object.assign(new Error("Generate a script first."), { status: 400 });
  if (needApproval && !p.approved) throw Object.assign(new Error("Approve the script and storyboard before rendering."), { status: 400 });
  return p;
}

/** Draft stills (and an editable .blend) of one scene, or every scene, for plan review. */
export async function storyboard3d(projectId: string, sceneId?: string): Promise<void> {
  const p0 = ensure3dReady(projectId, false);
  const targets = p0.script!.scenes.filter((s) => !sceneId || s.id === sceneId);
  const failures: string[] = [];
  for (const s of targets) {
    await updateProject(projectId, (x) => {
      const sc = sceneOf(x, s.id);
      sc.storyboard = { ...sc.storyboard, status: "running", message: "Staging scene in Blender", error: undefined };
    });
    try {
      const p = mustGetProject(projectId);
      const idx = p.script!.scenes.findIndex((x) => x.id === s.id);
      const res = await storyboardScene(p, idx, (pr) => {
        const msg = pr.stage === "render" ? `Drawing frame ${pr.done}/${pr.total}` : `Building ${pr.stage}`;
        void updateProject(projectId, (x) => void (sceneOf(x, s.id).storyboard = { ...sceneOf(x, s.id).storyboard!, message: msg }));
      });
      await updateProject(projectId, (x) => {
        const sc = sceneOf(x, s.id);
        sc.storyboard = { status: "done", stills: res.stills.map(relData), path: relData(res.stills[0]), provider: "blender", finishedAt: now() };
        sc.blend = relData(res.blend);
        sc.keyframe = { status: "done", path: relData(res.stills[1] ?? res.stills[0]), provider: "blender-storyboard" };
      });
    } catch (e) {
      failures.push(`Scene ${p0.script!.scenes.indexOf(s) + 1}: ${errMsg(e)}`);
      await updateProject(projectId, (x) => void (sceneOf(x, s.id).storyboard = { ...sceneOf(x, s.id).storyboard!, status: "failed", error: errMsg(e), message: undefined }));
    }
  }
  if (failures.length) {
    await log(projectId, "error", `Storyboard failed for ${failures.length} scene(s): ${failures[0]}`);
    throw new Error(failures[0]);
  }
  await log(projectId, "info", `Storyboard ready for ${targets.length} scene(s).`);
}

/** Render one scene for real (frames → MP4). Voice first, so lip sync matches the audio. */
export async function renderScene3d(projectId: string, sceneId: string): Promise<void> {
  ensure3dReady(projectId, true);
  await generateVoice(projectId);
  const p = mustGetProject(projectId);
  const quality = p.renderQuality ?? getSettings().blender.quality;
  const idx = p.script!.scenes.findIndex((x) => x.id === sceneId);
  if (idx < 0) throw Object.assign(new Error("Scene not found"), { status: 404 });
  await setSceneAsset(projectId, sceneId, "clip", { status: "running", startedAt: now(), message: "Building scene in Blender", error: undefined, provider: "blender", model: quality });
  try {
    const t0 = Date.now();
    const res = await renderScene(p, idx, quality, (pr) => {
      const msg =
        pr.stage === "render"
          ? `Rendering frame ${pr.done}/${pr.total}${pr.eta != null ? ` · ~${Math.ceil(pr.eta / 60)} min left` : ""}`
          : pr.stage === "saved"
            ? "Saved .blend, rendering"
            : `Building ${pr.stage}`;
      void setSceneAsset(projectId, sceneId, "clip", { message: msg });
    });
    await updateProject(projectId, (x) => {
      const sc = sceneOf(x, sceneId);
      sc.clip = { status: "done", path: relData(res.video), provider: "blender", model: quality, draft: quality === "draft", finishedAt: now() };
      sc.blend = relData(res.blend);
    });
    await log(projectId, "info", `Scene ${idx + 1} rendered in Blender (${quality}, ${((Date.now() - t0) / 60000).toFixed(1)} min).`);
  } catch (e) {
    const cancelled = (e as { cancelled?: boolean }).cancelled;
    await setSceneAsset(projectId, sceneId, "clip", { status: cancelled ? "idle" : "failed", error: cancelled ? undefined : errMsg(e), message: cancelled ? "Cancelled (finished frames are kept)" : undefined });
    if (!cancelled) await log(projectId, "error", `Scene ${idx + 1} render failed: ${errMsg(e)}`);
    throw e;
  }
}

/** Full 3D production: dialogue → every scene rendered in Blender → SFX + music → final edit. */
export async function produce3d(projectId: string, opts: { render?: boolean } = {}): Promise<void> {
  ensure3dReady(projectId, true);
  await withBusy(projectId, "Rendering 3D scenes in Blender", async () => {
    await updateProject(projectId, (x) => void (x.status = "generating"));
    try {
      await generateVoice(projectId);
      const musicJob = generateMusic(projectId);
      const p = mustGetProject(projectId);
      const quality = p.renderQuality ?? getSettings().blender.quality;
      const failures: string[] = [];
      for (const [i, s] of p.script!.scenes.entries()) {
        const fresh = mustGetProject(projectId).script!.scenes[i];
        const reusable = fresh.clip.status === "done" && fresh.clip.path && fresh.clip.model === quality && fs.existsSync(dataPath(fresh.clip.path));
        try {
          if (!reusable) await renderScene3d(projectId, s.id);
          await generateSceneSfx(projectId, s.id);
        } catch (e) {
          if ((e as { cancelled?: boolean }).cancelled) throw e;
          failures.push(`Scene ${i + 1}: ${errMsg(e)}`);
        }
      }
      await musicJob;
      if (failures.length) throw new Error(`${failures.length} scene(s) failed. ${failures[0]}`);
      await updateProject(projectId, (x) => void (x.status = "ready_to_render"));
    } catch (e) {
      await updateProject(projectId, (x) => void (x.status = "failed"));
      throw e;
    }
  });
  if (opts.render !== false) await render(projectId);
}

export function cancel3d(projectId: string): number {
  return cancelBlender(projectId);
}

export { getProject };
