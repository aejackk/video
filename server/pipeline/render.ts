import fs from "node:fs";
import path from "node:path";
import type { CameraFx, Project, Scene, TransitionType } from "../../shared/types.js";
import { dataPath, FONTS_DIR, getBrand, getSettings, relData } from "../config.js";
import { projectDir } from "../store.js";
import { probeDuration, run } from "../util.js";
import { buildAss } from "./captions.js";
import { cornerLogo, endCard, popupCard, thumbnail } from "./graphics.js";

const DEFAULT_FPS = 30;
export const END_CARD_SECONDS = 2.4;

const XFADE: Record<TransitionType, { name: string; dur: number }> = {
  cut: { name: "fade", dur: 0.04 },
  whip: { name: "smoothleft", dur: 0.28 },
  zoom: { name: "zoomin", dur: 0.4 },
  slide: { name: "slideleft", dur: 0.35 },
  circle: { name: "circleopen", dur: 0.45 },
  fade: { name: "fade", dur: 0.45 },
  wipe: { name: "wipeleft", dur: 0.35 },
  pixel: { name: "pixelize", dur: 0.4 },
  radial: { name: "radial", dur: 0.45 },
};

export function transitionFor(t: TransitionType) {
  return XFADE[t] ?? XFADE.cut;
}

function cameraFilter(fx: CameraFx, frames: number, FPS: number): string {
  const N = Math.max(frames, 1);
  const center = "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'";
  const zp = (z: string, xy = center) => `zoompan=z='${z}':${xy}:d=1:s=1080x1920:fps=${FPS}`;
  switch (fx) {
    case "push-in":
      return zp(`1+0.09*on/${N}`);
    case "pull-out":
      return zp(`1.12-0.11*on/${N}`);
    case "punch-in":
      return zp(`if(lt(on,${Math.round(N * 0.35)}),1,min(1.2,1+0.2*(on-${Math.round(N * 0.35)})/5))`);
    case "pan-left":
      return zp("1.12", `x='(iw-iw/zoom)*(1-on/${N})':y='ih/2-(ih/zoom/2)'`);
    case "pan-right":
      return zp("1.12", `x='(iw-iw/zoom)*on/${N}':y='ih/2-(ih/zoom/2)'`);
    case "shake":
      return "crop=1020:1814:x='30+22*exp(-2.5*t)*sin(t*47)':y='53+18*exp(-2.5*t)*sin(t*59)',scale=1080:1920";
    default:
      return "";
  }
}

/** Fit a generated clip to an exact length: trim, gentle slow-motion, then hold the last frame. */
async function prepareScene(src: string, length: number, fx: CameraFx, dest: string, FPS: number): Promise<void> {
  const srcLen = await probeDuration(src).catch(() => length);
  const filters: string[] = [];
  if (srcLen < length) {
    const factor = Math.min(1.35, length / srcLen);
    filters.push(`setpts=${factor.toFixed(4)}*PTS`);
    const remaining = length - srcLen * factor;
    if (remaining > 0.01) filters.push(`tpad=stop_mode=clone:stop_duration=${(remaining + 0.1).toFixed(3)}`);
  }
  filters.push(`fps=${FPS}`, "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos", "crop=1080:1920", "setsar=1");
  const cam = cameraFilter(fx, Math.round(length * FPS), FPS);
  if (cam) filters.push(cam);
  filters.push(`trim=duration=${length.toFixed(3)}`, "setpts=PTS-STARTPTS", "format=yuv420p");
  await run("ffmpeg", ["-y", "-i", src, "-an", "-vf", filters.join(","), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-r", String(FPS), dest]);
}

export interface RenderPlan {
  scenes: { scene: Scene; start: number; end: number; clip: string }[];
  total: number;
}

export function planTimeline(p: Project): RenderPlan {
  const scenes = p.script!.scenes;
  const plan = scenes.map((s) => {
    if (!s.timing) throw new Error("Narration timing is missing. Generate the voiceover first.");
    if (s.clip.status !== "done" || !s.clip.path) throw new Error(`Scene ${scenes.indexOf(s) + 1} has no animated clip yet.`);
    return { scene: s, start: s.timing.start, end: s.timing.end, clip: dataPath(s.clip.path) };
  });
  return { scenes: plan, total: plan[plan.length - 1].end };
}

export interface RenderCallbacks {
  progress: (pct: number, msg: string) => void | Promise<void>;
}

export async function renderProject(p: Project, cb: RenderCallbacks): Promise<{ video: string; thumb: string; duration: number; draft: boolean }> {
  const settings = getSettings();
  const brand = getBrand();
  // An unbranded video (script.branded === false) carries no brand end card, pop-ups or corner logo.
  const branded = p.script!.branded !== false;
  const dir = projectDir(p.id);
  const work = path.join(dir, "render");
  fs.mkdirSync(work, { recursive: true });
  const plan = planTimeline(p);
  const n = plan.scenes.length;
  const FPS = p.fps ?? DEFAULT_FPS;

  // 1. Normalise every scene to its exact slot (+ overlap for the following transition).
  for (let i = 0; i < n; i++) {
    const s = plan.scenes[i];
    const nextT = i < n - 1 ? transitionFor(plan.scenes[i + 1].scene.transitionIn).dur : 0;
    // +2 frames: frame rounding can otherwise leave less overlap than the transition needs,
    // and xfade then ends the whole stream at that cut.
    const len = s.end - s.start + nextT + 2 / FPS;
    await cb.progress(5 + (i / n) * 45, `Editing scene ${i + 1}/${n}`);
    await prepareScene(s.clip, len, s.scene.cameraFx, path.join(work, `scene_${i}.mp4`), FPS);
  }

  // 2. Chain the scenes with transitions that start exactly when the next line starts.
  await cb.progress(52, "Adding transitions");
  const body = path.join(work, "body.mp4");
  if (n === 1) {
    fs.copyFileSync(path.join(work, "scene_0.mp4"), body);
  } else {
    const inputs = plan.scenes.flatMap((_, i) => ["-i", path.join(work, `scene_${i}.mp4`)]);
    const parts: string[] = [];
    let prev = "[0:v]";
    for (let i = 1; i < n; i++) {
      const t = transitionFor(plan.scenes[i].scene.transitionIn);
      const out = i === n - 1 ? "[vout]" : `[x${i}]`;
      parts.push(`${prev}[${i}:v]xfade=transition=${t.name}:duration=${t.dur}:offset=${plan.scenes[i].start.toFixed(3)}${out}`);
      prev = out;
    }
    await run("ffmpeg", ["-y", ...inputs, "-filter_complex", parts.join(";"), "-map", "[vout]", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", body]);
  }

  // 3. Graphics, captions and the audio mix.
  await cb.progress(62, "Compositing captions, branding and audio");
  const total = plan.total;
  const ass = path.join(work, "captions.ass");
  fs.writeFileSync(
    ass,
    buildAss({ words: p.voice.words ?? [], scenes: p.script!.scenes, hookText: p.script!.hookText, brand, settings: settings.captions, duration: total, titleCards: brand.showTitleCards || !!p.script!.titleCards, endCardStart: branded && brand.showEndCard ? Math.max(0, total - END_CARD_SECONDS) : undefined }),
  );

  const args: string[] = ["-y", "-i", body];
  let idx = 1;
  const vf: string[] = [];
  const af: string[] = [];
  let v = "[0:v]";

  // Look: lift shadows and mids (highlights stay put) so dark outfits read without washing out the set.
  const lift = Math.max(0, Math.min(2, settings.look?.brighten ?? 0));
  if (lift > 0) {
    const pt = (x: number) => `${x}/${Math.min(0.98, x + 0.08 * lift).toFixed(3)}`;
    vf.push(`${v}curves=all='0/0 ${pt(0.25)} ${pt(0.6)} 1/1',eq=saturation=${(1 + 0.08 * lift).toFixed(3)}[vlook]`);
    v = "[vlook]";
  }

  const voiceIdx = idx++;
  args.push("-i", dataPath(p.voice.path!));

  let musicIdx = -1;
  if (p.music.status === "done" && p.music.path) {
    musicIdx = idx++;
    args.push("-stream_loop", "-1", "-i", dataPath(p.music.path));
  }

  const sfx: { idx: number; at: number; skip: number }[] = [];
  for (const s of plan.scenes) {
    if (s.scene.sfxAudio.status === "done" && s.scene.sfxAudio.path) {
      const file = dataPath(s.scene.sfxAudio.path);
      let at = s.start + 0.12;
      let skip = 0;
      // a riser builds INTO the next cut: it ends just before the scene ends (its head is trimmed if it is longer than the scene)
      if (/riser/i.test(path.basename(file))) {
        const len = await probeDuration(file).catch(() => 0);
        if (len > 0) {
          at = s.end - 0.06 - len;
          if (at < s.start) { skip = s.start - at; at = s.start; }
        }
      }
      sfx.push({ idx: idx++, at, skip });
      args.push("-i", file);
    }
  }

  const endStart = Math.max(0, total - END_CARD_SECONDS);

  if (branded && brand.showCornerLogo) {
    const logo = await cornerLogo(brand, path.join(work, "corner_logo.png"));
    if (logo) {
      const li = idx++;
      args.push("-i", logo);
      vf.push(`[${li}:v]format=rgba,colorchannelmixer=aa=0.9[clogo]`);
      vf.push(`${v}[clogo]overlay=x=44:y=250:enable='between(t,2.4,${(branded && brand.showEndCard ? endStart : total).toFixed(2)})'[vlogo]`);
      v = "[vlogo]";
    }
  }

  const popups = branded && brand.showPopups ? plan.scenes.filter((s) => s.scene.brandMoment === "device-popup") : [];
  if (popups.length) {
    const POP = 2.2;
    const card = await popupCard(brand, path.join(work, "popup"), POP, FPS);
    popups.forEach((s, k) => {
      const st = s.start + 0.35;
      const en = Math.min(s.end - 0.1, st + POP);
      if (en - st < 0.6) return;
      const pi = idx++;
      args.push("-framerate", String(FPS), "-i", card.pattern);
      // The card's own animation runs from st; its shrink-out is cut short if the scene ends first.
      vf.push(`[${pi}:v]format=rgba,setpts=PTS-STARTPTS+${st.toFixed(3)}/TB,fade=t=out:st=${(en - 0.15).toFixed(2)}:d=0.15:alpha=1[pop${k}]`);
      vf.push(`${v}[pop${k}]overlay=x=(W-w)/2:y=400:eof_action=pass:enable='between(t,${st.toFixed(2)},${en.toFixed(2)})'[vp${k}]`);
      v = `[vp${k}]`;
    });
  }

  if (branded && brand.showEndCard) {
    const sub = brand.referralLink ? "Link in bio" : brand.handle ? `@${brand.handle.replace(/^@/, "")}` : "Link in bio";
    const card = await endCard(brand, { cta: brand.endCardText || "Sign up on Litbuy", sub }, path.join(work, "endcard"), END_CARD_SECONDS + 0.2, FPS);
    const ei = idx++;
    args.push("-framerate", String(FPS), "-i", card.pattern);
    vf.push(`${v}drawbox=x=0:y=0:w=iw:h=ih:color=black@0.82:t=fill:enable='gte(t,${endStart.toFixed(2)})'[vdim]`);
    vf.push(`[${ei}:v]format=rgba,setpts=PTS-STARTPTS+${endStart.toFixed(3)}/TB[ecard]`);
    vf.push(`[vdim][ecard]overlay=x=0:y=0:eof_action=repeat:enable='gte(t,${endStart.toFixed(2)})'[vend]`);
    v = "[vend]";
  }

  // Relative to ffmpeg's cwd with forward slashes: a Windows drive colon ("C:") or backslash breaks filter parsing.
  const fontsDir = path.relative(work, FONTS_DIR).split(path.sep).join("/") || ".";
  vf.push(`${v}subtitles=filename=captions.ass:fontsdir='${fontsDir.replace(/'/g, "\\'")}'[vout]`);

  // Audio: narration on top, music ducked under the voice, SFX on scene changes.
  af.push(`[${voiceIdx}:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=${total.toFixed(2)},asplit=2[voice][vkey]`);
  const mixIns = ["[voice]"];
  if (musicIdx >= 0) {
    const vol = settings.audio.musicVolume;
    af.push(
      `[${musicIdx}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration=${total.toFixed(2)},volume=${vol},afade=t=in:d=0.6,afade=t=out:st=${Math.max(0, total - 1.2).toFixed(2)}:d=1.2[mus]`,
    );
    af.push(`[mus][vkey]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=350[duck]`);
    mixIns.push("[duck]");
  } else {
    af.push("[vkey]anullsink");
  }
  sfx.forEach((s, k) => {
    af.push(`[${s.idx}:a]${s.skip > 0 ? `atrim=start=${s.skip.toFixed(3)},asetpts=PTS-STARTPTS,` : ""}aresample=48000,aformat=channel_layouts=stereo,volume=${settings.audio.sfxVolume},adelay=${Math.round(s.at * 1000)}:all=1[sfx${k}]`);
    mixIns.push(`[sfx${k}]`);
  });
  af.push(`${mixIns.join("")}amix=inputs=${mixIns.length}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]`);

  const draft = p.script!.scenes.some((s) => s.clip.draft || s.keyframe.draft);
  const outName = `${slug(p.script!.title)}${draft ? (p.engine === "blender" ? "-draft" : "-animatic") : ""}.mp4`;
  const out = path.join(dir, outName);
  args.push(
    "-filter_complex", [...vf, ...af].join(";"),
    "-map", "[vout]", "-map", "[aout]",
    "-t", total.toFixed(3),
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", String(FPS),
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
    "-movflags", "+faststart",
    out,
  );
  await run("ffmpeg", args, {
    cwd: work,
    onStderr: (line) => {
      const m = /time=(\d+):(\d+):(\d+\.\d+)/.exec(line);
      if (m) {
        const t = +m[1] * 3600 + +m[2] * 60 + +m[3];
        void cb.progress(62 + Math.min(1, t / total) * 34, "Encoding final video");
      }
    },
  });

  await cb.progress(97, "Creating thumbnail");
  const frame = path.join(work, "thumb_frame.png");
  await run("ffmpeg", ["-y", "-ss", Math.min(1.2, total / 3).toFixed(2), "-i", body, "-frames:v", "1", frame]);
  const thumb = await thumbnail(brand, frame, p.script!.thumbnailText || p.script!.hookText, path.join(dir, "thumbnail.jpg"));
  const duration = await probeDuration(out);
  return { video: relData(out), thumb: relData(thumb), duration, draft };
}

export function slug(s: string): string {
  return (
    s
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "")
      .slice(0, 60) || "litbuy-video"
  );
}
