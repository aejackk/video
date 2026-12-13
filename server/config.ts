import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import "dotenv/config";
import type { BrandKit, Character, Settings } from "../shared/types.js";
import { DEFAULT_CHARACTERS } from "./catalog.js";

const here = path.dirname(fileURLToPath(import.meta.url));
export const ROOT = path.resolve(here, "..");
export const FONTS_DIR = path.join(ROOT, "assets", "fonts");
export const DATA_DIR = path.resolve(process.env.DATA_DIR ?? path.join(ROOT, "data"));
export const PORT = Number(process.env.PORT ?? 8787);

for (const d of ["projects", "brand", "characters", "music", "batches", "tmp", "cache"]) {
  fs.mkdirSync(path.join(DATA_DIR, d), { recursive: true });
}

// Make the bundled caption fonts visible to librsvg (sharp) and libass via fontconfig.
const FC_FILE = path.join(DATA_DIR, "tmp", "fonts.conf");
fs.writeFileSync(
  FC_FILE,
  `<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><include ignore_missing="yes">/etc/fonts/fonts.conf</include><dir>${FONTS_DIR}</dir><cachedir>${path.join(DATA_DIR, "tmp", "fc-cache")}</cachedir></fontconfig>`,
);
process.env.FONTCONFIG_FILE = FC_FILE;

export function dataPath(rel: string): string {
  const p = path.resolve(DATA_DIR, rel);
  if (!p.startsWith(DATA_DIR)) throw new Error("Path escapes data directory");
  return p;
}

export function relData(abs: string): string {
  return path.relative(DATA_DIR, abs).split(path.sep).join("/");
}

export function readJson<T>(file: string, fallback: T): T {
  try {
    return JSON.parse(fs.readFileSync(file, "utf8")) as T;
  } catch {
    return fallback;
  }
}

export function writeJsonAtomic(file: string, value: unknown): void {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const tmp = `${file}.${process.pid}.${Date.now()}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(value, null, 2));
  fs.renameSync(tmp, file);
}

// ---------------------------------------------------------------- settings

const SETTINGS_FILE = path.join(DATA_DIR, "settings.json");

export const DEFAULT_SETTINGS: Settings = {
  keys: {},
  llm: { provider: "anthropic", anthropicModel: "claude-opus-5-5", openaiModel: "gpt-5" },
  image: {
    provider: "fal",
    falModel: "fal-ai/nano-banana-pro",
    falEditModel: "fal-ai/nano-banana-pro/edit",
    openaiModel: "gpt-image-1",
  },
  video: { provider: "fal", falModel: "fal-ai/kling-video/v3/pro/image-to-video", resolution: "1080p" },
  tts: { provider: "elevenlabs", elevenModel: "eleven_v4", openaiModel: "gpt-4o-mini-tts" },
  audio: { music: "elevenlabs", sfx: "elevenlabs", musicVolume: 0.16, sfxVolume: 0.55 },
  captions: { font: "Inter Black", uppercase: true, position: 0.68 },
  dialogue: { onlySpeaker: "ace" },
  concurrency: { images: 3, videos: 3 },
  defaults: {
    narrator: { provider: "elevenlabs", voiceId: "TX3LPaxmHKxFdv7VOQHJ", voiceName: "Liam", speed: 1.08, stability: 0.4, style: 0.35 },
    styleId: "toon3d",
    duration: 30,
  },
  blender: { path: "", quality: "standard", concurrency: 1, onTwos: false, timeoutMinutes: 240 },
  look: { brighten: 0 },
  pricing: { imagePerFrame: 0.15, videoPerSecond: 0.112 },
};

function deepMerge<T>(base: T, over: unknown): T {
  if (!over || typeof over !== "object" || Array.isArray(over)) return (over as T) ?? base;
  const out: Record<string, unknown> = { ...(base as Record<string, unknown>) };
  for (const [k, v] of Object.entries(over as Record<string, unknown>)) {
    const b = (base as Record<string, unknown>)?.[k];
    out[k] = b && typeof b === "object" && !Array.isArray(b) && v && typeof v === "object" && !Array.isArray(v) ? deepMerge(b, v) : v;
  }
  return out as T;
}

export function getSettings(): Settings {
  const stored = readJson<Partial<Settings>>(SETTINGS_FILE, {});
  const s = deepMerge(DEFAULT_SETTINGS, stored);
  // The old bubbly caption default moved to the black & white Inter look.
  if (s.captions.font === "Lilita One" && s.captions.position === 0.66) s.captions = { ...s.captions, font: "Inter Black", position: 0.68 };
  // Environment variables win over stored keys.
  s.keys = {
    anthropic: process.env.ANTHROPIC_API_KEY || s.keys.anthropic,
    openai: process.env.OPENAI_API_KEY || s.keys.openai,
    fal: process.env.FAL_KEY || s.keys.fal,
    elevenlabs: process.env.ELEVENLABS_API_KEY || s.keys.elevenlabs,
  };
  return s;
}

export function saveSettings(patch: Partial<Settings>): Settings {
  const stored = readJson<Partial<Settings>>(SETTINGS_FILE, {});
  const next = deepMerge(stored as Settings, patch);
  // Empty strings clear keys; masked values ("••••") are ignored.
  if (patch.keys) {
    const keys: Record<string, string | undefined> = { ...(stored.keys ?? {}) };
    for (const [k, v] of Object.entries(patch.keys)) {
      if (typeof v !== "string") continue;
      if (v.includes("•")) continue;
      keys[k] = v.trim() || undefined;
    }
    next.keys = keys;
  }
  writeJsonAtomic(SETTINGS_FILE, next);
  return getSettings();
}

export function maskedSettings(): Settings & { keySources: Record<string, string> } {
  const s = getSettings();
  const keySources: Record<string, string> = {};
  const envMap: Record<string, string> = { anthropic: "ANTHROPIC_API_KEY", openai: "OPENAI_API_KEY", fal: "FAL_KEY", elevenlabs: "ELEVENLABS_API_KEY" };
  const masked: Record<string, string | undefined> = {};
  for (const [k, v] of Object.entries(s.keys)) {
    masked[k] = v ? `••••${v.slice(-4)}` : undefined;
    keySources[k] = process.env[envMap[k]] ? "env" : v ? "settings" : "none";
  }
  return { ...s, keys: masked, keySources };
}

// ---------------------------------------------------------------- brand

const BRAND_FILE = path.join(DATA_DIR, "brand", "brand.json");

export const DEFAULT_BRAND: BrandKit = {
  name: "Litbuy",
  colors: { primary: "#FF6A13", secondary: "#1B1B3A", accent: "#FFD23F", text: "#FFFFFF" },
  facts: [
    "Litbuy is a shopping agent service that helps people buy products from Chinese online marketplaces and ship them internationally.",
    "You find a product, submit it on Litbuy, and Litbuy purchases it for you.",
    "Purchased items arrive at a Litbuy warehouse in China, where they are stored.",
    "At the warehouse, Litbuy takes quality-control (QC) photos of your items so you can check them before shipping.",
    "You can combine several items into one international parcel and choose a shipping line.",
    "Your parcel is shipped internationally to your door and you can track it.",
    "Creating a Litbuy account is free.",
  ],
  offers: [],
  bannedPhrases: ["replica", "reps", "fake", "counterfeit", "1:1", "dupe", "guaranteed", "free shipping", "% off", "promo code", "cheapest"],
  ctaOptions: [
    "Want to try it yourself? Sign up for Litbuy.",
    "Start exploring products on Litbuy today.",
    "Check out Litbuy using the link in my bio.",
    "Create your free Litbuy account: link in bio.",
  ],
  referralLink: "",
  handle: "",
  showCornerLogo: false,
  showEndCard: false,
  showPopups: false,
  showTitleCards: false,
  endCardText: "Sign up on Litbuy",
};

export function getBrand(): BrandKit {
  const stored = readJson<Partial<BrandKit>>(BRAND_FILE, {});
  // Brand kits saved before the card switches existed: cards are now off by default.
  if (stored.showPopups === undefined) stored.showEndCard = false;
  // ...and the corner watermark is off too, unless switched on after that.
  if (stored.cornerLogoRev === undefined) {
    stored.showCornerLogo = false;
    stored.cornerLogoRev = 1;
  }
  return deepMerge(DEFAULT_BRAND, stored);
}

export function saveBrand(patch: Partial<BrandKit>): BrandKit {
  const next = { ...getBrand(), ...patch };
  writeJsonAtomic(BRAND_FILE, next);
  return next;
}

// ---------------------------------------------------------------- characters

const CHAR_FILE = path.join(DATA_DIR, "characters", "characters.json");

export function getCharacters(): Character[] {
  // Stored copies of built-ins only override the defaults when they were saved against the
  // current revision; built-ins that were retired (builtIn without a current default) are dropped.
  const stored = readJson<Character[]>(CHAR_FILE, []).filter((c) => !c.builtIn || DEFAULT_CHARACTERS.some((d) => d.id === c.id));
  const byId = new Map(stored.map((c) => [c.id, c]));
  const merged: Character[] = DEFAULT_CHARACTERS.map((d) => {
    const s = byId.get(d.id);
    return s && s.rev === d.rev ? { ...d, ...s, builtIn: true } : { ...d };
  });
  for (const c of stored) if (!DEFAULT_CHARACTERS.some((d) => d.id === c.id)) merged.push(c);
  return merged;
}

export function saveCharacters(chars: Character[]): void {
  writeJsonAtomic(CHAR_FILE, chars);
}

export function upsertCharacter(c: Character): Character[] {
  const all = getCharacters();
  const i = all.findIndex((x) => x.id === c.id);
  if (i >= 0) all[i] = { ...all[i], ...c };
  else all.push(c);
  saveCharacters(all);
  return all;
}
