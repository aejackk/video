import type { AnimationStyle, Character, Scene } from "../../shared/types.js";

export function characterSheetPrompt(c: Character, style: AnimationStyle): string {
  return `${style.imagePrompt}. Official character model sheet for an original animated series. ${c.appearance}. Show the same character twice side by side: full-body front view and full-body three-quarter view, standing in a neutral friendly pose, plus a small expressive face close-up. Plain light grey studio background, even soft lighting, consistent proportions and colours. No text, no labels, no logos, no watermark.`;
}

export function keyframePrompt(scene: Scene, style: AnimationStyle, cast: Character[], refNames: string[], hasStyleRef: boolean): string {
  const refs = refNames.length
    ? `Reference images ${refNames.map((n, i) => `${i + 1} = ${n} model sheet`).join(", ")}${hasStyleRef ? `, ${refNames.length + 1} = style frame from the same episode` : ""}. Reproduce each character EXACTLY as in their model sheet: same face, hair, outfit, colours and proportions.`
    : hasStyleRef
      ? "Reference image 1 is a style frame from the same episode."
      : "";
  return [
    `${style.imagePrompt}.`,
    `Vertical 9:16 keyframe from an animated short.`,
    refs,
    `SCENE: ${scene.visual}`,
    `ENVIRONMENT: ${scene.environment}`,
    cast.length ? `CHARACTERS: ${cast.map((c) => c.appearance).join(" | ")}` : "",
    scene.characterActions ? `POSE / ACTION (first moment of the shot): ${scene.characterActions}` : "",
    scene.expressions ? `EXPRESSIONS: ${scene.expressions}` : "",
    scene.props.length ? `PROPS: ${scene.props.join(", ")}` : "",
    `CAMERA / FRAMING: ${scene.camera}`,
    hasStyleRef ? "Match the art style, rendering, lighting and colour grading of the style frame exactly." : "",
    "Composition: faces and the key action sit in the upper two-thirds; keep the lower third less busy for captions. Any phone or laptop screen shows a glowing shopping app with product photos but no readable text.",
    "No text, no letters, no logos, no watermarks, no captions, no speech bubbles.",
    scene.promptNotes ? `PRODUCER NOTES: ${scene.promptNotes}` : "",
  ]
    .filter(Boolean)
    .join("\n");
}

export function motionPrompt(scene: Scene, style: AnimationStyle): string {
  return [
    scene.animation,
    scene.characterActions ? `Acting: ${scene.characterActions}.` : "",
    scene.expressions ? `Expressions: ${scene.expressions}.` : "",
    `Camera: ${scene.camera}.`,
    `${style.motionPrompt}.`,
    "Keep every character's design, outfit and colours identical to the first frame. No new characters, no text, no logos. Characters do not talk; no lip-sync.",
    scene.promptNotes ? scene.promptNotes : "",
  ]
    .filter(Boolean)
    .join(" ");
}
