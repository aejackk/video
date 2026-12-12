// Types shared by the server and the dashboard.

export type Category = "educational" | "entertaining" | "promotional";
export type DurationTarget = 15 | 30 | 45 | 60;
export type AssetStatus = "idle" | "queued" | "running" | "done" | "failed";

export type TransitionType =
  | "cut"
  | "whip"
  | "zoom"
  | "slide"
  | "circle"
  | "fade"
  | "wipe"
  | "pixel"
  | "radial";

export type CameraFx = "none" | "push-in" | "pull-out" | "punch-in" | "pan-left" | "pan-right" | "shake";

export type BrandMoment = "none" | "device-popup" | "logo-reveal";

export interface GeneratedAsset {
  status: AssetStatus;
  /** Path relative to the data directory. */
  path?: string;
  provider?: string;
  model?: string;
  prompt?: string;
  error?: string;
  attempts?: number;
  /** Remote job id (e.g. fal request id) so polling can resume after a restart. */
  requestId?: string;
  requestEndpoint?: string;
  startedAt?: string;
  finishedAt?: string;
  /** True when the asset is a stand-in (draft card / animatic), not real AI output. */
  draft?: boolean;
  /** Free-form progress message shown in the UI. */
  message?: string;
}

export interface Scene {
  id: string;
  /** Voiceover line(s) spoken during this scene. */
  narration: string;
  /** Script writer's estimate; real timing comes from the voice alignment. */
  estDuration: number;
  /** Detailed description of what the frame shows. */
  visual: string;
  /** Character ids from the cast that appear in the scene. */
  characters: string[];
  characterActions: string;
  expressions: string;
  /** Camera move / framing for the AI animation (e.g. "slow dolly-in from wide to medium"). */
  camera: string;
  environment: string;
  props: string[];
  /** Motion instructions for the image-to-video model. */
  animation: string;
  transitionIn: TransitionType;
  /** Edit-time camera effect applied on top of the generated motion. */
  cameraFx: CameraFx;
  /** Sound effect cue, e.g. "cartoon boing as the box lands". Empty = none. */
  sfx: string;
  /** Words in the narration to emphasise in captions. */
  emphasis: string[];
  /** Optional short on-screen text (≤ 5 words) shown as a sticker. */
  onScreenText?: string;
  brandMoment: BrandMoment;
  /** User notes / overrides appended to generation prompts. */
  promptNotes?: string;

  keyframe: GeneratedAsset;
  clip: GeneratedAsset;
  sfxAudio: GeneratedAsset;
  timing?: { start: number; end: number };
}

export interface Script {
  title: string;
  logline: string;
  hookArchetype: string;
  /** Big on-screen text during the first ~2 seconds. */
  hookText: string;
  thumbnailText: string;
  cta: string;
  scenes: Scene[];
  /** Social caption (without link / hashtags). */
  caption: string;
  hashtags: string[];
  musicPrompt: string;
  /** Compliance warnings found by the claim checker. */
  warnings?: string[];
}

export interface WordTiming {
  word: string;
  start: number;
  end: number;
  /** Index of the scene this word belongs to. */
  scene: number;
}

export interface NarratorConfig {
  provider: "elevenlabs" | "openai";
  voiceId: string;
  voiceName?: string;
  speed: number;
  /** 0-1, lower = more expressive. ElevenLabs only. */
  stability?: number;
  style?: number;
}

export interface VoiceTrack extends GeneratedAsset {
  words?: WordTiming[];
  duration?: number;
  /** Hash of narration+voice settings, used to detect stale audio. */
  hash?: string;
}

export interface RenderOutput extends GeneratedAsset {
  progress?: number;
  thumbnail?: string;
  duration?: number;
  /** True if any scene used a draft keyframe or animatic clip. */
  containsDraft?: boolean;
}

export type ProjectStatus =
  | "draft"
  | "scripting"
  | "script_ready"
  | "approved"
  | "generating"
  | "ready_to_render"
  | "rendering"
  | "rendered"
  | "failed";

export interface LogEntry {
  at: string;
  level: "info" | "warn" | "error";
  msg: string;
}

export interface Project {
  id: string;
  createdAt: string;
  updatedAt: string;
  topic: string;
  category: Category;
  duration: DurationTarget;
  styleId: string;
  castIds: string[];
  narrator: NarratorConfig;
  extraDirection?: string;
  batchId?: string;
  /** Diversity hints from the batch planner. */
  brief?: Partial<BatchBrief>;
  status: ProjectStatus;
  approved: boolean;
  script?: Script;
  voice: VoiceTrack;
  music: GeneratedAsset;
  render: RenderOutput;
  /** "final" uses video models; "animatic" uses local camera moves on keyframes (draft). */
  lastMode?: "final" | "animatic";
  busy?: string | null;
  log: LogEntry[];
}

export interface BatchBrief {
  topic: string;
  category: Category;
  hookArchetype: string;
  storyline: string;
  castIds: string[];
  environments: string[];
  ctaVariant: string;
  styleId?: string;
}

export interface Batch {
  id: string;
  createdAt: string;
  count: number;
  projectIds: string[];
  status: "planning" | "running" | "done" | "failed";
  error?: string;
  options: BatchOptions;
}

export interface BatchOptions {
  count: number;
  topics?: string[];
  categories: Category[];
  duration: DurationTarget;
  styleId: string;
  narratorVoiceIds?: string[];
  /** "script" stops after scripts; "animatic" or "final" continue to render. */
  autoRun: "script" | "animatic" | "final";
  extraDirection?: string;
}

export interface Character {
  id: string;
  name: string;
  role: string;
  personality: string;
  /** Precise, reusable appearance description (the "character bible"). */
  appearance: string;
  /** Reference sheet image per style id (path relative to data dir). */
  references: Record<string, string>;
  builtIn?: boolean;
}

export interface AnimationStyle {
  id: string;
  name: string;
  description: string;
  /** Appended to every image prompt. */
  imagePrompt: string;
  /** Appended to every motion prompt. */
  motionPrompt: string;
  negative: string;
}

export interface BrandKit {
  name: string;
  /** Path of the uploaded official logo (relative to data dir). */
  logoPath?: string;
  /** Optional light/inverse logo for dark backgrounds. */
  logoLightPath?: string;
  colors: { primary: string; secondary: string; accent: string; text: string };
  /** Verified facts the script writer may state. Everything else is off-limits. */
  facts: string[];
  /** Phrases that must never appear. */
  bannedPhrases: string[];
  ctaOptions: string[];
  referralLink: string;
  handle: string;
  showCornerLogo: boolean;
  showEndCard: boolean;
  endCardText: string;
}

export interface Settings {
  keys: { anthropic?: string; openai?: string; fal?: string; elevenlabs?: string };
  llm: { provider: "anthropic" | "openai"; anthropicModel: string; openaiModel: string };
  image: { provider: "fal" | "openai" | "draft"; falModel: string; falEditModel: string; openaiModel: string };
  video: { provider: "fal" | "animatic"; falModel: string; resolution: "720p" | "1080p" };
  tts: { provider: "elevenlabs" | "openai"; elevenModel: string; openaiModel: string };
  audio: { music: "elevenlabs" | "library" | "none"; sfx: "elevenlabs" | "none"; musicVolume: number; sfxVolume: number };
  captions: { font: string; uppercase: boolean; wordsPerChunk: number; position: number };
  concurrency: { images: number; videos: number };
  defaults: { narrator: NarratorConfig; styleId: string; duration: DurationTarget };
  /** Cost estimates (USD) used for the pre-generation estimate. */
  pricing: { imagePerFrame: number; videoPerSecond: number };
}

export interface ProviderStatus {
  id: string;
  label: string;
  configured: boolean;
  detail: string;
}

export interface VideoModelInfo {
  id: string;
  label: string;
  durations: number[];
  notes: string;
  pricePerSecond: number;
}
