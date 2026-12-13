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
}

export interface Chunk {
  words: WordTiming[];
  start: number;
  end: number;
}

/** Group words into short punchy caption chunks that never cross a scene boundary. */
export function chunkWords(words: WordTiming[], maxWords: number, maxChars = 18): Chunk[] {
  const chunks: Chunk[] = [];
  let cur: WordTiming[] = [];
  const flush = () => {
    if (cur.length) chunks.push({ words: cur, start: cur[0].start, end: cur[cur.length - 1].end });
    cur = [];
  };
  for (const w of words) {
    const len = cur.map((x) => x.word).join(" ").length + w.word.length + 1;
    if (cur.length && (cur.length >= maxWords || len > maxChars || cur[0].scene !== w.scene)) flush();
    cur.push(w);
    if (/[.!?,;:]$/.test(w.word)) flush();
  }
  flush();
  // Close tiny gaps so captions don't flicker between chunks.
  for (let i = 0; i < chunks.length; i++) {
    const next = chunks[i + 1];
    if (next && next.start - chunks[i].end < 0.4) chunks[i].end = next.start;
    else chunks[i].end += 0.25;
  }
  return chunks;
}

/**
 * Caption look: black & white only. Bold sans (Inter Black), white text with a heavy black outline.
 * The chunk being spoken shows at reduced opacity and the current word pops to full white, a
 * little larger. Hook title = white on a black bar; on-screen stickers = black on a white bar.
 */
export function buildAss(input: CaptionInput): string {
  const { settings } = input;
  const font = settings.font || CAPTION_FONT;
  const y = Math.round(1920 * (settings.position || 0.68));
  const white = assColor("#FFFFFF");
  const black = assColor("#000000");
  const dim = "&H80&"; // inactive words: 50% opaque

  const header = `[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,${font},88,${white},${white},${black},${assColor("#000000", 0x80)},0,0,0,0,100,100,0,0,1,8,4,5,50,50,0,1
Style: Hook,${font},80,${white},${white},${black},${assColor("#000000", 0xff)},0,0,0,0,100,100,1,0,3,26,0,5,80,80,0,1
Style: Sticker,${font},58,${black},${black},${white},${assColor("#000000", 0xff)},0,0,0,0,100,100,1,0,3,18,0,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
`;
  const lines: string[] = [];

  // Hook title: black bar that drops in over the first ~2.3 seconds.
  if (input.hookText.trim()) {
    const hook = clean(settings.uppercase ? input.hookText.toUpperCase() : input.hookText);
    const end = Math.min(2.4, input.duration);
    lines.push(`Dialogue: 5,${ts(0.05)},${ts(end)},Hook,,0,0,0,,{\\move(540,300,540,360,0,180)\\fad(80,200)\\fscx92\\fscy92\\t(0,180,\\fscx100\\fscy100)}${wrapHook(hook)}`);
  }

  // Stickers: short on-screen text in an inverted (black on white) bar.
  for (const s of input.scenes) {
    if (!s.onScreenText?.trim() || !s.timing) continue;
    const st = s.timing.start + 0.25;
    const en = Math.max(st + 0.8, s.timing.end - 0.15);
    const txt = clean(s.onScreenText.toUpperCase());
    lines.push(`Dialogue: 4,${ts(st)},${ts(en)},Sticker,,0,0,0,,{\\pos(540,560)\\fad(60,120)\\fscx85\\fscy85\\t(0,150,\\fscx100\\fscy100)}${txt}`);
  }

  // Word-by-word captions.
  const emphasis = new Map<number, Set<string>>();
  input.scenes.forEach((s, i) => emphasis.set(i, new Set(s.emphasis.flatMap((e) => e.split(/\s+/)).map(norm).filter(Boolean))));
  const chunks = chunkWords(input.words, Math.max(1, settings.wordsPerChunk || 3), 16);
  for (const c of chunks) {
    for (let k = 0; k < c.words.length; k++) {
      const evStart = k === 0 ? c.start : c.words[k].start;
      const evEnd = k === c.words.length - 1 ? c.end : c.words[k + 1].start;
      if (evEnd - evStart < 0.02) continue;
      const parts = c.words.map((w, j) => {
        let text = clean(w.word.replace(/[.,;:]+$/, ""));
        if (settings.uppercase) text = text.toUpperCase();
        const isEmph = emphasis.get(w.scene)?.has(norm(w.word));
        if (j === k) {
          const big = isEmph ? 118 : 108;
          return `{\\1a&H00&\\3a&H00&\\fscx${big}\\fscy${big}\\t(0,100,\\fscx${isEmph ? 110 : 100}\\fscy${isEmph ? 110 : 100})}${text}{\\fscx100\\fscy100}`;
        }
        return `{\\1a${dim}\\3a&H30&}${text}`;
      });
      // the chunk rises in slightly when it first appears
      const intro = k === 0 ? `\\move(540,${y + 18},540,${y},0,120)\\fad(60,0)` : `\\pos(540,${y})`;
      lines.push(`Dialogue: 2,${ts(evStart)},${ts(evEnd)},Cap,,0,0,0,,{${intro}}${parts.join(" ")}`);
    }
  }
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
