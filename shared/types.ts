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

  // ---- 3D (Blender) engine only
  /** Spoken lines in this scene: dialogue by cast members and/or narrator voiceover. */
  lines?: DialogueLine[];
  /** Stage directions the Blender engine executes: set, blocking, actions, props, camera. */
  stage?: Stage;
  /** Fast draft stills of the staged scene, for reviewing the plan before the real render. */
  storyboard?: GeneratedAsset & { stills?: string[] };
  /** Editable Blender file of the scene (path relative to the data dir). */
  blend?: string;
}

/** "narrator" or a cast id. */
export interface DialogueLine {
  speaker: string;
  text: string;
  /** Emotion preset the speaker's face shows while saying it. */
  emotion?: string;
  /** Filled in by the voice step: absolute times on the video timeline. */
  start?: number;
  end?: number;
  audio?: string;
  /** Timeline time where the line's audio file starts (its own lead-in is trimmed). */
  clipAt?: number;
  /** Character timings (absolute seconds) used for lip sync. */
  chars?: string[];
  starts?: number[];
  ends?: number[];
}

export interface StageActor {
  id: string;
  /** Named mark or seat of the set where the character starts. */
  mark?: string;
  emotion?: string;
  /** Prop id the character holds from the start. */
  holding?: string;
}

export interface StageProp {
  id: string;
  type: string;
  /** Where it is: a surface, mark or actor id. */
  at?: string;
  /** Scene-relative fraction (0-1) when it pops in (e.g. a delivered package). */
  appearAt?: number;
  /** Wordmark printed on the prop (hang tag, label, sign), e.g. "SAINT LAURENT". */
  label?: string;
}

export interface StageBeat {
  actor: string;
  action: string;
  /** Start and end as fractions (0-1) of the scene length, so they survive voice re-timing. */
  t0: number;
  t1: number;
  /** Mark, seat, actor or prop the action is aimed at (walk_to target, give recipient...). */
  target?: string;
  prop?: string;
  emotion?: string;
}

export interface StageCamera {
  shot: string;
  move: string;
  subjects?: string[];
  /** Prop/mark the shot is framed on (inserts). */
  target?: string;
  angle?: "front" | "left" | "right" | "behind";
  dof?: boolean;
  /** Height on the subject to aim at, 0 = feet, 1 = top of head (e.g. 0.3 frames the knees). */
  aim?: number;
  /** Frame height in metres, overriding the shot size. */
  frame?: number;
}

export interface Stage {
  set: string;
  timeOfDay: string;
  actors: StageActor[];
  props: StageProp[];
  beats: StageBeat[];
  camera: StageCamera;
  /** What device screens show: the Litbuy logo/app card, or a neutral screen. */
  screen?: "brand" | "neutral";
  /** Logo or name on the set's own signs and backdrop (e.g. "Saint Laurent" on the runway wall). */
  signage?: string;
  /** Set dressing variant, e.g. "virginia_creeper" fills the boutique rails with puffers, camo knits and bondage trousers. */
  dressing?: string;
}

export type RenderEngine = "ai" | "blender";
export type RenderQuality = "draft" | "standard" | "final" | "cycles";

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
  /** Story structure (3D engine): what happens in the beginning, middle and end. */
  acts?: { beginning: string; middle: string; end: string };
  /** false = no brand (Litbuy) anywhere: no logo on sets or screens, no end card, pop-ups or corner logo. */
  branded?: boolean;
  /** Per-video outfit overrides by character id, e.g. { ace: { topColor, topGraphic: "vc-print" } }. */
  wardrobe?: Record<string, Record<string, unknown>>;
  /** Show the hook title and per-scene name cards (onScreenText) even if the brand kit turns them off. */
  titleCards?: boolean;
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
  /** Pitch shift in semitones applied after recording (e.g. -1.5 = a bit deeper); timing is kept. */
  pitch?: number;
  /** With pitch: also shift the formants (the voice's "size"), so it reads as a different person. */
  shiftFormants?: boolean;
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
  /** "blender" = real 3D animation rendered locally; "ai" = AI keyframes + image-to-video. */
  engine?: RenderEngine;
  renderQuality?: RenderQuality;
  fps?: 30 | 60;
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
  /** "script" stops after scripts; "animatic"/"final" (AI) or "storyboard"/"render" (Blender) continue. */
  autoRun: "script" | "animatic" | "final" | "storyboard" | "render";
  engine?: RenderEngine;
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
  /** Background extra: fills a scene (crowd, band, staff), never speaks and is never the focus. */
  extra?: boolean;
  /** Built-in revision this entry was saved against (see CHARACTER_REV). */
  rev?: number;
  /** 3D model spec for the Blender engine (wardrobe, colours, hair, accessories). */
  spec?: Record<string, unknown>;
  /** The character's own voice. Falls back to the project narrator. */
  voice?: NarratorConfig;
  /** Rendered 3D turnaround stills (paths relative to the data dir). */
  preview?: { front?: string; threeQuarter?: string; blend?: string; hash?: string };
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
  /** Official offers confirmed by the user (e.g. "40% off shipping"): the only discount wording scripts may use. */
  offers: string[];
  /** Real names the user approved for factual mentions in narration (e.g. a designer's past fashion houses). Never drawn as logos. */
  approvedNames?: string[];
  /** Phrases that must never appear. */
  bannedPhrases: string[];
  ctaOptions: string[];
  referralLink: string;
  handle: string;
  showCornerLogo: boolean;
  /** Set once the corner logo default changed to off, so a later opt-in sticks. */
  cornerLogoRev?: number;
  showEndCard: boolean;
  /** Animated logo pop-up when a character looks at Litbuy. */
  showPopups: boolean;
  /** Hook title bar and on-screen sticker text. */
  showTitleCards: boolean;
  endCardText: string;
}

export interface Settings {
  keys: { anthropic?: string; openai?: string; fal?: string; elevenlabs?: string };
  llm: { provider: "anthropic" | "openai"; anthropicModel: string; openaiModel: string };
  image: { provider: "fal" | "openai" | "draft"; falModel: string; falEditModel: string; openaiModel: string };
  video: { provider: "fal" | "animatic"; falModel: string; resolution: "720p" | "1080p" };
  tts: { provider: "elevenlabs" | "openai"; elevenModel: string; openaiModel: string };
  audio: { music: "elevenlabs" | "library" | "none"; sfx: "elevenlabs" | "none"; musicVolume: number; sfxVolume: number };
  captions: { font: string; uppercase: boolean; position: number };
  /** Character id that speaks every line (others act, react and never talk). Empty = everyone may talk. */
  dialogue: { onlySpeaker: string };
  concurrency: { images: number; videos: number };
  defaults: { narrator: NarratorConfig; styleId: string; duration: DurationTarget };
  blender: {
    /** Path to the Blender binary. Empty = BLENDER_PATH env or `blender` on PATH. */
    path: string;
    quality: RenderQuality;
    /** Parallel Blender processes (each uses all CPU threads; 1 is right for most machines). */
    concurrency: number;
    /** Animate on twos (12/15 fps motion, classic cartoon feel, half the render time). */
    onTwos: boolean;
    /** Max minutes a single Blender job may run. */
    timeoutMinutes: number;
  };
  /** Final-edit grade. brighten: 0 = as rendered, 1 = shadows and mids lifted (dark outfits read better), up to 2. */
  look: { brighten: number };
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
