// Runs the Blender engine (engine/run.py) headless: storyboards, character previews, the asset
// library and full scene renders, with progress parsing, timeouts and cancellation.
import { spawn, spawnSync, type ChildProcess } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import sharp from "sharp";
import type { BrandKit, Character, DialogueLine, Project, RenderQuality, Scene } from "../../shared/types.js";
import { DATA_DIR, dataPath, getBrand, getCharacters, getSettings } from "../config.js";
import { characterSpec, ENGINE_DIR, sanitizeStage } from "../engine3d.js";
import { escapeXml } from "../providers/image.js";
import { projectDir } from "../store.js";
import { hashString, limiter, run } from "../util.js";
import { transitionFor } from "./render.js";

// ---------------------------------------------------------------- locate Blender

export interface BlenderInfo {
  path: string | null;
  version?: string;
  error?: string;
}

let infoCache: { at: number; key: string; info: BlenderInfo } | null = null;

export function blenderInfo(force = false): BlenderInfo {
  const configured = getSettings().blender.path || process.env.BLENDER_PATH || "blender";
  if (!force && infoCache && infoCache.key === configured && Date.now() - infoCache.at < 60_000) return infoCache.info;
  let info: BlenderInfo;
  try {
    const r = spawnSync(configured, ["-b", "--factory-startup", "--version"], { encoding: "utf8", timeout: 30_000 });
    if (r.error) throw r.error;
    const m = /Blender\s+(\d+\.\d+(?:\.\d+)?)/.exec(r.stdout ?? "");
    info = m ? { path: configured, version: m[1] } : { path: null, error: `"${configured}" did not report a Blender version` };
  } catch (e) {
    info = { path: null, error: `Blender not found ("${configured}"). Install Blender 4.2+ and set Settings → Blender → path or BLENDER_PATH. ${(e as Error).message}` };
  }
  infoCache = { at: Date.now(), key: configured, info };
  return info;
}

// ---------------------------------------------------------------- runner

export interface BlenderProgress {
  stage: string;
  done: number;
  total: number;
  eta?: number;
}

const running = new Map<string, Set<ChildProcess>>();
let jobLimit = limiter(Math.max(1, getSettings().blender.concurrency));
export function resetBlenderLimiter(): void {
  jobLimit = limiter(Math.max(1, getSettings().blender.concurrency));
}

/** Kill every Blender process started for this owner (a project id or "characters"). */
export function cancelBlender(owner: string): number {
  const set = running.get(owner);
  if (!set) return 0;
  for (const c of set) c.kill("SIGTERM");
  return set.size;
}

export function runBlender(owner: string, job: Record<string, unknown>, jobFile: string, onProgress?: (p: BlenderProgress) => void): Promise<void> {
  const info = blenderInfo();
  if (!info.path) return Promise.reject(new Error(info.error));
  const timeoutMs = Math.max(1, getSettings().blender.timeoutMinutes) * 60_000;
  fs.mkdirSync(path.dirname(jobFile), { recursive: true });
  fs.writeFileSync(jobFile, JSON.stringify(job, null, 1));
  return jobLimit(
    () =>
      new Promise<void>((resolve, reject) => {
        const child = spawn(info.path!, ["-b", "--factory-startup", "-noaudio", "--python", path.join(ENGINE_DIR, "run.py"), "--", jobFile], {
          stdio: ["ignore", "pipe", "pipe"],
        });
        if (!running.has(owner)) running.set(owner, new Set());
        running.get(owner)!.add(child);
        let tail: string[] = [];
        let errMsg = "";
        let buf = "";
        const onData = (d: Buffer) => {
          buf += d.toString();
          let i: number;
          while ((i = buf.indexOf("\n")) >= 0) {
            const line = buf.slice(0, i).trim();
            buf = buf.slice(i + 1);
            if (line.startsWith("@@PROGRESS ")) {
              try {
                onProgress?.(JSON.parse(line.slice(11)));
              } catch {
                /* ignore malformed */
              }
            } else if (line.startsWith("@@ERROR ")) {
              try {
                errMsg = JSON.parse(line.slice(8)).message;
              } catch {
                errMsg = line.slice(8);
              }
            } else if (line && !/EGL|MESA|libEGL|Fra:|Read blend|Saved "/.test(line)) {
              tail.push(line);
              if (tail.length > 30) tail = tail.slice(-30);
            }
          }
        };
        child.stdout.on("data", onData);
        child.stderr.on("data", onData);
        const timer = setTimeout(() => {
          errMsg = `Blender timed out after ${Math.round(timeoutMs / 60000)} min (Settings → Blender → timeout).`;
          child.kill("SIGKILL");
        }, timeoutMs);
        child.on("error", (e) => {
          clearTimeout(timer);
          running.get(owner)?.delete(child);
          reject(e);
        });
        child.on("close", (code, signal) => {
          clearTimeout(timer);
          running.get(owner)?.delete(child);
          if (code === 0) return resolve();
          if (signal === "SIGTERM" && !errMsg) return reject(Object.assign(new Error("Cancelled"), { cancelled: true }));
          reject(new Error(errMsg || `Blender exited with ${code ?? signal}: ${tail.slice(-8).join(" | ")}`));
        });
      }),
  );
}

// ---------------------------------------------------------------- brand assets for the sets

/** The official logo as a PNG (scaled proportionally only), for signs and shopping bags. */
async function logoPng(brand: BrandKit): Promise<string | undefined> {
  if (!brand.logoPath) return undefined;
  const src = dataPath(brand.logoPath);
  if (!fs.existsSync(src)) return undefined;
  const st = fs.statSync(src);
  const dest = path.join(DATA_DIR, "cache", `logo-${hashString(src + st.mtimeMs)}.png`);
  if (!fs.existsSync(dest)) {
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    await sharp(src, { density: 300 }).resize(1200, 1200, { fit: "inside", withoutEnlargement: false }).png().toFile(dest);
  }
  return dest;
}

/**
 * A prop's wordmark, as dark ink (for white tags) and light ink (for black signs and labels) on
 * transparent PNGs. Uses data/brand/logos/<slug>-dark.png / -light.png when present (logo files the
 * user supplied, used as-is), else sets the text in a plain bold face.
 */
export async function labelImages(label: string): Promise<{ dark: string; light: string }> {
  const slug = label.toLowerCase().trim().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  const dir = path.join(DATA_DIR, "brand", "logos");
  const own = { dark: path.join(dir, `${slug}-dark.png`), light: path.join(dir, `${slug}-light.png`) };
  if (fs.existsSync(own.dark) && fs.existsSync(own.light)) return own;
  const out = { dark: "", light: "" };
  for (const ink of ["dark", "light"] as const) {
    const dest = path.join(DATA_DIR, "cache", `label-${hashString(label + ink + "w2")}.png`);
    if (!fs.existsSync(dest)) {
      fs.mkdirSync(path.dirname(dest), { recursive: true });
      const w = Math.max(400, label.length * 100);
      const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="160"><text x="50%" y="112" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-weight="700" font-size="110" letter-spacing="6" fill="${ink === "dark" ? "#0c0c0c" : "#fafafa"}">${escapeXml(label.toUpperCase())}</text></svg>`;
      await sharp(Buffer.from(svg)).trim({ threshold: 1 }).png().toFile(dest);
    }
    out[ink] = dest;
  }
  return out;
}

const SCREENS = { phone: [660, 1380], laptop: [1100, 700], monitor: [1060, 620], tv: [1060, 600] } as const;

/**
 * Device screens: with "brand", a clean app-style card with the official logo composited (never
 * redrawn) above abstract product tiles. No invented UI text, prices or offers.
 */
async function screenImages(brand: BrandKit, mode: "brand" | "neutral"): Promise<Record<string, string>> {
  const logo = mode === "brand" ? await logoPng(brand) : undefined;
  const key = hashString(JSON.stringify([mode, brand.colors, logo ?? ""]));
  const dir = path.join(DATA_DIR, "cache", `screens-${key}`);
  fs.mkdirSync(dir, { recursive: true });
  const out: Record<string, string> = {};
  for (const [name, [W, H]] of Object.entries(SCREENS)) {
    const dest = path.join(dir, `${name}.png`);
    out[name] = dest;
    if (fs.existsSync(dest)) continue;
    const portrait = H > W;
    const head = Math.round(H * (portrait ? 0.24 : 0.3));
    const cols = portrait ? 2 : 4;
    const rows = portrait ? 3 : 2;
    const pad = Math.round(W * 0.05);
    const tw = (W - pad * (cols + 1)) / cols;
    const th = (H - head - pad * (rows + 1)) / rows;
    const tones = ["#F6D7C3", "#D9E4F5", "#E7F0D8", "#F7E8B5", "#EAD9F2", "#D8F0EC"];
    let tiles = "";
    for (let r = 0; r < rows; r++)
      for (let c = 0; c < cols; c++) {
        const x = pad + c * (tw + pad);
        const y = head + pad + r * (th + pad);
        const t = tones[(r * cols + c) % tones.length];
        tiles += `<rect x="${x}" y="${y}" width="${tw}" height="${th}" rx="${Math.round(tw * 0.08)}" fill="${t}"/>`;
        tiles += `<ellipse cx="${x + tw / 2}" cy="${y + th * 0.48}" rx="${tw * 0.28}" ry="${th * 0.2}" fill="#ffffff" fill-opacity="0.75"/>`;
        tiles += `<rect x="${x + tw * 0.15}" y="${y + th * 0.8}" width="${tw * 0.5}" height="${th * 0.06}" rx="${th * 0.03}" fill="#000" fill-opacity="0.12"/>`;
      }
    const bg = mode === "brand" ? brand.colors.primary : "#2B3550";
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">
      <rect width="${W}" height="${H}" fill="#FBFAF7"/>
      <rect width="${W}" height="${head}" fill="${escapeXml(bg)}"/>
      ${tiles}</svg>`;
    let img = sharp(Buffer.from(svg));
    if (logo) {
      // White pill behind the logo so any logo colour stays legible on the brand header.
      const lw = Math.round(W * 0.6);
      const lh = Math.round(head * 0.5);
      const buf = await sharp(logo).resize(lw, lh, { fit: "inside" }).png().toBuffer();
      const meta = await sharp(buf).metadata();
      const pw = (meta.width ?? lw) + Math.round(head * 0.3);
      const ph = (meta.height ?? lh) + Math.round(head * 0.2);
      const pill = await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${pw}" height="${ph}"><rect width="${pw}" height="${ph}" rx="${ph / 2}" fill="#fff"/></svg>`)).png().toBuffer();
      img = img.composite([
        { input: pill, left: Math.round((W - pw) / 2), top: Math.round((head - ph) / 2) },
        { input: buf, left: Math.round((W - (meta.width ?? lw)) / 2), top: Math.round((head - (meta.height ?? lh)) / 2) },
      ]);
    }
    await img.png().toFile(dest);
  }
  return out;
}

// ---------------------------------------------------------------- jobs

const PRESET: Record<RenderQuality, string> = { draft: "draft", standard: "standard", final: "final", cycles: "cycles" };

function seedOf(s: string): number {
  // FNV-1a: deterministic per scene id, always a finite integer.
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 0x01000193) >>> 0;
  return h % 100000;
}

/** Scene length on the render timeline: its slot plus the overlap the next transition needs. */
export function sceneSpan(p: Project, i: number): { start: number; duration: number; timed: boolean } {
  const scenes = p.script!.scenes;
  const s = scenes[i];
  if (s.timing) {
    const nextT = i < scenes.length - 1 ? transitionFor(scenes[i + 1].transitionIn).dur : 0;
    return { start: s.timing.start, duration: Math.max(0.8, s.timing.end - s.timing.start + nextT), timed: true };
  }
  return { start: 0, duration: Math.max(2, s.estDuration || 3), timed: false };
}

/** Lines in scene time. Without recorded audio, lines are spread evenly with estimated lip timing. */
function sceneLines(sc: Scene, start: number, duration: number, timed: boolean) {
  const lines = (sc.lines ?? []).filter((l) => l.speaker !== "narrator");
  if (timed && (sc.lines ?? []).every((l) => l.start != null)) {
    return lines.map((l) => ({
      speaker: l.speaker,
      text: l.text,
      emotion: l.emotion,
      start: l.start! - start,
      end: l.end! - start,
      chars: l.chars,
      starts: l.starts?.map((x) => x - start),
      ends: l.ends?.map((x) => x - start),
    }));
  }
  const all = sc.lines ?? [];
  const totalChars = all.reduce((n, l) => n + l.text.length, 0) || 1;
  let t = 0.15;
  const avail = duration - 0.4;
  const out: ReturnType<typeof estLine>[] = [];
  for (const l of all) {
    const len = (l.text.length / totalChars) * avail;
    if (l.speaker !== "narrator") out.push(estLine(l, t, len * 0.92));
    t += len;
  }
  return out;
}

function estLine(l: DialogueLine, start: number, len: number) {
  const chars = [...l.text];
  const dt = len / Math.max(1, chars.length);
  return {
    speaker: l.speaker,
    text: l.text,
    emotion: l.emotion,
    start,
    end: start + len,
    chars,
    starts: chars.map((_, k) => start + k * dt),
    ends: chars.map((_, k) => start + (k + 1) * dt),
  };
}

export async function buildSceneJob(p: Project, sceneIdx: number, opts: { mode: "scene" | "storyboard"; quality: RenderQuality; output: Record<string, unknown> }) {
  const brand = getBrand();
  const settings = getSettings();
  const sc = p.script!.scenes[sceneIdx];
  const cast = getCharacters();
  const { stage } = sanitizeStage(sc.stage, sc.stage?.actors.map((a) => a.id) ?? sc.characters, "bedroom");
  const span = sceneSpan(p, sceneIdx);
  const dur = span.duration;
  const castSpecs: Record<string, unknown> = {};
  for (const a of stage.actors) {
    // per-video wardrobe; image names (chest graphic, all-over prints) resolve to data/brand/logos/<name>.png
    const w = { ...(p.script!.wardrobe?.[a.id] ?? {}) };
    for (const k of ["topGraphic", "topPrint", "bottomPrint", "bottomPhoto"]) {
      if (typeof w[k] !== "string") continue;
      const g = path.join(DATA_DIR, "brand", "logos", `${w[k]}.png`);
      if (fs.existsSync(g)) w[k] = g;
      else delete w[k];
    }
    castSpecs[a.id] = { ...characterSpec(cast.find((c) => c.id === a.id)), ...w };
  }
  // An unbranded video (script.branded === false) shows no brand logo on sets or screens.
  const branded = p.script!.branded !== false;
  const logo = branded ? await logoPng(brand) : undefined;
  const screens = await screenImages(brand, branded ? (stage.screen ?? "brand") : "neutral");
  const labels = new Map<string, { dark: string; light: string }>();
  for (const pr of stage.props) if (pr.label?.trim() && !labels.has(pr.label)) labels.set(pr.label, await labelImages(pr.label));
  const sign = stage.signage ? await labelImages(stage.signage) : undefined;
  const fps = p.fps ?? 30;
  return {
    mode: opts.mode,
    preset: PRESET[opts.quality],
    width: 1080,
    height: 1920,
    fps,
    duration: +dur.toFixed(3),
    seed: seedOf(sc.id),
    set: { id: stage.set, timeOfDay: stage.timeOfDay, logo, screens, ...(sign ? { sign_dark: sign.dark, sign_light: sign.light } : {}), ...(stage.dressing ? { rack: stage.dressing } : {}) },
    cast: castSpecs,
    actors: stage.actors.map((a) => ({ id: a.id, mark: a.mark, emotion: a.emotion, holding: a.holding })),
    props: stage.props.map((pr) => {
      const lb = pr.label?.trim() ? labels.get(pr.label) : undefined;
      return { id: pr.id, type: pr.type, at: pr.at, hidden_until: pr.appearAt != null ? pr.appearAt * dur : undefined, opts: lb ? { label_dark: lb.dark, label_light: lb.light } : undefined };
    }),
    beats: stage.beats.map((b) => ({ actor: b.actor, action: b.action, start: b.t0 * dur, end: b.t1 * dur, target: b.target, prop: b.prop, emotion: b.emotion })),
    lines: sceneLines(sc, span.start, dur, span.timed),
    camera: stage.camera,
    frame_step: opts.mode === "scene" && settings.blender.onTwos ? 2 : 1,
    anim_step: settings.blender.onTwos ? 2 : 1,
    output: opts.output,
  };
}

// ---------------------------------------------------------------- storyboard / scene render

export function sceneDir(projectId: string, sceneId: string): string {
  return path.join(projectDir(projectId), "blender", sceneId);
}

export async function storyboardScene(p: Project, sceneIdx: number, onProgress?: (pr: BlenderProgress) => void): Promise<{ stills: string[]; blend: string }> {
  const sc = p.script!.scenes[sceneIdx];
  const dir = sceneDir(p.id, sc.id);
  fs.mkdirSync(dir, { recursive: true });
  const stamp = Date.now().toString(36);
  const span = sceneSpan(p, sceneIdx);
  const stills = [0.12, 0.5, 0.88].map((f, k) => ({ time: +(f * span.duration).toFixed(2), path: path.join(dir, `board_${stamp}_${k}.png`) }));
  const blend = path.join(dir, "scene.blend");
  const job = await buildSceneJob(p, sceneIdx, { mode: "storyboard", quality: "draft", output: { stills, blend } });
  for (const f of fs.readdirSync(dir)) if (f.startsWith("board_")) fs.rmSync(path.join(dir, f), { force: true });
  await runBlender(p.id, job, path.join(dir, "storyboard.json"), onProgress);
  return { stills: stills.map((s) => s.path), blend };
}

/**
 * Render a scene to an MP4 (1080x1920). Frames are written one by one and kept, so a cancelled
 * or crashed render resumes where it stopped; they are discarded only when the scene changes.
 */
export async function renderScene(p: Project, sceneIdx: number, quality: RenderQuality, onProgress?: (pr: BlenderProgress) => void): Promise<{ video: string; blend: string; seconds: number }> {
  const sc = p.script!.scenes[sceneIdx];
  const dir = sceneDir(p.id, sc.id);
  const frames = path.join(dir, `frames_${quality}`);
  const blend = path.join(dir, "scene.blend");
  const job = await buildSceneJob(p, sceneIdx, { mode: "scene", quality, output: { blend, frames } });
  const key = hashString(JSON.stringify({ ...job, output: null }));
  const stampFile = path.join(frames, "job.hash");
  if (fs.existsSync(frames) && (!fs.existsSync(stampFile) || fs.readFileSync(stampFile, "utf8") !== key)) fs.rmSync(frames, { recursive: true, force: true });
  fs.mkdirSync(frames, { recursive: true });
  fs.writeFileSync(stampFile, key);
  const t0 = Date.now();
  await runBlender(p.id, job, path.join(dir, "scene.json"), onProgress);
  const video = path.join(dir, `scene_${quality}.mp4`);
  const step = job.frame_step;
  const fps = job.fps;
  // A concat list instead of a glob pattern: Windows ffmpeg builds have no glob support, and
  // frames rendered on twos are numbered with gaps, which a %05d sequence would stop at.
  const pngs = fs.readdirSync(frames).filter((f) => /^frame_\d+\.png$/.test(f)).sort();
  if (!pngs.length) throw new Error(`No frames were rendered in ${frames}`);
  const list = path.join(frames, "frames.ffconcat");
  const dur = (step / fps).toFixed(6);
  fs.writeFileSync(list, ["ffconcat version 1.0", ...pngs.flatMap((f) => [`file '${f}'`, `duration ${dur}`]), `file '${pngs[pngs.length - 1]}'`].join("\n") + "\n");
  await run("ffmpeg", [
    "-y",
    "-f", "concat", "-safe", "0", "-i", list,
    "-vf", `fps=${fps},scale=1080:1920:flags=lanczos,format=yuv420p`,
    "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-r", String(fps),
    video,
  ]);
  return { video, blend, seconds: (Date.now() - t0) / 1000 };
}

// ---------------------------------------------------------------- characters & asset library

export function specHash(c: Character): string {
  return hashString(JSON.stringify(characterSpec(c)));
}

export async function renderCharacterPreview(c: Character, onProgress?: (pr: BlenderProgress) => void): Promise<{ front: string; threeQuarter: string; blend: string; hash: string }> {
  const dir = path.join(DATA_DIR, "characters", c.id);
  fs.mkdirSync(dir, { recursive: true });
  const hash = specHash(c);
  const front = path.join(dir, `preview_${hash}_front.png`);
  const threeQuarter = path.join(dir, `preview_${hash}_34.png`);
  const blend = path.join(dir, `${c.id}.blend`);
  const brand = getBrand();
  const job = {
    mode: "character_preview",
    preset: "standard",
    width: 720,
    height: 1280,
    fps: 30,
    id: c.id,
    spec: characterSpec(c),
    backdrop: brand.colors.accent || "#F2B58A",
    emotion: "happy",
    output: { front, three_quarter: threeQuarter, blend },
  };
  for (const f of fs.readdirSync(dir)) if (f.startsWith("preview_") && !f.includes(hash)) fs.rmSync(path.join(dir, f), { force: true });
  await runBlender("characters", job, path.join(dir, "preview.json"), onProgress);
  return { front, threeQuarter, blend, hash };
}

/** One .blend with every character (and the prop kit) marked as assets, for Blender's Asset Browser. */
export async function buildAssetLibrary(onProgress?: (pr: BlenderProgress) => void): Promise<string> {
  const dir = path.join(DATA_DIR, "library");
  fs.mkdirSync(dir, { recursive: true });
  const dest = path.join(dir, "litbuy_toon_assets.blend");
  const chars = getCharacters();
  const job = {
    mode: "library",
    preset: "draft",
    width: 1080,
    height: 1920,
    fps: 30,
    cast: Object.fromEntries(chars.map((c) => [c.id, characterSpec(c)])),
    logo: await logoPng(getBrand()),
    output: dest,
  };
  await runBlender("library", job, path.join(dir, "library.json"), onProgress);
  return dest;
}
