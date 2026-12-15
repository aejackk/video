// Script writer for the Blender (real 3D animation) engine. The writer produces a story with
// acts, spoken dialogue per character, and a stage plan per scene that uses ONLY the sets,
// marks, actions, props and camera moves the engine actually implements.
import { z } from "zod";
import type { Character, Scene, Script, Stage } from "../../shared/types.js";
import { HOOK_ARCHETYPES } from "../catalog.js";
import { getBrand, getCharacters, getSettings } from "../config.js";
import { ACTION_NOTES, describeSpec, manifest, SET_DESCRIPTIONS, sanitizeStage } from "../engine3d.js";
import { generateJson } from "../providers/llm.js";
import { blankScene, buildSystemPrompt, checkCompliance, type ScriptRequest, WORD_BUDGET } from "./script.js";

const TRANSITIONS = ["cut", "whip", "zoom", "slide", "circle", "fade", "wipe", "pixel", "radial"] as const;
const BRAND_MOMENTS = ["none", "device-popup", "logo-reveal"] as const;

export function schemas() {
  const m = manifest();
  const e = <T extends string>(xs: T[]) => z.enum(xs as [T, ...T[]]);
  const Line = z.object({
    speaker: z.string().describe('"narrator" or a cast id'),
    text: z.string().describe("Exactly what is said. Short, natural, spoken."),
    emotion: e(m.emotions),
  });
  const Beat = z.object({
    actor: z.string(),
    action: e(m.actions),
    t0: z.number().describe("start as a fraction 0-1 of the scene"),
    t1: z.number().describe("end as a fraction 0-1 of the scene"),
    target: z.string().describe("mark/seat/actor/prop id the action goes to or aims at, or empty"),
    prop: z.string().describe("prop id used by the action, or empty"),
    emotion: z.string().describe("emotion during this beat, or empty"),
  });
  const Stage = z.object({
    set: e(Object.keys(m.sets)),
    timeOfDay: e(m.timeOfDay),
    actors: z.array(z.object({ id: z.string(), mark: z.string(), emotion: e(m.emotions), holding: z.string().describe("prop id or empty") })),
    props: z.array(z.object({ id: z.string(), type: e(m.props), at: z.string().describe("surface, mark or actor id"), appearAt: z.number().describe("-1 = visible from the start, else fraction 0-1 when it appears"), label: z.string().optional().describe("wordmark on the prop's tag or sign") })),
    beats: z.array(Beat),
    camera: z.object({ shot: e(m.shots), move: e(m.moves), subjects: z.array(z.string()), target: z.string().describe("prop/mark to frame on for inserts, or empty"), angle: z.enum(["front", "left", "right", "behind"]), aim: z.number().optional().describe("height on the subject to aim at, 0 feet - 1 head top (0.3 = knees)"), frame: z.number().optional().describe("frame height in metres, overrides the shot size") }),
    screen: z.enum(["brand", "neutral"]).describe("brand = phones/laptops/TVs show the Litbuy logo card"),
    signage: z.string().optional().describe("logo/name on the set's own signs and backdrop"),
    dressing: z.string().optional().describe("set dressing variant, e.g. virginia_creeper (boutique rails of puffers, camo knits, bondage trousers)"),
  });
  const Scene = z.object({
    description: z.string().describe("One or two sentences: what the viewer sees and why it matters to the story."),
    act: z.enum(["beginning", "middle", "end"]),
    lines: z.array(Line),
    estDuration: z.number(),
    stage: Stage,
    transitionIn: z.enum(TRANSITIONS),
    sfx: z.string(),
    emphasis: z.array(z.string()),
    onScreenText: z.string(),
    brandMoment: z.enum(BRAND_MOMENTS),
  });
  return z.object({
    title: z.string(),
    logline: z.string(),
    acts: z.object({ beginning: z.string(), middle: z.string(), end: z.string() }),
    hookArchetype: z.string(),
    hookText: z.string().describe("On-screen hook text, max 6 words."),
    thumbnailText: z.string(),
    cta: z.string(),
    caption: z.string(),
    hashtags: z.array(z.string()),
    musicPrompt: z.string(),
    branded: z.boolean().optional(),
    wardrobe: z.record(z.string(), z.record(z.string(), z.any())).optional(),
    titleCards: z.boolean().optional(),
    scenes: z.array(Scene),
  });
}

type Out = z.infer<ReturnType<typeof schemas>>;

function engineGuide(cast: Character[]): string {
  const m = manifest();
  const sets = Object.entries(m.sets)
    .map(([id, s]) => `- ${id}: ${SET_DESCRIPTIONS[id] ?? id}. marks: ${s.marks.join(", ")}${s.seats.length ? `; seats: ${s.seats.join(", ")}` : ""}; surfaces: ${s.surfaces.join(", ")}`)
    .join("\n");
  const actions = m.actions.map((a) => (ACTION_NOTES[a] ? `${a} (${ACTION_NOTES[a]})` : a)).join(", ");
  return `## The 3D engine (Blender): you are also the director
Every scene is staged in a real 3D set with rigged characters. Use ONLY these building blocks.

SETS (with named marks where characters stand, seats, and surfaces where props can sit):
${sets}

ACTIONS: ${actions}
EMOTIONS: ${m.emotions.join(", ")}
PROPS (type names): ${m.props.join(", ")}
SHOTS: ${m.shots.join(", ")}
CAMERA MOVES: ${m.moves.join(", ")}
TIME OF DAY: ${m.timeOfDay.join(", ")}

CAST (3D models already exist; outfits are fixed):
${cast.map((c) => `- ${c.id}: ${c.name}, ${c.role}. ${c.personality} Wears: ${describeSpec(c)}.`).join("\n")}
${cast.some((c) => c.extra) ? "- BACKGROUND EXTRAS never speak and are never the focus: put them behind or beside the main character to fill a scene (a crowd, a band, a runway, shop or warehouse staff), give them simple beats, and keep camera.subjects on the main character.\n" : ""}
Staging rules:
- stage.actors lists every cast member visible in the scene with a starting mark (or seat) from that set. 1-3 actors per scene.
- Beats are the physical acting, timed as fractions of the scene (t0..t1 between 0 and 1). Give each visible actor 1-4 beats. Speakers should talk/gesture while speaking and REACT when others speak (nod, shocked, laugh, cross_arms...). Leave no one frozen.
- Props: declare every prop the scene uses with a unique id (e.g. "box1", "sneaker1"). A package delivered mid-scene gets appearAt. For an unboxing: a package prop + a sneaker/hoodie_folded prop with appearAt ≈ the unbox_reveal beat, open_box then unbox_reveal.
- Phones appear in hand automatically for use_phone/scroll_phone; with screen "brand" they show the ${getBrand().name} logo card (never invented UI text).
- Camera: vary shot sizes and moves across scenes (wide establishing, medium two_shot, close_up reactions, insert on a prop, low_angle hero, over_shoulder, top_down on unboxing). camera.subjects = who the shot is about.
- Keep scenes physically possible: walk_to before acting somewhere else; don't put two actors on one mark.`;
}

/** The writer's full brief: brand rules, dialogue rules and the engine's building blocks. Shared by
 * the API writer and by Claude Code (`npm run studio -- guide`), so both follow the same rules. */
/** The one character allowed to speak (settings → dialogue), if any. When a video's cast leaves that
 * character out and has another lead (a non-extra) instead, that lead is the one who talks. */
export function soleSpeaker(castIds?: string[]): Character | null {
  const id = getSettings().dialogue?.onlySpeaker;
  if (!id) return null;
  const all = getCharacters();
  if (castIds?.length && !castIds.includes(id)) {
    const lead = castIds.map((c) => all.find((x) => x.id === c)).find((c) => c && !c.extra);
    if (lead) return lead;
  }
  return all.find((c) => c.id === id) || null;
}

function dialogueRule(castIds?: string[]): string {
  const only = soleSpeaker(castIds);
  if (!only) return "- Characters TALK on camera with their own voices. Mix in-character dialogue with optional short narrator lines (speaker \"narrator\"). At least half the spoken words are character dialogue.";
  return `- ONLY ${only.name} (speaker "${only.id}") TALKS. Every line, including the hook and the CTA, is his, in his own voice. There is no narrator.
- Every other character NEVER speaks: they act it out (react, nod, shake_head, laugh, shocked, point, celebrate, thumbs_up...). ${only.name} can talk to them, about them or straight to camera.
- Put ${only.name} on screen in most scenes. When he is off screen, his line plays as a voice-over.`;
}

export function studioSystemPrompt(castList: Character[]): string {
  const brand = getBrand();
  return `${buildSystemPrompt(brand)
    .replace(/Your output feeds AI image \+ video generators[^\n]*/, "Your output drives a real 3D animation engine, so staging must be concrete and use only its building blocks.")
    .replace(/- Characters never speak on camera[^\n]*\n/, "")}

## Dialogue (this format has lip-synced characters)
${dialogueRule(castList.map((c) => c.id))}
- Every line is short (max ~14 words), sounds like real people talking, and fits the character's personality.
- The very first line is the hook (first 1-3 seconds).
- The story has a real arc: BEGINNING (setup + problem/curiosity), MIDDLE (discovery/attempt/twist with ${brand.name}), END (payoff + CTA). Fill "acts" and tag each scene's act.

## Video formats (pick ONE per video and say which in "hookArchetype")
Every video is a little story the viewer is part of, never a list of facts read at them.
1. HOW-TO STORY: the main character walks the viewer through doing something on ${brand.name} (submitting a product, checking QC photos, combining items into one parcel, choosing a shipping line, tracking a parcel) by doing it himself. Each step is its own scene, numbered out loud ("Step one…", "Now step two…"), and we SEE him do it (phone, laptop, warehouse, QC table, doorstep). Start from a relatable problem; end on the payoff (the parcel at the door, the fit on).
2. FIT BREAKDOWN: he explains a clothing piece or a whole outfit like a stylist talking to a friend: how it should fit, what to pair it with, the detail that makes it (stack, drape, proportions, texture, hardware, colour match), a common mistake to avoid. Show each point on him (show_item, pointing at the piece, a turn for the mirror). Then bring in ${brand.name} naturally as how he got it or how to check it (e.g. checking the QC photos for the colour or the stitching before it ships), using only verified facts.
Keep it interactive. Talk to the viewer as "you" and use at least TWO of these:
- a direct question ("Be honest, do you stack your jeans?");
- a "pause and look" moment;
- "save this for your next order";
- a comment prompt ("Comment which step you didn't know");
- a callback to the hook at the end.
Style advice is opinion, so keep it general and never claim anything about ${brand.name} beyond the verified facts.

${engineGuide(castList)}`;

}

export async function writeStudioScript(req: ScriptRequest): Promise<Script> {
  const brand = getBrand();
  const all = getCharacters();
  const cast = all.filter((c) => req.castIds.includes(c.id));
  const castList = cast.length ? cast : all.slice(0, 3);
  const budget = WORD_BUDGET[req.duration];
  const hook = req.brief?.hookArchetype ?? HOOK_ARCHETYPES[Math.floor(Math.random() * HOOK_ARCHETYPES.length)];
  const cta = req.brief?.ctaVariant ?? brand.ctaOptions[Math.floor(Math.random() * brand.ctaOptions.length)];

  const system = studioSystemPrompt(castList);
  const user = `Write and stage a ${req.duration}-second 3D cartoon video.

TOPIC: ${req.topic}
CATEGORY: ${req.category}
USE THESE CAST IDS: ${castList.map((c) => c.id).join(", ")}
LENGTH: ${budget.words[0]}-${budget.words[1]} spoken words total across ${Math.max(3, budget.scenes[0] - 2)}-${budget.scenes[1] - 2} scenes (about 2.7 words per second). Each scene is 2.5-6 seconds.
HOOK ARCHETYPE: ${hook}
CTA DIRECTION: ${cta}
${req.brief?.storyline ? `STORYLINE TO FOLLOW: ${req.brief.storyline}\n` : ""}${req.brief?.environments?.length ? `PREFERRED SETS: ${req.brief.environments.join("; ")}\n` : ""}${req.extraDirection ? `EXTRA DIRECTION FROM THE PRODUCER: ${req.extraDirection}\n` : ""}${req.avoid?.length ? `ALREADY USED ON THE CHANNEL (be fresh): ${req.avoid.slice(0, 25).join(" | ")}\n` : ""}
hashtags: 5-8 relevant lowercase tags without '#'. Include ${brand.name.toLowerCase()}.`;

  const out = await generateJson<Out>({ system, user, schema: schemas() as z.ZodType<Out>, label: "script-3d" });
  return normalizeStudioScript(out, castList.map((c) => c.id));
}

export function normalizeStudioScript(out: Out, castIds: string[], fixes?: string[]): Script {
  const valid = new Set([...castIds, ...getCharacters().map((c) => c.id)]);
  let lastSet = "bedroom";
  const speakerFixes: string[] = [];
  const scenes = out.scenes.map((s, i) => {
    const actorIds = [...new Set(s.stage.actors.map((a) => a.id).filter((id) => valid.has(id)))];
    const raw: Partial<Stage> = {
      ...s.stage,
      actors: s.stage.actors.map((a) => ({ id: a.id, mark: a.mark, emotion: a.emotion, holding: a.holding || undefined })),
      props: s.stage.props.map((p) => ({ id: p.id, type: p.type, at: p.at, appearAt: p.appearAt < 0 ? undefined : p.appearAt })),
      beats: s.stage.beats.map((b) => ({ ...b, target: b.target || undefined, prop: b.prop || undefined, emotion: b.emotion || undefined })),
      camera: { ...s.stage.camera, target: s.stage.camera.target || undefined },
    };
    const { stage, fixes: f } = sanitizeStage(raw, actorIds, lastSet);
    if (fixes) fixes.push(...f.map((x) => `Scene ${i + 1}: ${x}`));
    lastSet = stage.set;
    const only = soleSpeaker(castIds);
    const lines = s.lines
      .filter((l) => l.text.trim())
      .map((l) => {
        let speaker = l.speaker === "narrator" || valid.has(l.speaker) ? l.speaker : "narrator";
        if (only && speaker !== only.id) {
          speakerFixes.push(`Scene ${i + 1}: only ${only.name} talks, so "${l.text.trim().slice(0, 40)}" (${speaker}) was given to ${only.name}. Rewrite it for him or turn it into acting.`);
          speaker = only.id;
        }
        return { speaker, text: l.text.trim(), emotion: l.emotion };
      });
    return studioScene({
      narration: lines.map((l) => l.text).join(" "),
      estDuration: s.estDuration,
      visual: s.description,
      characters: actorIds,
      lines,
      stage,
      transitionIn: i === 0 ? "cut" : s.transitionIn,
      sfx: s.sfx,
      emphasis: s.emphasis.slice(0, 3),
      onScreenText: s.onScreenText?.trim() || "",
      brandMoment: i === 0 && s.brandMoment === "device-popup" ? "none" : s.brandMoment,
    });
  });
  const script: Script = {
    title: out.title,
    logline: out.logline,
    acts: out.acts,
    hookArchetype: out.hookArchetype,
    hookText: out.hookText,
    thumbnailText: out.thumbnailText,
    cta: out.cta,
    caption: out.caption,
    hashtags: out.hashtags.map((h) => h.replace(/^#/, "").replace(/\s+/g, "").toLowerCase()).filter(Boolean),
    musicPrompt: out.musicPrompt,
    ...(out.branded === false ? { branded: false } : {}),
    ...(out.wardrobe ? { wardrobe: out.wardrobe } : {}),
    ...(out.titleCards ? { titleCards: true } : {}),
    scenes,
  };
  script.warnings = [...checkCompliance(script), ...speakerFixes];
  return script;
}

/**
 * Parse a hand-written studio script (e.g. written by Claude Code). Optional fields get the same
 * defaults the API writer would have filled; everything else is checked against the engine schema.
 */
export function parseStudioScript(raw: unknown): { ok: true; out: Out } | { ok: false; errors: string[] } {
  const r = structuredClone(raw ?? {}) as Record<string, any>;
  const str = (o: Record<string, any>, k: string, d = "") => { if (o[k] == null) o[k] = d; };
  for (const k of ["logline", "hookArchetype", "thumbnailText", "cta", "caption", "musicPrompt"]) str(r, k);
  if (r.hookText == null) r.hookText = "";
  r.acts ??= { beginning: "", middle: "", end: "" };
  r.hashtags ??= [];
  const acts = ["beginning", "middle", "end"];
  for (const [i, sc] of (Array.isArray(r.scenes) ? r.scenes : []).entries()) {
    if (!sc || typeof sc !== "object") continue;
    str(sc, "description"); str(sc, "sfx"); str(sc, "onScreenText");
    sc.act ??= acts[Math.min(2, Math.floor((i / Math.max(1, r.scenes.length)) * 3))];
    sc.transitionIn ??= i === 0 ? "cut" : "whip";
    sc.emphasis ??= [];
    sc.brandMoment ??= "none";
    sc.lines ??= [];
    for (const l of sc.lines) if (l && typeof l === "object") l.emotion ??= "happy";
    sc.estDuration ??= Math.max(2.5, ((sc.lines as { text?: string }[]).map((l) => l?.text ?? "").join(" ").split(/\s+/).filter(Boolean).length) / 2.7 + 0.6);
    const st = (sc.stage ??= {});
    st.timeOfDay ??= "day";
    st.screen ??= "brand";
    st.props ??= [];
    st.beats ??= [];
    st.actors ??= [];
    for (const a of st.actors) if (a && typeof a === "object") { a.mark ??= ""; a.emotion ??= "happy"; a.holding ??= ""; }
    for (const p of st.props) if (p && typeof p === "object") { p.at ??= "floor"; p.appearAt ??= -1; }
    for (const b of st.beats) if (b && typeof b === "object") { b.target ??= ""; b.prop ??= ""; b.emotion ??= ""; }
    const cam = (st.camera ??= {});
    cam.shot ??= "medium"; cam.move ??= "static"; cam.subjects ??= []; cam.target ??= ""; cam.angle ??= "front";
  }
  const res = schemas().safeParse(r);
  if (res.success) return { ok: true, out: res.data as Out };
  return { ok: false, errors: res.error.issues.map((x) => `${x.path.join(".") || "(root)"}: ${x.message}`) };
}

/** A scene for the 3D engine, with the AI-only description fields derived from the stage. */
export function studioScene(partial: Partial<Scene>): Scene {
  const sc = blankScene({ cameraFx: "none", ...partial });
  syncDerivedFields(sc);
  return sc;
}

/** Keep the human-readable fields (environment, camera, actions) in step with the stage. */
export function syncDerivedFields(sc: Scene): void {
  const st = sc.stage;
  if (!st) return;
  sc.narration = (sc.lines ?? []).map((l) => l.text).join(" ");
  sc.characters = st.actors.map((a) => a.id);
  sc.environment = `${st.set.replace(/_/g, " ")} (${st.timeOfDay})`;
  sc.camera = `${st.camera.shot.replace(/_/g, " ")}, ${st.camera.move.replace(/_/g, " ")}`;
  sc.props = st.props.map((p) => p.type);
  sc.characterActions = st.beats.map((b) => `${b.actor} ${b.action.replace(/_/g, " ")}${b.target ? ` → ${b.target}` : ""}`).join("; ");
  sc.cameraFx = "none";
}

/** An empty, valid 3D scene to start a hand-written script from. */
export function blankStudioScene(castIds: string[]): Scene {
  const ids = castIds.slice(0, 2);
  const { stage } = sanitizeStage({ set: "bedroom", timeOfDay: "golden", actors: ids.map((id) => ({ id })), beats: [], props: [], camera: { shot: ids.length > 1 ? "two_shot" : "medium", move: "push_in" } }, ids);
  return studioScene({
    transitionIn: "cut",
    visual: "",
    stage,
    lines: [{ speaker: ids[0] ?? "narrator", text: "", emotion: "happy" }],
  });
}
