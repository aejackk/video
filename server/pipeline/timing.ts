import type { WordTiming } from "../../shared/types.js";
import type { CharAlignment } from "../providers/audio.js";

export interface NarrationText {
  text: string;
  /** [start, end) character offsets of each scene's narration inside `text`. */
  ranges: [number, number][];
}

/** Join scene narrations into one script so the voice has natural flow across cuts. */
export function joinNarration(lines: string[]): NarrationText {
  let text = "";
  const ranges: [number, number][] = [];
  for (const raw of lines) {
    const line = raw.replace(/\s+/g, " ").trim();
    if (text) text += " ";
    const start = text.length;
    text += line;
    ranges.push([start, text.length]);
  }
  return { text, ranges };
}

/** Turn character alignment into word timings tagged with their scene index. */
export function alignWords(n: NarrationText, a: CharAlignment): WordTiming[] {
  const words: WordTiming[] = [];
  const len = n.text.length;
  // ElevenLabs aligns to the exact text we send; guard against small length drifts anyway.
  const scale = a.characters.length && a.characters.length !== len ? a.characters.length / len : 1;
  const at = (i: number) => Math.min(a.characters.length - 1, Math.max(0, Math.round(i * scale)));
  const re = /\S+/g;
  let m: RegExpExecArray | null;
  while ((m = re.exec(n.text))) {
    const s = m.index;
    const e = s + m[0].length - 1;
    const scene = n.ranges.findIndex(([rs, re2]) => s >= rs && s < re2);
    words.push({ word: m[0], start: a.starts[at(s)] ?? 0, end: a.ends[at(e)] ?? 0, scene: Math.max(0, scene) });
  }
  // Enforce monotonic, non-zero-length timings.
  for (let i = 0; i < words.length; i++) {
    if (i > 0 && words[i].start < words[i - 1].start) words[i].start = words[i - 1].start;
    if (words[i].end <= words[i].start) words[i].end = words[i].start + 0.08;
  }
  return words;
}

/**
 * Scene windows on the final timeline. A scene starts halfway through the pause before its
 * first word (scene 1 starts at 0) and ends where the next begins. The last scene runs past
 * the narration by `tail` seconds for the end card.
 */
export function sceneWindows(words: WordTiming[], sceneCount: number, voiceDuration: number, tail: number, minLen = 0.8): { start: number; end: number }[] {
  const firstStart: number[] = [];
  const lastEnd: number[] = [];
  for (let i = 0; i < sceneCount; i++) {
    const ws = words.filter((w) => w.scene === i);
    firstStart.push(ws.length ? ws[0].start : NaN);
    lastEnd.push(ws.length ? ws[ws.length - 1].end : NaN);
  }
  // Fill scenes that have no narration (silent beats) by interpolating.
  for (let i = 0; i < sceneCount; i++) {
    if (Number.isNaN(firstStart[i])) {
      const prevEnd = i > 0 ? lastEnd[i - 1] : 0;
      firstStart[i] = prevEnd + 0.1;
      lastEnd[i] = firstStart[i] + minLen;
    }
  }
  const starts = firstStart.map((s, i) => (i === 0 ? 0 : Math.max(lastEnd[i - 1], (lastEnd[i - 1] + s) / 2)));
  const total = Math.max(voiceDuration, lastEnd[sceneCount - 1] ?? 0) + tail;
  const windows = starts.map((s, i) => ({ start: s, end: i < sceneCount - 1 ? starts[i + 1] : total }));
  // Very short scenes borrow time from the next scene (never shifting the rest of the
  // timeline, which would desync the voice from the pictures).
  for (let i = 0; i < windows.length - 1; i++) {
    const len = windows[i].end - windows[i].start;
    if (len < minLen) {
      const room = windows[i + 1].end - windows[i + 1].start - minLen;
      const borrow = Math.min(minLen - len, Math.max(0, room));
      windows[i].end += borrow;
      windows[i + 1].start += borrow;
    }
  }
  return windows.map((w) => ({ start: round(w.start), end: round(w.end) }));
}

const round = (x: number) => Math.round(x * 1000) / 1000;
