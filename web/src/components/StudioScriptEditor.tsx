import { useEffect, useMemo, useState } from "react";
import type { BrandMoment, Character, DialogueLine, Scene, Script, Stage, StageBeat, StageProp, TransitionType } from "../../../shared/types";
import { api, media, type Catalog, type ProjectWithMeta } from "../api";
import { Field, useAction, useLoad } from "../ui";

const TRANSITIONS: TransitionType[] = ["cut", "whip", "zoom", "slide", "circle", "fade", "wipe", "pixel", "radial"];
const MOMENTS: BrandMoment[] = ["none", "device-popup", "logo-reveal"];
const pretty = (s: string) => s.replace(/_/g, " ");

function Sel({ value, options, onChange, empty, style }: { value?: string; options: string[]; onChange: (v: string) => void; empty?: string; style?: React.CSSProperties }) {
  return (
    <select value={value ?? ""} onChange={(e) => onChange(e.target.value)} style={{ minWidth: 0, ...style }}>
      {empty !== undefined && <option value="">{empty}</option>}
      {options.map((o) => (
        <option key={o} value={o}>
          {pretty(o)}
        </option>
      ))}
    </select>
  );
}

function blankStage(cast: string[]): Stage {
  return { set: "bedroom", timeOfDay: "golden", actors: cast.slice(0, 2).map((id) => ({ id })), props: [], beats: [], camera: { shot: "medium", move: "push_in", subjects: cast.slice(0, 2) }, screen: "brand" };
}

function newScene(cast: string[], set?: string): Scene {
  const stage = blankStage(cast);
  if (set) stage.set = set;
  return {
    id: "",
    narration: "",
    estDuration: 3.5,
    visual: "",
    characters: stage.actors.map((a) => a.id),
    characterActions: "",
    expressions: "",
    camera: "",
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
    lines: [{ speaker: cast[0] ?? "narrator", text: "", emotion: "neutral" }], // the server reassigns to the sole speaker if one is set
    stage,
  };
}

export function StudioScriptEditor({ project, catalog, onSaved, onApproved }: { project: ProjectWithMeta; catalog: Catalog; onSaved: (p: ProjectWithMeta) => void; onApproved: () => void }) {
  const [draft, setDraft] = useState<Script | undefined>(project.script);
  const [dirty, setDirty] = useState(false);
  const [direction, setDirection] = useState(project.extraDirection ?? "");
  const { data: chars } = useLoad<Character[]>(() => api.characters());
  const { busy, run } = useAction();

  useEffect(() => {
    if (!dirty) setDraft(project.script);
  }, [project.script, dirty]);

  const words = useMemo(() => draft?.scenes.reduce((n, s) => n + (s.lines ?? []).reduce((m, l) => m + l.text.split(/\s+/).filter(Boolean).length, 0), 0) ?? 0, [draft]);
  const budget = project.meta.wordBudget;

  if (project.status === "scripting" || (!draft && project.busy)) {
    return (
      <div className="card row">
        <span className="spinner" /> Claude is writing the story, the dialogue and the staging… this usually takes 1–2 minutes.
      </div>
    );
  }
  if (!draft) {
    const lastErr = [...project.log].reverse().find((l) => l.level === "error");
    return (
      <div className="card col">
        {lastErr && <div className="notice err">{lastErr.msg}</div>}
        <button className="primary" disabled={!!busy} onClick={() => run("gen", () => api.regenerateScript(project.id, direction))}>
          ✍️ Generate script
        </button>
      </div>
    );
  }

  const cast = project.castIds;
  const set = (patch: Partial<Script>) => {
    setDraft({ ...draft, ...patch });
    setDirty(true);
  };
  const setScene = (i: number, patch: Partial<Scene>) => set({ scenes: draft.scenes.map((s, j) => (j === i ? { ...s, ...patch } : s)) });
  const move = (i: number, d: -1 | 1) => {
    const scenes = [...draft.scenes];
    const j = i + d;
    if (j < 0 || j >= scenes.length) return;
    [scenes[i], scenes[j]] = [scenes[j], scenes[i]];
    set({ scenes });
  };
  const save = async () => {
    const p = await api.saveScript(project.id, draft);
    setDirty(false);
    onSaved(p);
    return p;
  };
  const acts = draft.acts ?? { beginning: "", middle: "", end: "" };
  const names = new Map((chars ?? []).map((c) => [c.id, c.name]));

  return (
    <div>
      {project.approved && (
        <div className="notice ok" style={{ marginBottom: 12 }}>
          ✅ Approved. You can still edit; scenes whose dialogue or staging change are marked for re-render, and changed lines are re-recorded.
        </div>
      )}
      {!!draft.warnings?.length && (
        <div className="notice warn" style={{ marginBottom: 12 }}>
          <b>Claim check: review before approving</b>
          <ul>
            {draft.warnings.map((w) => (
              <li key={w}>{w}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="card col">
        <div className="row between">
          <h2 style={{ margin: 0 }}>{draft.title || "Untitled"}</h2>
          <span className={`chip ${words < budget.words[0] * 0.8 || words > budget.words[1] * 1.15 ? "warn" : "ok"}`}>
            {words} spoken words · target {budget.words[0]}–{budget.words[1]} for {project.duration}s
          </span>
        </div>
        <div className="grid3">
          <Field label="Title">
            <input value={draft.title} onChange={(e) => set({ title: e.target.value })} />
          </Field>
          <Field label="Hook text (on screen, first 2s)">
            <input value={draft.hookText} onChange={(e) => set({ hookText: e.target.value })} />
          </Field>
          <Field label="Thumbnail text">
            <input value={draft.thumbnailText} onChange={(e) => set({ thumbnailText: e.target.value })} />
          </Field>
        </div>
        <div className="grid3">
          {(["beginning", "middle", "end"] as const).map((k) => (
            <Field key={k} label={`Story: ${k}`}>
              <textarea value={acts[k]} onChange={(e) => set({ acts: { ...acts, [k]: e.target.value } })} rows={2} />
            </Field>
          ))}
        </div>
        <div className="grid2">
          <Field label="Social caption (link + hashtags are added automatically)">
            <textarea value={draft.caption} onChange={(e) => set({ caption: e.target.value })} />
          </Field>
          <div className="col">
            <Field label="Hashtags (space separated)">
              <input value={draft.hashtags.join(" ")} onChange={(e) => set({ hashtags: e.target.value.split(/[\s,]+/).filter(Boolean) })} />
            </Field>
            <Field label="Music direction">
              <input value={draft.musicPrompt} onChange={(e) => set({ musicPrompt: e.target.value })} />
            </Field>
          </div>
        </div>
      </div>

      <div className="row between" style={{ margin: "18px 0 10px" }}>
        <h2 style={{ margin: 0 }}>Scenes ({draft.scenes.length})</h2>
        <span className="muted small">Dialogue is spoken with lip sync in each character's own voice. Staging is executed by the Blender engine.</span>
      </div>

      {draft.scenes.map((s, i) => (
        <div key={s.id || `n${i}`} className="scene">
          <div className="col" style={{ alignItems: "center", gap: 4 }}>
            <div className="idx">{i + 1}</div>
            <button className="ghost sm" onClick={() => move(i, -1)} title="Move up">
              ↑
            </button>
            <button className="ghost sm" onClick={() => move(i, 1)} title="Move down">
              ↓
            </button>
            {s.storyboard?.stills?.[1] && <img src={media(s.storyboard.stills[1], s.storyboard.finishedAt)} style={{ width: 64, borderRadius: 6, marginTop: 6 }} title="Storyboard" />}
          </div>
          <div className="col">
            <Field label="What happens (story beat)">
              <input value={s.visual} onChange={(e) => setScene(i, { visual: e.target.value })} />
            </Field>
            <LinesEditor lines={s.lines ?? []} cast={cast} only={catalog.onlySpeaker} names={names} emotions={catalog.engine.emotions} hook={i === 0} onChange={(lines) => setScene(i, { lines })} />
            <StageEditor stage={s.stage ?? blankStage(cast)} cast={cast} names={names} catalog={catalog} onChange={(stage) => setScene(i, { stage, characters: stage.actors.map((a) => a.id) })} />
            <details>
              <summary>Edit: transition, sound, sticker, logo moment</summary>
              <div className="grid3" style={{ marginTop: 8 }}>
                <Field label="Transition in">
                  <Sel value={s.transitionIn} options={TRANSITIONS} onChange={(v) => setScene(i, { transitionIn: v as TransitionType })} />
                </Field>
                <Field label="Sound effect cue">
                  <input value={s.sfx} onChange={(e) => setScene(i, { sfx: e.target.value })} placeholder="e.g. cardboard thump" />
                </Field>
                <Field label="Logo pop-up">
                  <Sel value={s.brandMoment} options={MOMENTS} onChange={(v) => setScene(i, { brandMoment: v as BrandMoment })} />
                </Field>
                <Field label="Sticker text (≤4 words)">
                  <input value={s.onScreenText ?? ""} onChange={(e) => setScene(i, { onScreenText: e.target.value })} />
                </Field>
                <Field label="Caption emphasis words">
                  <input value={s.emphasis.join(", ")} onChange={(e) => setScene(i, { emphasis: e.target.value.split(",").map((x) => x.trim()).filter(Boolean) })} />
                </Field>
              </div>
            </details>
            <div className="row">
              <button className="ghost sm danger" disabled={draft.scenes.length < 2} onClick={() => set({ scenes: draft.scenes.filter((_, j) => j !== i) })}>
                Remove scene
              </button>
              <button
                className="ghost sm"
                onClick={() => {
                  const scenes = [...draft.scenes];
                  scenes.splice(i + 1, 0, newScene(cast, s.stage?.set));
                  set({ scenes });
                }}
              >
                + Insert scene after
              </button>
            </div>
          </div>
        </div>
      ))}

      <div className="card col" style={{ marginTop: 14 }}>
        <Field label="Call to action (end card + final line direction)">
          <input value={draft.cta} onChange={(e) => set({ cta: e.target.value })} />
        </Field>
      </div>

      <div className="card col" style={{ marginTop: 14, position: "sticky", bottom: 10, zIndex: 5, boxShadow: "0 -6px 30px #000a" }}>
        <div className="row">
          <button disabled={!dirty || !!busy} onClick={() => run("save", save, "Saved")}>
            💾 Save {dirty ? "changes" : ""}
          </button>
          <button
            disabled={!!busy || !!project.busy}
            onClick={() =>
              run(
                "board",
                async () => {
                  if (dirty) await save();
                  await api.storyboard(project.id);
                  onApproved();
                },
                "Drawing the storyboard in Blender…",
              )
            }
            title="Fast draft stills of every scene, plus an editable .blend per scene"
          >
            🗒️ Save & draw storyboard
          </button>
          <button
            className="primary"
            disabled={!!busy}
            onClick={() =>
              run(
                "approve",
                async () => {
                  if (dirty) await save();
                  await api.approve(project.id, true);
                  onApproved();
                },
                "Approved.",
              )
            }
          >
            ✅ {project.approved ? "Save & continue" : "Approve plan"}
          </button>
          <div className="grow" />
          <input style={{ maxWidth: 320 }} value={direction} onChange={(e) => setDirection(e.target.value)} placeholder="Direction for a rewrite (optional)" />
          <button
            disabled={!!busy || !!project.busy}
            onClick={() => {
              if (dirty && !confirm("Discard your unsaved edits and rewrite the script?")) return;
              setDirty(false);
              void run("regen", () => api.regenerateScript(project.id, direction), "Rewriting…");
            }}
          >
            🔄 Rewrite with AI
          </button>
        </div>
      </div>
    </div>
  );
}

function LinesEditor({ lines, cast, only, names, emotions, hook, onChange }: { lines: DialogueLine[]; cast: string[]; only: string | null; names: Map<string, string>; emotions: string[]; hook: boolean; onChange: (l: DialogueLine[]) => void }) {
  const speakers = only ? [only] : ["narrator", ...cast];
  const setLine = (k: number, patch: Partial<DialogueLine>) => onChange(lines.map((l, j) => (j === k ? { ...l, ...patch } : l)));
  return (
    <Field label={hook ? "Dialogue: the first line is the HOOK (first 1–3 seconds)" : "Dialogue"}>
      <div className="col" style={{ gap: 6 }}>
        {lines.map((l, k) => (
          <div key={k} className="row" style={{ gap: 6, flexWrap: "nowrap" }}>
            <select value={l.speaker} onChange={(e) => setLine(k, { speaker: e.target.value })} style={{ width: 120, flexShrink: 0 }}>
              {speakers.map((sp) => (
                <option key={sp} value={sp}>
                  {sp === "narrator" ? "🎙 Narrator" : (names.get(sp) ?? sp)}
                </option>
              ))}
            </select>
            <select value={l.emotion ?? "neutral"} onChange={(e) => setLine(k, { emotion: e.target.value })} style={{ width: 110, flexShrink: 0 }}>
              {emotions.map((em) => (
                <option key={em}>{em}</option>
              ))}
            </select>
            <input className="narr" value={l.text} onChange={(e) => setLine(k, { text: e.target.value })} placeholder="What they say" style={{ flex: 1 }} />
            <button className="ghost sm" onClick={() => onChange(lines.filter((_, j) => j !== k))} title="Remove line">
              ✕
            </button>
          </div>
        ))}
        <div>
          <button className="ghost sm" onClick={() => onChange([...lines, { speaker: only ?? (lines[lines.length - 1]?.speaker === cast[0] ? (cast[1] ?? cast[0]) : (cast[0] ?? "narrator")), text: "", emotion: "neutral" }])}>
            + Line
          </button>
        </div>
      </div>
    </Field>
  );
}

function StageEditor({ stage, cast, names, catalog, onChange }: { stage: Stage; cast: string[]; names: Map<string, string>; catalog: Catalog; onChange: (s: Stage) => void }) {
  const e = catalog.engine;
  const info = e.sets[stage.set] ?? { marks: [], seats: [], surfaces: [], props: [] };
  const spots = [...info.marks, ...info.seats];
  const actorIds = stage.actors.map((a) => a.id);
  const propIds = stage.props.map((p) => p.id);
  const targets = [...spots, ...actorIds, ...propIds, ...info.props];
  const up = (patch: Partial<Stage>) => onChange({ ...stage, ...patch });
  const setBeat = (k: number, patch: Partial<StageBeat>) => up({ beats: stage.beats.map((b, j) => (j === k ? { ...b, ...patch } : b)) });
  const setProp = (k: number, patch: Partial<StageProp>) => up({ props: stage.props.map((p, j) => (j === k ? { ...p, ...patch } : p)) });
  const summary = `${pretty(stage.set)} · ${stage.timeOfDay} · ${pretty(stage.camera.shot)} / ${pretty(stage.camera.move)} · ${stage.actors.length} actor(s) · ${stage.beats.length} beats · ${stage.props.length} props`;
  return (
    <details>
      <summary>🎬 Staging: {summary}</summary>
      <div className="col" style={{ gap: 10, marginTop: 8 }}>
        <div className="grid3">
          <Field label="Set" hint={e.setDescriptions[stage.set]}>
            <Sel value={stage.set} options={Object.keys(e.sets)} onChange={(v) => up({ set: v })} />
          </Field>
          <Field label="Time of day">
            <Sel value={stage.timeOfDay} options={e.timeOfDay} onChange={(v) => up({ timeOfDay: v })} />
          </Field>
          <Field label="Device screens">
            <select value={stage.screen ?? "brand"} onChange={(ev) => up({ screen: ev.target.value as "brand" | "neutral" })}>
              <option value="brand">Show the official logo card</option>
              <option value="neutral">Neutral screen</option>
            </select>
          </Field>
        </div>

        <Field label="Actors: who is in the scene, where they start, their mood">
          <div className="col" style={{ gap: 4 }}>
            {cast.map((id) => {
              const a = stage.actors.find((x) => x.id === id);
              return (
                <div key={id} className="row" style={{ gap: 6 }}>
                  <span
                    className={`chip pick ${a ? "on" : ""}`}
                    style={{ width: 90 }}
                    onClick={() =>
                      up({
                        actors: a ? stage.actors.filter((x) => x.id !== id) : [...stage.actors, { id }],
                        beats: a ? stage.beats.filter((b) => b.actor !== id) : stage.beats,
                        camera: { ...stage.camera, subjects: a ? (stage.camera.subjects ?? []).filter((x) => x !== id) : [...(stage.camera.subjects ?? []), id] },
                      })
                    }
                  >
                    {names.get(id) ?? id}
                  </span>
                  {a && (
                    <>
                      <Sel value={a.mark} options={spots} empty="(auto mark)" onChange={(v) => up({ actors: stage.actors.map((x) => (x.id === id ? { ...x, mark: v || undefined } : x)) })} style={{ width: 130 }} />
                      <Sel value={a.emotion} options={e.emotions} empty="(neutral)" onChange={(v) => up({ actors: stage.actors.map((x) => (x.id === id ? { ...x, emotion: v || undefined } : x)) })} style={{ width: 120 }} />
                      <Sel value={a.holding} options={propIds} empty="(holding nothing)" onChange={(v) => up({ actors: stage.actors.map((x) => (x.id === id ? { ...x, holding: v || undefined } : x)) })} style={{ width: 150 }} />
                    </>
                  )}
                </div>
              );
            })}
          </div>
        </Field>

        <Field label="Props">
          <div className="col" style={{ gap: 4 }}>
            {stage.props.map((p, k) => (
              <div key={k} className="row" style={{ gap: 6 }}>
                <input value={p.id} onChange={(ev) => setProp(k, { id: ev.target.value.replace(/\s+/g, "_") })} style={{ width: 100 }} title="Prop id (used by beats)" />
                <Sel value={p.type} options={e.props} onChange={(v) => setProp(k, { type: v })} style={{ width: 140 }} />
                <Sel value={p.at} options={[...info.surfaces, ...spots, ...actorIds]} empty="(floor)" onChange={(v) => setProp(k, { at: v || undefined })} style={{ width: 130 }} />
                <label className="small row" style={{ gap: 4 }}>
                  appears at
                  <input
                    type="number"
                    min={0}
                    max={100}
                    step={5}
                    value={p.appearAt == null ? "" : Math.round(p.appearAt * 100)}
                    placeholder="start"
                    onChange={(ev) => setProp(k, { appearAt: ev.target.value === "" ? undefined : Number(ev.target.value) / 100 })}
                    style={{ width: 64 }}
                  />
                  %
                </label>
                <button className="ghost sm" onClick={() => up({ props: stage.props.filter((_, j) => j !== k) })}>
                  ✕
                </button>
              </div>
            ))}
            <div>
              <button className="ghost sm" onClick={() => up({ props: [...stage.props, { id: `prop${stage.props.length + 1}`, type: "package", at: info.surfaces[0] }] })}>
                + Prop
              </button>
            </div>
          </div>
        </Field>

        <Field label="Acting beats (timed as % of the scene)">
          <div className="col" style={{ gap: 4 }}>
            {stage.beats.map((b, k) => (
              <div key={k} className="row" style={{ gap: 6 }}>
                <Sel value={b.actor} options={actorIds} onChange={(v) => setBeat(k, { actor: v })} style={{ width: 90 }} />
                <Sel value={b.action} options={e.actions} onChange={(v) => setBeat(k, { action: v })} style={{ width: 130 }} />
                <input type="number" min={0} max={100} step={5} value={Math.round(b.t0 * 100)} onChange={(ev) => setBeat(k, { t0: Number(ev.target.value) / 100 })} style={{ width: 58 }} title="Start %" />
                <span className="muted small">→</span>
                <input type="number" min={0} max={100} step={5} value={Math.round(b.t1 * 100)} onChange={(ev) => setBeat(k, { t1: Number(ev.target.value) / 100 })} style={{ width: 58 }} title="End %" />
                <Sel value={b.target} options={targets} empty="(no target)" onChange={(v) => setBeat(k, { target: v || undefined })} style={{ width: 120 }} />
                <Sel value={b.prop} options={propIds} empty="(no prop)" onChange={(v) => setBeat(k, { prop: v || undefined })} style={{ width: 100 }} />
                <Sel value={b.emotion} options={e.emotions} empty="(mood)" onChange={(v) => setBeat(k, { emotion: v || undefined })} style={{ width: 100 }} />
                <button className="ghost sm" onClick={() => up({ beats: stage.beats.filter((_, j) => j !== k) })}>
                  ✕
                </button>
              </div>
            ))}
            <div>
              <button
                className="ghost sm"
                disabled={!actorIds.length}
                onClick={() => {
                  const last = stage.beats[stage.beats.length - 1];
                  const t0 = last ? Math.min(0.9, last.t1) : 0;
                  up({ beats: [...stage.beats, { actor: actorIds[0], action: "talk", t0, t1: Math.min(1, t0 + 0.3) }] });
                }}
              >
                + Beat
              </button>
            </div>
          </div>
        </Field>

        <Field label="Camera">
          <div className="row" style={{ gap: 6 }}>
            <Sel value={stage.camera.shot} options={e.shots} onChange={(v) => up({ camera: { ...stage.camera, shot: v } })} style={{ width: 140 }} />
            <Sel value={stage.camera.move} options={e.moves} onChange={(v) => up({ camera: { ...stage.camera, move: v } })} style={{ width: 140 }} />
            <Sel
              value={stage.camera.angle ?? "front"}
              options={["front", "left", "right", "behind"]}
              onChange={(v) => up({ camera: { ...stage.camera, angle: v as "front" } })}
              style={{ width: 100 }}
            />
            <Sel value={stage.camera.target} options={[...propIds, ...info.surfaces]} empty="(frame the actors)" onChange={(v) => up({ camera: { ...stage.camera, target: v || undefined } })} style={{ width: 150 }} />
            {actorIds.map((id) => {
              const on = (stage.camera.subjects ?? []).includes(id);
              return (
                <span key={id} className={`chip pick ${on ? "on" : ""}`} onClick={() => up({ camera: { ...stage.camera, subjects: on ? (stage.camera.subjects ?? []).filter((x) => x !== id) : [...(stage.camera.subjects ?? []), id] } })}>
                  🎥 {names.get(id) ?? id}
                </span>
              );
            })}
          </div>
        </Field>
      </div>
    </details>
  );
}
