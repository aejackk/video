import { useEffect, useMemo, useState } from "react";
import type { BrandMoment, CameraFx, Character, Scene, Script, TransitionType } from "../../../shared/types";
import { api, type ProjectWithMeta } from "../api";
import { Field, useAction, useLoad } from "../ui";

const TRANSITIONS: TransitionType[] = ["cut", "whip", "zoom", "slide", "circle", "fade", "wipe", "pixel", "radial"];
const FX: CameraFx[] = ["none", "push-in", "pull-out", "punch-in", "pan-left", "pan-right", "shake"];
const MOMENTS: BrandMoment[] = ["none", "device-popup", "logo-reveal"];

function newScene(): Scene {
  return {
    id: "",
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
  };
}

export function ScriptEditor({ project, onSaved, onApproved }: { project: ProjectWithMeta; onSaved: (p: ProjectWithMeta) => void; onApproved: () => void }) {
  const [draft, setDraft] = useState<Script | undefined>(project.script);
  const [dirty, setDirty] = useState(false);
  const [direction, setDirection] = useState(project.extraDirection ?? "");
  const { data: chars } = useLoad<Character[]>(() => api.characters());
  const { busy, run } = useAction();

  // Take server updates (e.g. a regenerated script) unless the user has unsaved edits.
  useEffect(() => {
    if (!dirty) setDraft(project.script);
  }, [project.script, dirty]);

  const words = useMemo(() => draft?.scenes.reduce((n, s) => n + s.narration.split(/\s+/).filter(Boolean).length, 0) ?? 0, [draft]);
  const budget = project.meta.wordBudget;

  if (project.status === "scripting" || (!draft && project.busy)) {
    return (
      <div className="card row">
        <span className="spinner" /> Claude is writing the script and directing the shots… this usually takes 30–90 seconds.
      </div>
    );
  }
  if (!draft) {
    const lastErr = [...project.log].reverse().find((l) => l.level === "error");
    return (
      <div className="card col">
        {lastErr && <div className="notice err">{lastErr.msg}</div>}
        <div className="row">
          <button className="primary" disabled={!!busy} onClick={() => run("gen", () => api.regenerateScript(project.id, direction))}>
            ✍️ Generate script
          </button>
        </div>
      </div>
    );
  }

  const set = (patch: Partial<Script>) => {
    setDraft({ ...draft, ...patch });
    setDirty(true);
  };
  const setScene = (i: number, patch: Partial<Scene>) => {
    const scenes = draft.scenes.map((s, j) => (j === i ? { ...s, ...patch } : s));
    set({ scenes });
  };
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

  return (
    <div>
      {project.approved && (
        <div className="notice ok" style={{ marginBottom: 12 }}>
          ✅ Script approved. Edits are still allowed; changed narration re-records the voice, and you can regenerate individual scenes after editing their direction.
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
          <span className={`chip ${words < budget.words[0] * 0.85 || words > budget.words[1] * 1.15 ? "warn" : "ok"}`}>
            {words} words · target {budget.words[0]}–{budget.words[1]} for {project.duration}s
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
        {draft.logline && <div className="muted small">Storyline: {draft.logline} · Hook style: {draft.hookArchetype}</div>}
      </div>

      <div className="row between" style={{ margin: "18px 0 10px" }}>
        <h2 style={{ margin: 0 }}>Scenes ({draft.scenes.length})</h2>
        <span className="muted small">Narration is spoken; everything else directs the animation.</span>
      </div>

      {draft.scenes.map((s, i) => (
        <div key={s.id || i} className="scene">
          <div className="col" style={{ alignItems: "center", gap: 4 }}>
            <div className="idx">{i + 1}</div>
            <button className="ghost sm" onClick={() => move(i, -1)} title="Move up">
              ↑
            </button>
            <button className="ghost sm" onClick={() => move(i, 1)} title="Move down">
              ↓
            </button>
          </div>
          <div className="col">
            <Field label={i === 0 ? "Narration: HOOK (first 1–3 seconds)" : "Narration"}>
              <textarea className="narr" value={s.narration} onChange={(e) => setScene(i, { narration: e.target.value })} />
            </Field>
            <Field label="What we see">
              <textarea value={s.visual} onChange={(e) => setScene(i, { visual: e.target.value })} />
            </Field>
            <div className="row" style={{ gap: 6 }}>
              {chars?.map((c) => {
                const on = s.characters.includes(c.id);
                return (
                  <span
                    key={c.id}
                    className={`chip pick ${on ? "on" : ""}`}
                    onClick={() => setScene(i, { characters: on ? s.characters.filter((x) => x !== c.id) : [...s.characters, c.id] })}
                  >
                    {c.name}
                  </span>
                );
              })}
              <span className="chip">{s.transitionIn} in</span>
              {s.cameraFx !== "none" && <span className="chip">{s.cameraFx}</span>}
              {s.brandMoment !== "none" && <span className="chip warn">{s.brandMoment}</span>}
              {s.sfx && <span className="chip">🔊 {s.sfx}</span>}
            </div>
            <details>
              <summary>Direction: acting, camera, animation, sound</summary>
              <div className="grid2" style={{ marginTop: 8 }}>
                <Field label="Character actions">
                  <textarea value={s.characterActions} onChange={(e) => setScene(i, { characterActions: e.target.value })} />
                </Field>
                <Field label="Facial expressions">
                  <textarea value={s.expressions} onChange={(e) => setScene(i, { expressions: e.target.value })} />
                </Field>
                <Field label="Environment">
                  <textarea value={s.environment} onChange={(e) => setScene(i, { environment: e.target.value })} />
                </Field>
                <Field label="Animation instructions (for the video model)">
                  <textarea value={s.animation} onChange={(e) => setScene(i, { animation: e.target.value })} />
                </Field>
                <Field label="Camera (shot + move)">
                  <input value={s.camera} onChange={(e) => setScene(i, { camera: e.target.value })} />
                </Field>
                <Field label="Props (comma separated)">
                  <input value={s.props.join(", ")} onChange={(e) => setScene(i, { props: e.target.value.split(",").map((x) => x.trim()).filter(Boolean) })} />
                </Field>
                <Field label="Caption emphasis words">
                  <input value={s.emphasis.join(", ")} onChange={(e) => setScene(i, { emphasis: e.target.value.split(",").map((x) => x.trim()).filter(Boolean) })} />
                </Field>
                <Field label="Sticker text (≤4 words)">
                  <input value={s.onScreenText ?? ""} onChange={(e) => setScene(i, { onScreenText: e.target.value })} />
                </Field>
                <Field label="Sound effect cue">
                  <input value={s.sfx} onChange={(e) => setScene(i, { sfx: e.target.value })} placeholder="e.g. cartoon boing" />
                </Field>
                <div className="grid3">
                  <Field label="Transition in">
                    <select value={s.transitionIn} onChange={(e) => setScene(i, { transitionIn: e.target.value as TransitionType })}>
                      {TRANSITIONS.map((t) => (
                        <option key={t}>{t}</option>
                      ))}
                    </select>
                  </Field>
                  <Field label="Edit camera FX">
                    <select value={s.cameraFx} onChange={(e) => setScene(i, { cameraFx: e.target.value as CameraFx })}>
                      {FX.map((t) => (
                        <option key={t}>{t}</option>
                      ))}
                    </select>
                  </Field>
                  <Field label="Logo moment">
                    <select value={s.brandMoment} onChange={(e) => setScene(i, { brandMoment: e.target.value as BrandMoment })}>
                      {MOMENTS.map((t) => (
                        <option key={t}>{t}</option>
                      ))}
                    </select>
                  </Field>
                </div>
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
                  scenes.splice(i + 1, 0, newScene());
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
        <Field label="Call to action (used in the final scene)">
          <input value={draft.cta} onChange={(e) => set({ cta: e.target.value })} />
        </Field>
      </div>

      <div className="card col" style={{ marginTop: 14, position: "sticky", bottom: 10, zIndex: 5, boxShadow: "0 -6px 30px #000a" }}>
        <div className="row">
          <button disabled={!dirty || !!busy} onClick={() => run("save", save, "Script saved")}>
            💾 Save {dirty ? "changes" : ""}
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
                "Approved. Now pick a narrator.",
              )
            }
          >
            ✅ {project.approved ? "Save & continue" : "Approve script"}
          </button>
          <div className="grow" />
          <input style={{ maxWidth: 360 }} value={direction} onChange={(e) => setDirection(e.target.value)} placeholder="Direction for a rewrite (optional)" />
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
