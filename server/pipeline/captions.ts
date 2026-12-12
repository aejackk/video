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

export function buildAss(input: CaptionInput): string {
  const { brand, settings } = input;
  const font = settings.font || "Lilita One";
  const y = Math.round(1920 * (settings.position || 0.66));
  const white = assColor("#FFFFFF");
  const black = assColor("#000000");
  const hi = assColor(brand.colors.accent);
  const emph = assColor(brand.colors.primary);

  const header = `[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,${font},94,${white},${white},${black},${assColor("#000000", 0x60)},0,0,0,0,100,100,1,0,1,8,5,5,60,60,0,1
Style: Hook,${font},88,${black},${black},${assColor(brand.colors.accent)},${assColor("#000000", 0x50)},0,0,0,0,100,100,1,0,3,22,0,5,80,80,0,1
Style: Sticker,${font},66,${assColor(brand.colors.secondary)},${white},${white},${assColor("#000000", 0x70)},0,0,0,0,100,100,1,0,3,16,4,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
`;
  const lines: string[] = [];

  // Hook title: big boxed text that slams in over the first ~2.3 seconds.
  if (input.hookText.trim()) {
    const hook = clean(settings.uppercase ? input.hookText.toUpperCase() : input.hookText);
    const hookLines = wrapHook(hook);
    lines.push(
      `Dialogue: 5,${ts(0.05)},${ts(Math.min(2.4, input.duration))},Hook,,0,0,0,,{\\pos(540,360)\\frz-3\\fad(60,220)\\fscx40\\fscy40\\t(0,160,\\fscx108\\fscy108)\\t(160,260,\\fscx100\\fscy100)}${hookLines}`,
    );
  }

  // Stickers: short on-screen text that pops in during a scene.
  for (const s of input.scenes) {
    if (!s.onScreenText?.trim() || !s.timing) continue;
    const st = s.timing.start + 0.25;
    const en = Math.max(st + 0.8, s.timing.end - 0.15);
    const txt = clean(s.onScreenText.toUpperCase());
    lines.push(
      `Dialogue: 4,${ts(st)},${ts(en)},Sticker,,0,0,0,,{\\pos(540,560)\\frz4\\fad(40,120)\\fscx30\\fscy30\\t(0,140,\\fscx112\\fscy112)\\t(140,230,\\fscx100\\fscy100)}${txt}`,
    );
  }

  // Word-by-word captions: the spoken word pops and lights up; emphasis words stay coloured.
  const emphasis = new Map<number, Set<string>>();
  input.scenes.forEach((s, i) => emphasis.set(i, new Set(s.emphasis.flatMap((e) => e.split(/\s+/)).map(norm).filter(Boolean))));
  const chunks = chunkWords(input.words, Math.max(1, settings.wordsPerChunk || 3));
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
          const scale = isEmph ? 124 : 112;
          return `{\\c${isEmph ? emph : hi}\\fscx${scale}\\fscy${scale}\\t(0,90,\\fscx${isEmph ? 112 : 100}\\fscy${isEmph ? 112 : 100})}${text}{\\c${white}\\fscx100\\fscy100}`;
        }
        if (isEmph) return `{\\c${emph}}${text}{\\c${white}}`;
        return text;
      });
      const intro = k === 0 ? "\\fad(50,0)" : "";
      lines.push(`Dialogue: 2,${ts(evStart)},${ts(evEnd)},Cap,,0,0,0,,{\\pos(540,${y})${intro}}${parts.join(" ")}`);
    }
  }
  return header + lines.join("\n") + "\n";
}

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
