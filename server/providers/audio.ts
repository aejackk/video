import fs from "node:fs";
import OpenAI from "openai";
import type { NarratorConfig } from "../../shared/types.js";
import { getSettings } from "../config.js";
import { fetchBinary, fetchJson, probeDuration, ProviderError, run, withRetry } from "../util.js";

const EL = "https://api.elevenlabs.io";

function elHeaders(): Record<string, string> {
  const key = getSettings().keys.elevenlabs;
  // When no key is stored, requests still go out: a proxy may inject credentials.
  return { "Content-Type": "application/json", ...(key ? { "xi-api-key": key } : {}) };
}

export interface CharAlignment {
  characters: string[];
  starts: number[];
  ends: number[];
}

export interface TtsResult {
  path: string;
  duration: number;
  /** Per-character timing for the exact text sent. */
  alignment: CharAlignment;
  estimated: boolean;
  provider: string;
  model: string;
}

export async function synthesize(text: string, narrator: NarratorConfig, dest: string): Promise<TtsResult> {
  const r = narrator.provider === "openai" ? await openaiTts(text, narrator, dest) : await elevenTts(text, narrator, dest);
  if (narrator.pitch) await pitchShift(dest, narrator.pitch, !!narrator.shiftFormants);
  return r;
}

/** Shift a recording's pitch in place without changing its length, so word timings still line up. */
async function pitchShift(file: string, semitones: number, formants: boolean): Promise<void> {
  const tmp = file.replace(/(\.[^.]+)$/, ".pitch$1");
  const ratio = Math.pow(2, semitones / 12).toFixed(5);
  await run("ffmpeg", ["-y", "-v", "error", "-i", file, "-af", `rubberband=pitch=${ratio}:formant=${formants ? "shifted" : "preserved"}:transients=smooth`, "-b:a", "192k", tmp]);
  fs.renameSync(tmp, file);
}

async function elevenTts(text: string, n: NarratorConfig, dest: string): Promise<TtsResult> {
  const model = getSettings().tts.elevenModel;
  const body = {
    text,
    model_id: model,
    voice_settings: {
      stability: n.stability ?? 0.4,
      similarity_boost: 0.8,
      style: n.style ?? 0.35,
      use_speaker_boost: true,
      speed: Math.min(1.2, Math.max(0.7, n.speed)),
    },
  };
  const res = await withRetry(
    () =>
      fetchJson<{ audio_base64: string; alignment?: { characters: string[]; character_start_times_seconds: number[]; character_end_times_seconds: number[] } }>(
        `${EL}/v1/text-to-speech/${encodeURIComponent(n.voiceId)}/with-timestamps?output_format=mp3_44100_128`,
        { method: "POST", headers: elHeaders(), body: JSON.stringify(body), provider: "elevenlabs" },
      ),
    { label: "elevenlabs tts" },
  );
  fs.writeFileSync(dest, Buffer.from(res.audio_base64, "base64"));
  const duration = await probeDuration(dest);
  const a = res.alignment;
  if (!a) throw new ProviderError("ElevenLabs returned no timing alignment", "elevenlabs");
  return {
    path: dest,
    duration,
    alignment: { characters: a.characters, starts: a.character_start_times_seconds, ends: a.character_end_times_seconds },
    estimated: false,
    provider: "elevenlabs",
    model,
  };
}

async function openaiTts(text: string, n: NarratorConfig, dest: string): Promise<TtsResult> {
  const s = getSettings();
  if (!s.keys.openai) throw new ProviderError("No OpenAI API key configured for narration.", "openai");
  const client = new OpenAI({ apiKey: s.keys.openai, maxRetries: 2 });
  const res = await client.audio.speech.create({
    model: s.tts.openaiModel,
    voice: n.voiceId,
    input: text,
    speed: n.speed,
    instructions:
      "Speak like an energetic, friendly short-form video creator talking to a friend: natural, conversational, upbeat, with playful emphasis. Never sound like an announcer.",
    response_format: "mp3",
  });
  fs.writeFileSync(dest, Buffer.from(await res.arrayBuffer()));
  const duration = await probeDuration(dest);
  return { path: dest, duration, alignment: estimateAlignment(text, duration), estimated: true, provider: "openai", model: s.tts.openaiModel };
}

/** Spread characters over the audio duration (used when the TTS gives no timestamps). */
export function estimateAlignment(text: string, duration: number): CharAlignment {
  const chars = [...text];
  const weights = chars.map((c) => (/[.!?]/.test(c) ? 6 : /[,;:]/.test(c) ? 3 : 1));
  const total = weights.reduce((a, b) => a + b, 0);
  const lead = 0.05;
  const span = Math.max(0.1, duration - lead - 0.1);
  let t = lead;
  const starts: number[] = [];
  const ends: number[] = [];
  for (const w of weights) {
    starts.push(t);
    t += (w / total) * span;
    ends.push(t);
  }
  return { characters: chars, starts, ends };
}

// ---------------------------------------------------------------- SFX + music

export async function soundEffect(prompt: string, seconds: number, dest: string): Promise<string> {
  const buf = await withRetry(
    () =>
      fetchBinary(`${EL}/v1/sound-generation?output_format=mp3_44100_128`, {
        method: "POST",
        headers: elHeaders(),
        body: JSON.stringify({ text: prompt, duration_seconds: Math.min(5, Math.max(0.5, seconds)), prompt_influence: 0.6 }),
        provider: "elevenlabs",
      }),
    { label: "elevenlabs sfx" },
  );
  fs.writeFileSync(dest, buf);
  return dest;
}

export async function music(prompt: string, seconds: number, dest: string): Promise<string> {
  const ms = Math.round(Math.min(300, Math.max(10, seconds)) * 1000);
  const buf = await withRetry(
    () =>
      fetchBinary(`${EL}/v1/music?output_format=mp3_44100_128`, {
        method: "POST",
        headers: elHeaders(),
        body: JSON.stringify({ prompt: `${prompt}. Instrumental only, no vocals, seamless energy for a short-form social video.`, music_length_ms: ms }),
        provider: "elevenlabs",
      }),
    { label: "elevenlabs music", tries: 2 },
  );
  fs.writeFileSync(dest, buf);
  return dest;
}

export interface VoiceInfo {
  id: string;
  name: string;
  gender?: string;
  accent?: string;
  description?: string;
  previewUrl?: string;
  provider: "elevenlabs" | "openai";
}

export async function listElevenVoices(): Promise<VoiceInfo[]> {
  const res = await fetchJson<{ voices: { voice_id: string; name: string; labels?: Record<string, string>; preview_url?: string; description?: string }[] }>(
    `${EL}/v1/voices`,
    { headers: elHeaders(), provider: "elevenlabs" },
  );
  return res.voices.map((v) => ({
    id: v.voice_id,
    name: v.name,
    gender: v.labels?.gender,
    accent: v.labels?.accent,
    description: v.labels?.descriptive ?? v.labels?.description ?? v.description,
    previewUrl: v.preview_url,
    provider: "elevenlabs" as const,
  }));
}

export async function previewVoice(n: NarratorConfig, text: string, dest: string): Promise<string> {
  const r = await synthesize(text, n, dest);
  return r.path;
}
