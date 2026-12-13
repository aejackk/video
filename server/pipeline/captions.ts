import type { BrandKit, Scene, Settings, WordTiming } from "../../shared/types.js";

/** #RRGGBB → ASS &HAABBGGRR */
export function assColor(hex: string, alpha = 0): string {
  const h = hex.replace("#", "").padEnd(6, "0");
  const r = h.slice(0, 2);
  const g = h.slice(2, 4);
  const b = h.slice(4, 6);
  return `&H${alpha.toString(16).padStart(2, "0").toUpperCase()}${b}${g}${r}`.toUpperCase();
}

function ts(t: number): string {
  const v = Math.max(0, t);
  const h = Math.floor(v / 3600);
  const m = Math.floor((v % 3600) / 60);
  const s = Math.floor(v % 60);
  const cs = Math.floor((v - Math.floor(v)) * 100);
  return `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}.${String(cs).padStart(2, "0")}`;
}

function clean(s: string): string {
  return s.replace(/[{}\\]/g, "").replace(/\s+/g, " ").trim();
}

const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9']/g, "");

export interface CaptionInput {
  words: WordTiming[];
  scenes: Scene[];
  hookText: string;
  brand: BrandKit;
  settings: Settings["captions"];
  duration: number;
  /** When the end card appears: captions move above its logo from then on. */
  endCardStart?: number;
  /** Hook title bar and stickers (default on). */
  titleCards?: boolean;
}

export interface Chunk {
  words: WordTiming[];
  start: number;
  end: number;
}

/**
 * One caption per spoken word: each word is on screen from when it is said until the next word
 * starts, so only the word being said is ever visible. Short gaps are bridged so captions don't
 * flicker; a pause longer than that leaves the screen clear.
 */
export function wordWindows(words: WordTiming[], gap = 0.35, tail = 0.18): { word: WordTiming; start: number; end: number }[] {
  return words.map((w, i) => {
    const next = words[i + 1];
    const end = next && next.scene === w.scene && next.start - w.end < gap ? next.start : w.end + tail;
    return { word: w, start: w.start, end: Math.min(Math.max(end, w.start + 0.08), next ? next.start : Infinity) };
  });
}

/**
 * Caption look: black & white only, one word at a time. The word being said pops in big (Inter
 * Black, white with a heavy black outline) with a quick overshoot bounce and a slight alternating
 * tilt, then disappears when the next word starts. Emphasis words flip to black on a white box.
 * Hook title = white on a black bar; on-screen stickers = black on a white bar.
 */
export function buildAss(input: CaptionInput): string {
  const { settings } = input;
  const font = settings.font || CAPTION_FONT;
  const y = Math.round(1920 * (settings.position || 0.68));
  const white = assColor("#FFFFFF");
  const black = assColor("#000000");

  const header = `[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,${font},112,${white},${white},${black},${assColor("#000000", 0x80)},0,0,0,0,100,100,0,0,1,8,4,5,50,50,0,1
Style: Hook,${font},80,${white},${white},${black},${assColor("#000000", 0xff)},0,0,0,0,100,100,1,0,3,26,0,5,80,80,0,1
Style: CapBox,${font},104,${black},${black},${white},${assColor("#000000", 0xff)},0,0,0,0,100,100,0,0,3,22,0,5,50,50,0,1
Style: Sticker,${font},58,${black},${black},${white},${assColor("#000000", 0xff)},0,0,0,0,100,100,1,0,3,18,0,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
`;
  const lines: string[] = [];

  // Hook title: black bar that drops in over the first ~2.3 seconds.
  const cards = input.titleCards !== false;
  if (cards && input.hookText.trim()) {
    const hook = clean(settings.uppercase ? input.hookText.toUpperCase() : input.hookText);
    const end = Math.min(2.4, input.duration);
    lines.push(`Dialogue: 5,${ts(0.05)},${ts(end)},Hook,,0,0,0,,{\\move(540,250,540,360,0,200)\\fad(60,200)\\frz-3\\fscx60\\fscy60\\t(0,140,\\fscx112\\fscy112)\\t(140,240,\\fscx100\\fscy100)}${wrapHook(hook)}`);
  }

  // Stickers: short on-screen text in an inverted (black on white) bar.
  for (const s of input.scenes) {
    if (!cards || !s.onScreenText?.trim() || !s.timing) continue;
    const st = s.timing.start + 0.25;
    const en = Math.max(st + 0.8, s.timing.end - 0.15);
    const txt = clean(s.onScreenText.toUpperCase());
    lines.push(`Dialogue: 4,${ts(st)},${ts(en)},Sticker,,0,0,0,,{\\pos(540,250)\\fad(60,120)\\frz2\\fscx70\\fscy70\\t(0,120,\\fscx108\\fscy108)\\t(120,200,\\fscx100\\fscy100)}${txt}`);
  }

  // One word at a time.
  const emphasis = new Map<number, Set<string>>();
  input.scenes.forEach((s, i) => emphasis.set(i, new Set(s.emphasis.flatMap((e) => e.split(/\s+/)).map(norm).filter(Boolean))));
  // A word still showing when the end card appears is split so it jumps above the logo.
  const ec = input.endCardStart;
  const windows = wordWindows(input.words).flatMap((x) =>
    ec !== undefined && x.start < ec && x.end > ec + 0.05 ? [{ ...x, end: ec }, { ...x, start: ec }] : [x],
  );
  windows.forEach(({ word: w, start, end }, i) => {
    let text = clean(w.word.replace(/[.,;:"]+$/, "").replace(/^"+/, ""));
    if (!text) return;
    if (settings.uppercase) text = text.toUpperCase();
    const isEmph = emphasis.get(w.scene)?.has(norm(w.word));
    // Long words are narrowed so they always fit the frame.
    const fit = Math.min(100, Math.round((11 / Math.max(11, text.length)) * 100));
    const tilt = isEmph ? (i % 2 ? 3 : -3) : i % 3 === 0 ? -1.5 : i % 3 === 1 ? 1.5 : 0;
    const pop = isEmph ? 150 : 132;
    const cy = ec !== undefined && start >= ec - 0.05 ? 400 : y;
    const fx = `\\pos(540,${cy})\\frz${tilt}\\fscx${Math.round((pop * fit) / 100)}\\fscy${pop}` +
      `\\t(0,70,\\fscx${Math.round((92 * fit) / 100)}\\fscy92)\\t(70,130,\\fscx${fit}\\fscy100)`;
    lines.push(`Dialogue: 2,${ts(start)},${ts(end)},${isEmph ? "CapBox" : "Cap"},,0,0,0,,{${fx}}${text}`);
  });
  return header + lines.join("\n") + "\n";
}

export const CAPTION_FONT = "Inter Black";

function wrapHook(text: string): string {
  if (text.length <= 16) return text;
  const words = text.split(" ");
  let best = text;
  let bestDiff = Infinity;
  for (let i = 1; i < words.length; i++) {
    const a = words.slice(0, i).join(" ");
    const b = words.slice(i).join(" ");
    const diff = Math.abs(a.length - b.length);
    if (diff < bestDiff) {
      bestDiff = diff;
      best = `${a}\\N${b}`;
    }
  }
  return best;
}
