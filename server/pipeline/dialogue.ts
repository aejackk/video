// Multi-voice dialogue for the 3D engine: every line is recorded with its speaker's own voice,
// laid out on one timeline, and mixed into a single voice track. Character timings drive lip
// sync in Blender; word timings drive captions.
import fs from "node:fs";
import path from "node:path";
import type { DialogueLine, NarratorConfig, Project, WordTiming } from "../../shared/types.js";
import { getCharacters, getSettings, relData } from "../config.js";
import { synthesize, type TtsResult } from "../providers/audio.js";
import { projectDir } from "../store.js";
import { hashString, limiter, probeDuration, run } from "../util.js";
import { alignWords, joinNarration } from "./timing.js";

export const GAP_IN_SCENE = 0.22;
export const GAP_BETWEEN_SCENES = 0.4;
export const LEAD_IN = 0.1;

export function voiceFor(p: Project, speaker: string): NarratorConfig {
  if (speaker === "narrator") return p.narrator;
  const c = getCharacters().find((x) => x.id === speaker);
  return c?.voice ?? p.narrator;
}

function lineHash(text: string, v: NarratorConfig): string {
  const s = getSettings();
  return hashString(JSON.stringify([text, v.provider, v.voiceId, v.speed, v.stability, v.style, v.pitch ?? 0, v.shiftFormants ?? false, s.tts.elevenModel, s.tts.openaiModel]));
}

export function dialogueHash(p: Project): string {
  const parts = (p.script?.scenes ?? []).map((sc) => (sc.lines ?? []).map((l) => lineHash(l.text, voiceFor(p, l.speaker))));
  return hashString(JSON.stringify(parts));
}

export interface Recorded {
  tts: Pick<TtsResult, "path" | "duration" | "alignment">;
}

/**
 * Pure layout: place recorded lines back to back (gaps within and between scenes) and return
 * absolute line timings, lip-sync character timings and caption words.
 */
export function layoutDialogue(
  scenes: { lines: DialogueLine[] }[],
  rec: Recorded[][],
): { lines: DialogueLine[][]; words: WordTiming[]; duration: number } {
  let t = LEAD_IN;
  const words: WordTiming[] = [];
  const out: DialogueLine[][] = [];
  scenes.forEach((sc, i) => {
    const placed: DialogueLine[] = [];
    sc.lines.forEach((ln, j) => {
      const r = rec[i][j].tts;
      const a = r.alignment;
      const speechEnd = a.ends.length ? Math.max(...a.ends) : r.duration;
      const speechStart = a.starts.length ? Math.min(...a.starts) : 0;
      // Trim the TTS lead-in so lines butt up naturally.
      const offset = t - speechStart;
      const narr = joinNarration([ln.text]);
      for (const w of alignWords(narr, a)) words.push({ ...w, start: w.start + offset, end: w.end + offset, scene: i });
      placed.push({
        ...ln,
        start: +(t).toFixed(3),
        end: +(speechEnd + offset).toFixed(3),
        audio: r.path,
        clipAt: +offset.toFixed(3),
        chars: a.characters,
        starts: a.starts.map((x) => +(x + offset).toFixed(3)),
        ends: a.ends.map((x) => +(x + offset).toFixed(3)),
      });
      t = speechEnd + offset + (j < sc.lines.length - 1 ? GAP_IN_SCENE : GAP_BETWEEN_SCENES);
    });
    if (!sc.lines.length) t += 1.2; // silent scene: give it a beat
    out.push(placed);
  });
  return { lines: out, words, duration: t };
}

const ttsLimit = limiter(3);

/** Record every line (cached per line+voice) and mix the voice track. */
export async function recordDialogue(p: Project, onLine?: (done: number, total: number) => void) {
  const dir = path.join(projectDir(p.id), "lines");
  fs.mkdirSync(dir, { recursive: true });
  const scenes = p.script!.scenes.map((s) => ({ lines: s.lines ?? [] }));
  const total = scenes.reduce((n, s) => n + s.lines.length, 0);
  if (!total) throw new Error("The script has no dialogue lines.");
  let done = 0;
  const rec: Recorded[][] = await Promise.all(
    scenes.map((sc) =>
      Promise.all(
        sc.lines.map((ln) =>
          ttsLimit(async () => {
            const v = voiceFor(p, ln.speaker);
            const h = lineHash(ln.text, v);
            const dest = path.join(dir, `${h}.mp3`);
            const meta = `${dest}.json`;
            let r: Recorded;
            if (fs.existsSync(dest) && fs.existsSync(meta)) {
              const m = JSON.parse(fs.readFileSync(meta, "utf8"));
              r = { tts: { path: dest, duration: m.duration ?? (await probeDuration(dest)), alignment: m.alignment } };
            } else {
              const tts = await synthesize(ln.text, v, dest);
              fs.writeFileSync(meta, JSON.stringify({ duration: tts.duration, alignment: tts.alignment, provider: tts.provider }));
              r = { tts: { path: dest, duration: tts.duration, alignment: tts.alignment } };
            }
            onLine?.(++done, total);
            return r;
          }),
        ),
      ),
    ),
  );
  const lay = layoutDialogue(scenes, rec);
  const hash = dialogueHash(p);
  const out = path.join(projectDir(p.id), `voice-${hash}.m4a`);
  await mixLines(lay.lines.flat(), lay.duration + 0.3, out);
  for (const sc of lay.lines) for (const l of sc) l.audio = relData(l.audio!);
  return { ...lay, path: relData(out), hash };
}

async function mixLines(lines: DialogueLine[], duration: number, dest: string): Promise<void> {
  const args = ["-y"];
  const f: string[] = [];
  lines.forEach((l, i) => {
    args.push("-i", l.audio!);
    const at = l.clipAt ?? l.start ?? 0;
    const trim = at < 0 ? `atrim=start=${(-at).toFixed(3)},asetpts=PTS-STARTPTS,` : "";
    f.push(`[${i}:a]${trim}aresample=48000,aformat=channel_layouts=stereo,adelay=${Math.round(Math.max(0, at) * 1000)}:all=1[l${i}]`);
  });
  f.push(`${lines.map((_, i) => `[l${i}]`).join("")}amix=inputs=${lines.length}:normalize=0:duration=longest,apad=whole_dur=${duration.toFixed(2)},atrim=duration=${duration.toFixed(2)}[out]`);
  args.push("-filter_complex", f.join(";"), "-map", "[out]", "-c:a", "aac", "-b:a", "192k", dest);
  await run("ffmpeg", args);
}
