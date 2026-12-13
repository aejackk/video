import { z } from "zod";
import type { BatchBrief, BrandKit, Category, Character, DurationTarget, Project, Scene, Script } from "../../shared/types.js";
import { HOOK_ARCHETYPES, styleById } from "../catalog.js";
import { getBrand, getCharacters } from "../config.js";
import { generateJson } from "../providers/llm.js";
import { newId } from "../store.js";

const TRANSITIONS = ["cut", "whip", "zoom", "slide", "circle", "fade", "wipe", "pixel", "radial"] as const;
const CAMERA_FX = ["none", "push-in", "pull-out", "punch-in", "pan-left", "pan-right", "shake"] as const;
const BRAND_MOMENTS = ["none", "device-popup", "logo-reveal"] as const;

const SceneSchema = z.object({
  narration: z.string().describe("Exact voiceover words for this scene. 1-2 short spoken sentences."),
  estDuration: z.number().describe("Estimated seconds of narration (2.5-5)."),
  visual: z.string().describe("Detailed description of the frame: composition, subject placement, foreground/background, lighting, mood."),
  characters: z.array(z.string()).describe("Cast ids visible in the scene."),
  characterActions: z.string().describe("What each character physically DOES during the shot, acting out the narration."),
  expressions: z.string().describe("Facial expressions and how they change during the shot."),
  camera: z.string().describe("Shot type + camera move for the animation model, e.g. 'low-angle medium shot, slow dolly-in'."),
  environment: z.string().describe("Specific animated location and set dressing."),
  props: z.array(z.string()),
  animation: z.string().describe("Motion instructions for the image-to-video model: who moves, how, timing, secondary motion, effects."),
  transitionIn: z.enum(TRANSITIONS),
  cameraFx: z.enum(CAMERA_FX),
  sfx: z.string().describe("Short sound-effect cue or empty string."),
  emphasis: z.array(z.string()).describe("1-2 words from the narration to highlight in captions."),
  onScreenText: z.string().describe("Optional sticker text of at most 4 words, or empty string."),
  brandMoment: z.enum(BRAND_MOMENTS),
});

const ScriptSchema = z.object({
  title: z.string(),
  logline: z.string(),
  hookArchetype: z.string(),
  hookText: z.string().describe("On-screen hook text, max 6 words."),
  thumbnailText: z.string().describe("Thumbnail text, max 5 words."),
  cta: z.string(),
  caption: z.string().describe("Social caption, 1-3 short lines, no hashtags, no link."),
  hashtags: z.array(z.string()),
  musicPrompt: z.string().describe("Instrumental music direction: genre, tempo, mood, instruments."),
  scenes: z.array(SceneSchema),
});

type ScriptOut = z.infer<typeof ScriptSchema>;

export const WORD_BUDGET: Record<DurationTarget, { words: [number, number]; scenes: [number, number] }> = {
  15: { words: [32, 40], scenes: [4, 6] },
  30: { words: [66, 80], scenes: [7, 10] },
  45: { words: [100, 120], scenes: [10, 13] },
  60: { words: [135, 160], scenes: [13, 17] },
};

const CATEGORY_GUIDE: Record<Category, string> = {
  educational:
    "EDUCATIONAL: teach one thing clearly. Make the process visual: every step is acted out by the characters in a distinct location. Viewers should finish feeling 'oh, that's easy'.",
  entertaining:
    "ENTERTAINING: lead with story, comedy and surprise. Use a mini character arc (want → obstacle → discovery → payoff). Litbuy appears naturally as the tool that makes the payoff possible, around the middle or later.",
  promotional:
    "PROMOTIONAL: persuasive but never salesy. Show the benefits through a character's experience rather than listing features. Make signing up feel like the obvious next step.",
};

function castBlock(cast: Character[]): string {
  return cast.map((c) => `- id "${c.id}": ${c.name}, ${c.role}. Personality: ${c.personality}. Look: ${c.appearance}`).join("\n");
}

export function buildSystemPrompt(brand: BrandKit): string {
  return `You are the head writer AND storyboard director of a hit animated short-form channel (TikTok, Instagram Reels, YouTube Shorts). The channel uses a recurring cast of original cartoon characters to make entertaining videos for people into fashion, sneakers, streetwear, accessories and shopping from China. The channel's goal is to get viewers to sign up for ${brand.name}, a shopping agent service.

You write the voiceover AND direct every animated shot. Your output feeds AI image + video generators, so visual fields must be concrete, filmable and specific.

## Verified facts about ${brand.name} (the ONLY product claims you may make)
${brand.facts.map((f) => `- ${f}`).join("\n")}
${(brand.offers ?? []).length ? `\n## Official offers (confirmed; you may mention these exact offers, tied to the link in bio, and no others)\n${brand.offers.map((o) => `- ${o}: for people who sign up through the link in bio.`).join("\n")}\n` : ""}${(brand.approvedNames ?? []).length ? `\n## Approved names (may be SAID as facts, e.g. fashion history; never shown as logos and never tied to what ${brand.name} sells)\n${(brand.approvedNames ?? []).map((n) => `- ${n}`).join("\n")}\n` : ""}
## Hard rules (never break)
- Never invent discounts, prices, percentages, delivery times, guarantees, promo codes, giveaways, rankings or any claim not in the verified facts.
- Never mention counterfeits, replicas, "reps", dupes, "1:1", or imply products are fakes of designer brands. Never name or depict real brands, logos or trademarks. Products are generic: "chunky retro sneakers", "oversized graphic hoodie", "silver chain".
- Never use these phrases: ${brand.bannedPhrases.join(", ")}.
- Do not describe readable text, letters or logos inside the artwork. App screens are described as "glowing shopping app interface with a grid of product photos" with no readable text. The real ${brand.name} logo is composited in the edit: set brandMoment to "device-popup" when a character is looking at ${brand.name} on a phone or laptop, and "logo-reveal" on the final CTA scene. Use device-popup 1-3 times per video, never on the hook scene.
- Characters never speak on camera (no lip-sync); the narrator speaks. Characters act, react, gesture and emote.

## Writing the narration
- Hook in the first 1-3 seconds: the first sentence is at most 8 words and creates instant curiosity or recognition. No greetings, no "In this video", no brand name in the hook.
- Conversational creator voice, like explaining to a friend. Contractions, short punchy sentences, occasional rhetorical questions. It must NOT sound like an ad or a press release.
- Simple words, one idea per sentence, natural transitions ("So here's the trick…", "Now watch this.", "And then?").
- Open loops: tease something early and pay it off later to keep people watching.
- Introduce ${brand.name} naturally as the thing that solves the character's problem, not as a sponsor read.
- End with a clear, friendly call to action to sign up (link in bio). Vary the wording between videos.
- Write numbers as words when spoken ("three steps"). No emojis or stage directions inside narration.

## Directing the animation (most important)
- SHOW, DON'T TELL. Characters act out exactly what the narrator says at that moment. If the narration says "you order it", we see a character tapping "order" on a phone and doing a happy dance.
- Every scene is a distinct shot. Vary shot types (wide establishing, medium, close-up reaction, over-the-shoulder, insert close-up of hands/phone/product, low-angle hero, top-down, dutch angle for comedy) and camera moves (dolly-in, orbit, crane up, whip pan, tracking, handheld bounce).
- Move between varied, vivid cartoon environments (cosy bedroom with LED strips, buzzing night market street, giant futuristic warehouse with conveyor belts, cargo plane cabin, container ship deck at sunset, doorstep on a rainy evening, etc.). Use visual metaphors and playful exaggeration (a mountain of boxes, a package surfing across the ocean).
- Character actions and expressions must be specific and change during the shot ("eyes widen, jaw drops, then a slow grin"). Use physical comedy, squash-and-stretch, anticipation.
- "animation" must describe motion over ~3-5 seconds: main action, secondary motion (hair, clothes, particles), camera move, and a clear end pose. One main action per shot; keep it achievable for an image-to-video model.
- Only use cast ids from the cast list. Each scene should usually feature 1-2 characters (background extras may be described generically). Keep each character's outfit exactly as in the character bible.
- transitionIn for scene 1 is "cut". Pick transitions that match the energy (whip for fast jumps, zoom into a screen, circle for reveals, fade for time passing). Don't use the same transition more than twice in a row.
- cameraFx is an extra edit-time move: punch-in for punchlines, shake for impacts, push-in for build-ups, none for already-dynamic shots.
- sfx: short concrete cues that sell the action ("cartoon whoosh", "cash-register ding", "cardboard thump", "camera shutter click"). Leave empty when nothing fits.
- Make the last scene a satisfying payoff with the CTA (brandMoment "logo-reveal").`;
}

export interface ScriptRequest {
  topic: string;
  category: Category;
  duration: DurationTarget;
  styleId: string;
  castIds: string[];
  extraDirection?: string;
  brief?: Partial<BatchBrief>;
  avoid?: string[];
}

export async function writeScript(req: ScriptRequest): Promise<Script> {
  const brand = getBrand();
  const all = getCharacters();
  const cast = all.filter((c) => req.castIds.includes(c.id));
  const castList = cast.length ? cast : all.slice(0, 3);
  const budget = WORD_BUDGET[req.duration];
  const style = styleById(req.styleId);
  const hook = req.brief?.hookArchetype ?? HOOK_ARCHETYPES[Math.floor(Math.random() * HOOK_ARCHETYPES.length)];
  const cta = req.brief?.ctaVariant ?? brand.ctaOptions[Math.floor(Math.random() * brand.ctaOptions.length)];

  const user = `Write a ${req.duration}-second animated video.

TOPIC: ${req.topic}
CATEGORY: ${CATEGORY_GUIDE[req.category]}
ANIMATION STYLE (locked for every shot): ${style.name}: ${style.description}

CAST (use these ids):
${castBlock(castList)}

LENGTH: ${budget.words[0]}-${budget.words[1]} spoken words total across ${budget.scenes[0]}-${budget.scenes[1]} scenes (about 2.7 words per second). Each scene's narration should take 2.5-5 seconds.
HOOK ARCHETYPE: ${hook}
CTA DIRECTION: ${cta}
${req.brief?.storyline ? `STORYLINE TO FOLLOW: ${req.brief.storyline}\n` : ""}${req.brief?.environments?.length ? `FEATURE THESE ENVIRONMENTS: ${req.brief.environments.join("; ")}\n` : ""}${req.extraDirection ? `EXTRA DIRECTION FROM THE PRODUCER: ${req.extraDirection}\n` : ""}${req.avoid?.length ? `ALREADY USED ON THE CHANNEL (do not reuse these hooks/titles; be fresh): ${req.avoid.slice(0, 25).join(" | ")}\n` : ""}
hashtags: 5-8 relevant lowercase tags without '#'. Include ${brand.name.toLowerCase()}.`;

  const out = await generateJson<ScriptOut>({ system: buildSystemPrompt(brand), user, schema: ScriptSchema, label: "script" });
  return normalizeScript(out, castList.map((c) => c.id));
}

export function blankScene(partial: Partial<Scene> = {}): Scene {
  return {
    id: newId(),
    narration: "",
    estDuration: 3,
    visual: "",
    characters: [],
    characterActions: "",
    expressions: "",
    camera: "medium shot, slow dolly-in",
    environment: "",
    props: [],
    animation: "",
    transitionIn: "whip",
    cameraFx: "none",
    sfx: "",
    emphasis: [],
    onScreenText: "",
    brandMoment: "none",
    keyframe: { status: "idle" },
    clip: { status: "idle" },
    sfxAudio: { status: "idle" },
    ...partial,
  };
}

export function normalizeScript(out: ScriptOut, castIds: string[]): Script {
  const valid = new Set([...castIds, ...getCharacters().map((c) => c.id)]);
  const scenes = out.scenes.map((s, i) =>
    blankScene({
      ...s,
      characters: s.characters.filter((c) => valid.has(c)),
      transitionIn: i === 0 ? "cut" : s.transitionIn,
      brandMoment: i === 0 && s.brandMoment === "device-popup" ? "none" : s.brandMoment,
      onScreenText: s.onScreenText?.trim() || "",
      emphasis: s.emphasis.slice(0, 3),
    }),
  );
  const script: Script = {
    title: out.title,
    logline: out.logline,
    hookArchetype: out.hookArchetype,
    hookText: out.hookText,
    thumbnailText: out.thumbnailText,
    cta: out.cta,
    caption: out.caption,
    hashtags: out.hashtags.map((h) => h.replace(/^#/, "").replace(/\s+/g, "").toLowerCase()).filter(Boolean),
    musicPrompt: out.musicPrompt,
    scenes,
  };
  script.warnings = checkCompliance(script);
  return script;
}

/**
 * Deterministic claim checker. Flags anything that looks like an invented offer or a
 * prohibited phrase so the producer reviews it before approving.
 */
export function checkCompliance(script: Script, brand = getBrand()): string[] {
  const warnings: string[] = [];
  const texts: [string, string][] = [
    ["Hook text", script.hookText],
    ["CTA", script.cta],
    ["Caption", script.caption],
    ...script.scenes.flatMap((s, i): [string, string][] => [
      [`Scene ${i + 1} narration`, s.narration],
      [`Scene ${i + 1} sticker`, s.onScreenText ?? ""],
    ]),
  ];
  const patterns: [RegExp, string][] = [
    [/\d+\s?%|\bpercent\b/i, "mentions a percentage (possible invented discount)"],
    [/[$€£¥]\s?\d|\d+\s?(dollars|bucks|usd|eur)\b/i, "mentions a price"],
    [/\b(guarantee[sd]?|risk[- ]free|100% safe)\b/i, "makes a guarantee"],
    [/\b(discount|coupon|promo|voucher|deal|sale|off your)\b/i, "mentions a discount or promotion"],
    [/\b(cheapest|lowest price|best price|number one|#1)\b/i, "makes a superlative claim"],
    [/\b(\d+|one|two|three|four|five|six|seven|ten)[- ](day|days|week|weeks)\b/i, "states a delivery time"],
    [/\b(replica|reps|fake|counterfeit|1:1|dupe|knock-?off)\b/i, "references counterfeit goods"],
    [/\b(nike|adidas|jordan|gucci|louis vuitton|balenciaga|supreme|prada|dior|yeezy|chanel|rolex)\b/i, "names a real brand"],
  ];
  const offers = [...(brand.offers ?? []), ...(brand.approvedNames ?? [])].map((o) => o.trim()).filter(Boolean);
  for (const [where, raw] of texts) {
    if (!raw) continue;
    // Confirmed offers are allowed verbatim; everything else is still checked.
    let text = raw;
    for (const o of offers) text = text.replace(new RegExp(o.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi"), " ");
    for (const [re, why] of patterns) if (re.test(text)) warnings.push(`${where} ${why}: "${raw.trim().slice(0, 90)}"`);
    for (const phrase of brand.bannedPhrases) {
      if (phrase && text.toLowerCase().includes(phrase.toLowerCase())) warnings.push(`${where} uses banned phrase "${phrase}"`);
    }
  }
  return [...new Set(warnings)];
}

export function scriptWordCount(s: Script): number {
  return s.scenes.reduce((n, sc) => n + sc.narration.split(/\s+/).filter(Boolean).length, 0);
}

// ---------------------------------------------------------------- batch planning

const BriefsSchema = z.object({
  briefs: z.array(
    z.object({
      topic: z.string(),
      category: z.enum(["educational", "entertaining", "promotional"]),
      hookArchetype: z.string(),
      storyline: z.string().describe("3-5 sentence storyline with a distinct premise and character arc."),
      castIds: z.array(z.string()),
      environments: z.array(z.string()),
      ctaVariant: z.string(),
    }),
  ),
});

export async function planBatch(opts: {
  count: number;
  categories: Category[];
  topics?: string[];
  duration: DurationTarget;
  existingTitles: string[];
  extraDirection?: string;
}): Promise<BatchBrief[]> {
  const brand = getBrand();
  const cast = getCharacters();
  const user = `Plan ${opts.count} different ${opts.duration}-second animated videos for the channel.

Categories to cover (spread evenly): ${opts.categories.join(", ")}.
${opts.topics?.length ? `Requested topics (use each, in order; fill the rest yourself): ${opts.topics.join(" | ")}` : "Choose the strongest topics yourself, e.g. what Litbuy is, how ordering works, QC photos, warehouse storage, international shipping, beginner mistakes, a package's journey, surprising things you can order from China, product discoveries, reasons to sign up."}

CAST:
${castBlock(cast)}

Hook archetypes to rotate through: ${HOOK_ARCHETYPES.join("; ")}.
CTA ideas (vary them; reword freely): ${brand.ctaOptions.join(" | ")}

Every brief must differ from the others in: hook archetype, storyline premise, which characters lead, environments (no environment repeated across briefs) and CTA wording.
${opts.existingTitles.length ? `Already published (avoid repeating): ${opts.existingTitles.slice(0, 40).join(" | ")}` : ""}
${opts.extraDirection ? `Producer direction: ${opts.extraDirection}` : ""}`;

  const out = await generateJson({ system: buildSystemPrompt(brand), user, schema: BriefsSchema, label: "batch-plan", effort: "medium" });
  const ids = new Set(cast.map((c) => c.id));
  return out.briefs.slice(0, opts.count).map((b) => ({ ...b, castIds: b.castIds.filter((c) => ids.has(c)) }));
}

export function projectAvoidList(projects: Project[]): string[] {
  return projects
    .filter((p) => p.script)
    .slice(0, 30)
    .map((p) => `${p.script!.title} (hook: ${p.script!.scenes[0]?.narration.slice(0, 60)})`);
}
