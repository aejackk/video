import type { AnimationStyle, Category, Character, VideoModelInfo } from "../shared/types.js";

/**
 * Animation directions. Each video locks one style; its prompt fragments are appended to
 * every keyframe and motion prompt so the look never drifts between scenes.
 */
export const STYLES: AnimationStyle[] = [
  {
    id: "toon3d",
    name: "3D Feature Cartoon",
    description: "Stylized 3D animated-feature look: soft global illumination, big expressive eyes, rounded shapes, rich colour.",
    imagePrompt:
      "stylized 3D animated feature film still, high-end CG cartoon, appealing rounded character shapes, big expressive eyes, soft global illumination, subsurface scattering skin, rich saturated colour palette, cinematic depth of field, detailed toy-like materials, clean silhouettes",
    motionPrompt:
      "high-quality 3D cartoon animation, smooth expressive character acting, squash and stretch, anticipation and follow-through, appealing exaggerated poses, stable character design",
    negative:
      "photorealistic, live action, real human, photograph, uncanny, text, letters, words, watermark, logo, signature, deformed hands, extra fingers, extra limbs, morphing face, flicker, low quality, blurry",
  },
  {
    id: "flat2d",
    name: "2D Vector Explainer",
    description: "Bold flat 2D shapes, thick clean outlines, limited palette: the modern YouTube explainer look.",
    imagePrompt:
      "modern 2D vector cartoon illustration, flat colours with subtle cel shading, thick clean outlines, bold geometric shapes, limited harmonious palette, motion-graphics explainer style, crisp edges, playful character design",
    motionPrompt:
      "smooth 2D cartoon animation, bouncy rubber-hose inspired movement, snappy timing, motion-graphics polish, consistent flat shading, no 3D rendering",
    negative:
      "photorealistic, 3D render, live action, real human, photograph, text, letters, words, watermark, logo, gradient noise, messy lines, deformed, extra limbs, morphing, flicker, blurry",
  },
  {
    id: "anime",
    name: "Anime Cel Shaded",
    description: "Vibrant anime-inspired cel shading with dynamic poses and speed lines.",
    imagePrompt:
      "vibrant anime-inspired cel-shaded cartoon illustration, clean line art, dynamic expressive pose, crisp two-tone shading, bright saturated colours, detailed painted background, energetic composition",
    motionPrompt:
      "dynamic anime-style animation, expressive reactions, speed lines on fast moves, smooth sakuga-like character motion, consistent line art",
    negative:
      "photorealistic, live action, real human, photograph, 3D render, text, letters, words, watermark, logo, deformed, extra limbs, morphing face, flicker, blurry",
  },
  {
    id: "clay",
    name: "Claymation",
    description: "Handmade clay / stop-motion look with tactile textures and miniature sets.",
    imagePrompt:
      "claymation stop-motion style, handmade plasticine characters with visible fingerprints texture, miniature handcrafted set, soft studio lighting, tilt-shift depth of field, charming tactile materials",
    motionPrompt:
      "stop-motion claymation animation feel, tactile clay movement, charming slightly stepped motion, consistent clay characters",
    negative:
      "photorealistic human, live action, photograph, text, letters, words, watermark, logo, deformed, extra limbs, morphing, flicker, blurry",
  },
  {
    id: "retro",
    name: "Retro Saturday-Morning",
    description: "Punchy retro TV-cartoon energy: thick outlines, saturated colours, painted backgrounds.",
    imagePrompt:
      "retro Saturday-morning TV cartoon style, thick ink outlines, punchy saturated colours, painted gouache backgrounds, exaggerated expressions, playful 90s animation energy, clean character design",
    motionPrompt:
      "classic TV cartoon animation, exaggerated squash and stretch, zippy smears on fast actions, bouncy timing, consistent outlines",
    negative:
      "photorealistic, live action, real human, photograph, 3D render, text, letters, words, watermark, logo, deformed, extra limbs, morphing, flicker, blurry",
  },
];

/**
 * Original recurring cast. The appearance strings are the "character bible": they are
 * injected verbatim into every prompt, and each character gets a reference sheet per style
 * that is fed to the image model so faces and outfits stay consistent.
 */
const v = (voiceId: string, voiceName: string, speed = 1.05, stability = 0.4, style = 0.4) => ({ provider: "elevenlabs" as const, voiceId, voiceName, speed, stability, style });

/** Bump when the built-in looks change: stored edits made against an older revision are dropped. */
export const CHARACTER_REV = 2;

export const DEFAULT_CHARACTERS: Character[] = [
  {
    id: "ace",
    name: "Ace",
    role: "Main character",
    personality: "Calm, cool and quietly hilarious. Low-key confident, always dressed in all black, the one everyone asks about the fit.",
    appearance:
      "Ace: tall, lanky; round deep-brown head with dot eyes under long dirty-blonde twists (dark roots) that fall to his brows at the front and past his chin at the sides; fitted black tee with a tonal black print, black leather studded belt with a big silver buckle, silver watch and chunky silver bracelet, black distressed skinny jeans stacked over black suede shearling boots with small silver charms",
    references: {},
    builtIn: true,
    rev: CHARACTER_REV,
    spec: { skinTone: "#4A2E20", hairStyle: "twists", hairColor: "#C9A46A", browColor: "#2A1A12", top: "tee", topColor: "#141417", topColor2: "#141417", accentColor: "#2A2A30", bottom: "stacked_jeans", bottomColor: "#1B1B20", shoes: "shearling_boots", shoeColor: "#18181B", soleColor: "#222226", accessories: ["studded_belt", "watch", "bracelet"], metal: "silver", bodyType: "lanky", limbColor: "#1D1620" },
    voice: v("2MAQuQhwiBm56sIYy4Qz", "main (cloned)", 1.0, 0.5, 0.3),
  },
  {
    id: "dre",
    name: "Dre",
    role: "Main character (alternate lead)",
    personality: "Warm, upbeat and a little extra. Talks fast when he's hyped, loves olive, cream and gold, the friend who always knows where a piece came from.",
    appearance:
      "Dre: average build; round medium-brown head with dot eyes; thick dark-brown shoulder-length dreads swept back off his face, with a few gold cuffs; olive corduroy overshirt open over a cream tee, gold chain and rings, loose dark-wash baggy jeans, cream chunky sneakers with brown accents",
    references: {},
    builtIn: true,
    rev: CHARACTER_REV,
    spec: { skinTone: "#7A4A2C", hairStyle: "dreads", hairColor: "#2B1C14", browColor: "#1E140E", top: "overshirt", topColor: "#55603D", innerColor: "#EFE7D6", accentColor: "#EFE7D6", bottom: "baggy_jeans", bottomColor: "#2F3A4E", shoes: "chunky", shoeColor: "#EDE5D3", shoeColor2: "#7A5232", soleColor: "#F4EFE4", accessories: ["chain", "rings"], metal: "gold", bodyType: "average" },
    voice: { ...v("2MAQuQhwiBm56sIYy4Qz", "main (cloned), shifted", 0.97, 0.4, 0.4), pitch: -1.5, shiftFormants: true },
  },
  // Background extras: they fill scenes (crowds, a band, a runway, staff) but never speak and are never the focus.
  {
    id: "rocker",
    name: "Rocker",
    role: "Background extra (never speaks)",
    personality: "A scruffy indie-rock musician: shaggy hair, leather jacket, skinny black jeans and boots.",
    appearance: "Rocker: slim; shaggy dark hair; black leather jacket over a white tee; skinny black jeans; worn black boots; silver rings",
    references: {},
    builtIn: true,
    extra: true,
    rev: CHARACTER_REV,
    spec: { skinTone: "#E8C3A4", hairStyle: "messy", hairColor: "#1C1412", top: "leather_jacket", topColor: "#141416", innerColor: "#EDEBE6", bottom: "stacked_jeans", bottomColor: "#1A1A1F", shoes: "boots", shoeColor: "#1E1A18", accessories: ["rings"], metal: "silver", bodyType: "slim" },
  },
  {
    id: "model",
    name: "Model",
    role: "Background extra (never speaks)",
    personality: "A runway model: serious face, buzz cut, sharp all-black look.",
    appearance: "Model: tall and slim; buzz cut; black knit sweater; slim black trousers; black boots",
    references: {},
    builtIn: true,
    extra: true,
    rev: CHARACTER_REV,
    spec: { skinTone: "#8A5636", hairStyle: "buzz", hairColor: "#141010", top: "sweater", topColor: "#17171A", bottom: "stacked_jeans", bottomColor: "#121215", shoes: "boots", shoeColor: "#151517", bodyType: "tall" },
  },
  {
    id: "shopper",
    name: "Shopper",
    role: "Background extra (never speaks)",
    personality: "An everyday guy out shopping: grey hoodie, baggy jeans, white sneakers, cap.",
    appearance: "Shopper: average build; grey hoodie; light baggy jeans; white sneakers; black cap",
    references: {},
    builtIn: true,
    extra: true,
    rev: CHARACTER_REV,
    spec: { skinTone: "#C68B5E", hairStyle: "spiky", hairColor: "#21160F", top: "hoodie", topColor: "#8B8D92", bottom: "baggy_jeans", bottomColor: "#8FA7C6", shoes: "runners", shoeColor: "#F2F0EA", shoeColor2: "#D9D6CF", accessories: ["cap"], hatColor: "#18181B" },
  },
  {
    id: "worker",
    name: "Warehouse worker",
    role: "Background extra (never speaks)",
    personality: "A friendly warehouse worker: navy windbreaker, cargo pants, runners, cap.",
    appearance: "Warehouse worker: stocky; navy windbreaker; grey cargo pants; dark runners; navy cap",
    references: {},
    builtIn: true,
    extra: true,
    rev: CHARACTER_REV,
    spec: { skinTone: "#F0CFB0", hairStyle: "slick", hairColor: "#4A2E1A", top: "windbreaker", topColor: "#1F2A44", topColor2: "#2C3A5C", accentColor: "#C9CED8", bottom: "cargo", bottomColor: "#5A5D63", shoes: "runners", shoeColor: "#2A2A30", shoeColor2: "#5A5D63", accessories: ["cap"], hatColor: "#1F2A44", bodyType: "stocky" },
  },
];

export const TOPICS: Record<Category, string[]> = {
  educational: [
    "What is Litbuy?",
    "How does Litbuy work?",
    "How to order products through Litbuy",
    "How to find products to order",
    "How warehouse storage works",
    "What QC (quality control) pictures are",
    "How international shipping works",
    "How to get started with Litbuy",
  ],
  entertaining: [
    "Things you didn't know you could order from China",
    "How people find interesting clothing online",
    "Things I wish I knew before ordering from China",
    "Common mistakes beginners make",
    "The journey of a package from China to your door",
    "How people discover unique products",
    "Shopping challenge: building a full fit from scratch",
  ],
  promotional: [
    "Why people use Litbuy",
    "Reasons to try Litbuy",
    "How to get started in 3 steps",
    "Interesting product discoveries",
    "The benefits of using a shopping agent",
    "Why you should create a Litbuy account",
  ],
};

export const HOOK_ARCHETYPES = [
  "curiosity gap (tease the payoff, reveal later)",
  "bold surprising statement",
  "relatable pain point / mistake",
  "POV scenario",
  "question that challenges an assumption",
  "mini-story cold open mid-action",
  "countdown / list promise",
  "before vs after reveal",
];

/**
 * Image-to-video models reachable through fal.ai. Ids and durations are from the fal model
 * pages (checked Dec 2026). Prices are list estimates for the cost preview only.
 */
export const VIDEO_MODELS: VideoModelInfo[] = [
  {
    id: "fal-ai/kling-video/v3/pro/image-to-video",
    label: "Kling 3.0 Pro",
    durations: [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    notes: "Strong full-body character motion and camera moves. Recommended default.",
    pricePerSecond: 0.112,
  },
  {
    id: "bytedance/seedance-2.0/image-to-video",
    label: "Seedance 2.0",
    durations: [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    notes: "Top of image-to-video leaderboards; excellent identity retention from the first frame.",
    pricePerSecond: 0.3,
  },
  {
    id: "fal-ai/veo3.1/image-to-video",
    label: "Google Veo 3.1",
    durations: [4, 6, 8],
    notes: "Premium quality and lighting; 4/6/8 second clips only.",
    pricePerSecond: 0.2,
  },
];

export const IMAGE_MODELS = [
  { id: "fal-ai/nano-banana-pro/edit", t2i: "fal-ai/nano-banana-pro", label: "Nano Banana Pro (Gemini 3 Pro Image)", notes: "Best multi-reference character consistency." },
  { id: "fal-ai/bytedance/seedream/v4/edit", t2i: "fal-ai/bytedance/seedream/v4/text-to-image", label: "Seedream 4", notes: "Up to 10 reference images, strong stylization." },
];

/** Recommended ElevenLabs voices that sound like social creators (ids from the public library). */
export const RECOMMENDED_VOICES = [
  { id: "TX3LPaxmHKxFdv7VOQHJ", name: "Liam: energetic social-media creator", gender: "male" },
  { id: "cgSgspJ2msm6clMCkdW9", name: "Jessica: playful, bright, warm", gender: "female" },
  { id: "FGY2WhTYpPnrIDTdsKH5", name: "Laura: enthusiastic, quirky", gender: "female" },
  { id: "iP95p4xoKVk53GoZ742B", name: "Chris: charming, down-to-earth", gender: "male" },
  { id: "IKne3meq5aSn9XLyUdCD", name: "Charlie: deep, energetic (AU)", gender: "male" },
  { id: "hpp4J3VqNfWAUOO0d1Us", name: "Bella: bright, warm", gender: "female" },
  { id: "bIHbv24MWmeRgasZH58o", name: "Will: relaxed optimist", gender: "male" },
];

export const OPENAI_VOICES = ["alloy", "ash", "ballad", "coral", "echo", "fable", "nova", "onyx", "sage", "shimmer", "verse"];

export function styleById(id: string): AnimationStyle {
  return STYLES.find((s) => s.id === id) ?? STYLES[0];
}

export function videoModelById(id: string): VideoModelInfo {
  return VIDEO_MODELS.find((m) => m.id === id) ?? VIDEO_MODELS[0];
}
