import { useState } from "react";
import type { NarratorConfig, Scene } from "../../../shared/types";
import { api, media, type Catalog, type ProjectWithMeta, type Voice } from "../api";
import { ScriptEditor } from "../components/ScriptEditor";
import { StudioScriptEditor } from "../components/StudioScriptEditor";
import { copy, Field, Progress, StatusChip, useAction, useLoad, useToast } from "../ui";

const isWorking = (p?: ProjectWithMeta) =>
  !!p &&
  (!!p.busy ||
    ["scripting", "generating", "rendering"].includes(p.status) ||
    p.voice.status === "running" ||
    p.render.status === "running" ||
    !!p.script?.scenes.some(
      (s) => ["running", "queued"].includes(s.keyframe.status) || ["running", "queued"].includes(s.clip.status) || s.storyboard?.status === "running",
    ));

export function ProjectPage({ id, tab, catalog, go }: { id: string; tab?: string; catalog: Catalog; go: (to: string) => void }) {
  const { data: p, setData, error, reload } = useLoad(() => api.project(id), [id], (d) => (isWorking(d) ? 2000 : 8000));
  const { busy, run } = useAction();
  const current = tab ?? "script";
  if (error) return <div className="notice err">{error}</div>;
  if (!p) return <div className="muted">Loading…</div>;

  const scenes = p.script?.scenes ?? [];
  const allClips = scenes.length > 0 && scenes.every((s) => s.clip.status === "done" && !s.clip.draft && !s.keyframe.draft);
  const is3d = p.engine === "blender";
  const tabs = is3d
    ? [
        { id: "script", label: "Story, dialogue & staging", done: p.approved },
        { id: "storyboard", label: "Storyboard", done: scenes.length > 0 && scenes.every((s) => s.storyboard?.status === "done") },
        { id: "voice", label: "Voices", done: p.voice.status === "done" && !p.meta.voiceStale },
        { id: "scenes", label: "Render 3D scenes", done: allClips },
        { id: "export", label: "Preview & export", done: p.render.status === "done" },
      ]
    : [
        { id: "script", label: "Script", done: p.approved },
        { id: "voice", label: "Narrator", done: p.voice.status === "done" && !p.meta.voiceStale },
        { id: "scenes", label: "Animate scenes", done: allClips },
        { id: "export", label: "Preview & export", done: p.render.status === "done" },
      ];
  const style = catalog.styles.find((s) => s.id === p.styleId);

  return (
    <div>
      <div className="row between">
        <div>
          <a href="#/library" className="muted small">
            ← Library
          </a>
          <h1 style={{ marginTop: 6 }}>{p.script?.title || p.topic}</h1>
          <div className="row" style={{ gap: 6 }}>
            <StatusChip status={p.status} />
            <span className="chip">{p.category}</span>
            <span className="chip">{p.duration}s</span>
            {is3d ? <span className="chip">🧊 Blender 3D · {p.renderQuality ?? "default"} · {p.fps ?? 30}fps</span> : <span className="chip">🎨 {style?.name}</span>}
            {p.batchId && <span className="chip info">batch</span>}
            {p.busy && (
              <span className="chip info">
                <span className="spinner" /> {p.busy}
              </span>
            )}
          </div>
        </div>
        <button
          className="ghost danger sm"
          disabled={!!p.busy || !!busy}
          onClick={() => confirm("Delete this video and all its generated files?") && run("del", async () => (await api.deleteProject(p.id), go("/library")))}
        >
          Delete
        </button>
      </div>

      <div className="tabs">
        {tabs.map((t, i) => (
          <div key={t.id} className={`tab ${current === t.id ? "active" : ""} ${t.done ? "done" : ""}`} onClick={() => go(`/project/${p.id}/${t.id}`)}>
            <span className="num">{t.done ? "✓" : i + 1}</span>
            {t.label}
          </div>
        ))}
      </div>

      {current === "script" &&
        (is3d ? (
          <StudioScriptEditor project={p} catalog={catalog} onSaved={setData} onApproved={() => (void reload(), go(`/project/${p.id}/storyboard`))} />
        ) : (
          <ScriptEditor project={p} onSaved={setData} onApproved={() => (void reload(), go(`/project/${p.id}/voice`))} />
        ))}
      {current === "storyboard" && <StoryboardTab p={p} reload={reload} go={go} />}
      {current === "voice" && <VoiceTab p={p} catalog={catalog} reload={reload} go={go} />}
      {current === "scenes" && (is3d ? <Scenes3DTab p={p} reload={reload} /> : <ScenesTab p={p} reload={reload} />)}
      {current === "export" && <ExportTab p={p} reload={reload} go={go} />}

      <details style={{ marginTop: 24 }}>
        <summary>Activity log ({p.log.length})</summary>
        <div className="log" style={{ marginTop: 8 }}>
          {[...p.log].reverse().map((l, i) => (
            <div key={i} className={l.level}>
              {new Date(l.at).toLocaleTimeString()} {l.msg}
            </div>
          ))}
        </div>
      </details>
    </div>
  );
}

// ---------------------------------------------------------------- narrator

function VoiceTab({ p, catalog, reload, go }: { p: ProjectWithMeta; catalog: Catalog; reload: () => Promise<unknown>; go: (to: string) => void }) {
  const { data: voices } = useLoad(() => api.voices());
  const [n, setN] = useState<NarratorConfig>(p.narrator);
  const [filter, setFilter] = useState<"all" | "male" | "female">("all");
  const { busy, run } = useAction();
  const [previewUrl, setPreviewUrl] = useState<string>();

  const list: Voice[] =
    n.provider === "openai"
      ? (voices?.openai ?? [])
      : (voices?.eleven ?? catalog.recommendedVoices.map((v) => ({ ...v, provider: "elevenlabs" as const }))).filter((v) => filter === "all" || v.gender === filter);
  const recommended = new Set(catalog.recommendedVoices.map((v) => v.id));
  const sorted = [...list].sort((a, b) => Number(recommended.has(b.id)) - Number(recommended.has(a.id)));
  const hook = p.script?.scenes[0]?.narration;

  const saveNarrator = () => api.patchProject(p.id, { narrator: n });

  return (
    <div className="grid2" style={{ gridTemplateColumns: "1.4fr 1fr" }}>
      <div className="card col">
        <div className="row between">
          <h2 style={{ margin: 0 }}>{p.engine === "blender" ? "Narrator voice (for narrator lines)" : "Choose a narrator"}</h2>
          <div className="row" style={{ gap: 6 }}>
            <span className={`chip pick ${n.provider === "elevenlabs" ? "on" : ""}`} onClick={() => setN({ ...n, provider: "elevenlabs" })}>
              ElevenLabs
            </span>
            {!!voices?.openai.length && (
              <span className={`chip pick ${n.provider === "openai" ? "on" : ""}`} onClick={() => setN({ ...n, provider: "openai", voiceId: "coral", voiceName: "coral" })}>
                OpenAI
              </span>
            )}
          </div>
        </div>
        {voices?.elevenError && <div className="notice warn small">Couldn't list ElevenLabs voices: {voices.elevenError}</div>}
        {n.provider === "elevenlabs" && (
          <div className="row" style={{ gap: 6 }}>
            {(["all", "female", "male"] as const).map((f) => (
              <span key={f} className={`chip pick ${filter === f ? "on" : ""}`} onClick={() => setFilter(f)}>
                {f}
              </span>
            ))}
          </div>
        )}
        <div className="col" style={{ gap: 6, maxHeight: 460, overflow: "auto" }}>
          {sorted.map((v) => (
            <div
              key={v.id}
              className={`chip pick ${n.voiceId === v.id ? "on" : ""}`}
              style={{ borderRadius: 10, padding: "8px 12px", justifyContent: "space-between", display: "flex" }}
              onClick={() => setN({ ...n, voiceId: v.id, voiceName: v.name.split(" - ")[0] })}
            >
              <span>
                <b>{v.name}</b> {recommended.has(v.id) && <span className="chip ok small">creator pick</span>}
                <div className="muted small" style={{ fontWeight: 400 }}>
                  {[v.gender, v.accent, v.description].filter(Boolean).join(" · ")}
                </div>
              </span>
              {v.previewUrl && (
                <button
                  className="sm ghost"
                  onClick={(e) => {
                    e.stopPropagation();
                    void new Audio(v.previewUrl).play();
                  }}
                >
                  ▶
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="col">
        {p.engine === "blender" && <CastVoices p={p} />}
        <div className="card col">
          <h2>{p.engine === "blender" ? "Narrator delivery (narrator lines only)" : "Delivery"}</h2>
          <Field label={`Speaking speed: ${n.speed.toFixed(2)}×`} hint="1.05–1.15 suits TikTok pacing.">
            <input type="range" min={0.8} max={1.2} step={0.01} value={n.speed} onChange={(e) => setN({ ...n, speed: +e.target.value })} />
          </Field>
          {n.provider === "elevenlabs" && (
            <>
              <Field label={`Expressiveness: ${Math.round((1 - (n.stability ?? 0.4)) * 100)}%`} hint="Higher = more animated delivery, less consistent.">
                <input type="range" min={0.15} max={0.85} step={0.05} value={1 - (n.stability ?? 0.4)} onChange={(e) => setN({ ...n, stability: Math.round((1 - +e.target.value) * 100) / 100 })} />
              </Field>
              <Field label={`Style exaggeration: ${Math.round((n.style ?? 0.35) * 100)}%`}>
                <input type="range" min={0} max={0.8} step={0.05} value={n.style ?? 0.35} onChange={(e) => setN({ ...n, style: +e.target.value })} />
              </Field>
            </>
          )}
          <div className="row">
            <button
              disabled={!!busy}
              onClick={() =>
                run("preview", async () => {
                  const r = await api.previewVoice(n, hook);
                  setPreviewUrl(r.url);
                  void new Audio(r.url).play();
                })
              }
            >
              {busy === "preview" ? <span className="spinner" /> : "🔊"} Preview the hook
            </button>
            {previewUrl && <audio src={previewUrl} controls style={{ height: 32 }} />}
          </div>
        </div>

        <div className="card col">
          <h2>{p.engine === "blender" ? "Dialogue track (all voices, mixed)" : "Narration track"}</h2>
          <div className="row">
            <StatusChip status={p.voice.status} />
            {p.voice.duration && <span className="chip">{p.voice.duration.toFixed(1)}s</span>}
            {p.meta.voiceStale && <span className="chip warn">script or voice changed: re-record</span>}
          </div>
          {p.voice.error && <div className="notice err small">{p.voice.error}</div>}
          {p.voice.message && <div className="muted small">{p.voice.message}</div>}
          {p.voice.path && <audio controls src={media(p.voice.path, p.voice.hash)} style={{ width: "100%" }} />}
          {p.voice.duration && p.voice.duration > p.duration + 6 && (
            <div className="notice warn small">The narration runs {(p.voice.duration - p.duration).toFixed(0)}s over the {p.duration}s target. Trim the script or raise the speed.</div>
          )}
          <div className="row">
            <button
              className="primary"
              disabled={!!busy || !p.approved || p.voice.status === "running"}
              onClick={() => run("voice", async () => (await saveNarrator(), await api.voice(p.id, true), await reload()), "Recording narration…")}
            >
              🎙️ {p.voice.status === "done" ? "Re-record" : "Record"} {p.engine === "blender" ? "dialogue" : "narration"}
            </button>
            <button disabled={p.voice.status !== "done" || p.meta.voiceStale} onClick={() => go(`/project/${p.id}/scenes`)}>
              Next: animate →
            </button>
          </div>
          {!p.approved && <div className="muted small">Approve the script first.</div>}
          <div className="muted small">Scene lengths follow the narration exactly, so record before animating.</div>
        </div>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- scenes

function ScenesTab({ p, reload }: { p: ProjectWithMeta; reload: () => Promise<unknown> }) {
  const { data: status } = useLoad(() => api.status(), [p.id]);
  const { busy, run } = useAction();
  const scenes = p.script?.scenes ?? [];
  const done = scenes.filter((s) => s.clip.status === "done" && !s.clip.draft).length;
  const drafts = scenes.filter((s) => s.clip.draft).length;
  const running = scenes.filter((s) => ["running", "queued"].includes(s.clip.status) || ["running", "queued"].includes(s.keyframe.status)).length;
  const failed = scenes.filter((s) => s.clip.status === "failed" || s.keyframe.status === "failed").length;

  if (!p.approved) return <div className="notice warn">Approve the script first (Script tab).</div>;

  return (
    <div>
      <div className="card col">
        <div className="row between">
          <div>
            <h2>Animate the storyboard</h2>
            <div className="muted small">
              Keyframes are painted with each character's reference sheet (scene 1 becomes the style frame for the rest), then animated by the image-to-video model. Finished scenes are never paid for twice.
            </div>
          </div>
          <div className="row" style={{ gap: 6 }}>
            <span className="chip ok">{done} animated</span>
            {drafts > 0 && <span className="chip warn">{drafts} animatic</span>}
            {running > 0 && (
              <span className="chip info">
                <span className="spinner" /> {running} working
              </span>
            )}
            {failed > 0 && <span className="chip err">{failed} failed</span>}
          </div>
        </div>
        <Progress value={(scenes.filter((s) => s.clip.status === "done").length / Math.max(1, scenes.length)) * 100} />
        {status && !status.finalReady && (
          <div className="notice warn small">
            <b>Final animation is not configured yet.</b> {status.finalProblems.join(" ")} You can still build an <b>animatic</b> (storyboard frames with camera moves, clearly marked as a draft) to check timing,
            narration and captions for free.
          </div>
        )}
        <div className="row">
          <button
            className="primary"
            disabled={!!busy || !!p.busy || !status?.finalReady}
            onClick={() => run("final", async () => (await api.produce(p.id, "final"), await reload()), "Production started")}
          >
            🎬 Generate animated video {p.meta.cost.usd > 0 && `(~$${p.meta.cost.usd.toFixed(2)})`}
          </button>
          <button disabled={!!busy || !!p.busy} onClick={() => run("animatic", async () => (await api.produce(p.id, "animatic"), await reload()), "Building animatic…")}>
            🗒️ Animatic preview (free)
          </button>
          <span className="muted small">
            Estimate: {p.meta.cost.images} keyframes + {p.meta.cost.videoSeconds}s of video. Prices are configurable in Settings.
          </span>
        </div>
      </div>

      <div className="gap" />
      <div className="sgrid">
        {scenes.map((s, i) => (
          <SceneCard key={s.id} p={p} s={s} i={i} reload={reload} />
        ))}
      </div>
    </div>
  );
}

function SceneCard({ p, s, i, reload }: { p: ProjectWithMeta; s: Scene; i: number; reload: () => Promise<unknown> }) {
  const { busy, run } = useAction();
  const [notes, setNotes] = useState(s.promptNotes ?? "");
  const [show, setShow] = useState<"clip" | "key">("clip");
  const mode = p.lastMode ?? "final";
  const working = ["running", "queued"].includes(s.keyframe.status) || ["running", "queued"].includes(s.clip.status);
  const regen = (what: "keyframe" | "clip" | "both", m: "final" | "animatic" = mode) =>
    run(what, async () => (await api.regenerateScene(p.id, s.id, what, m, notes), await reload()), `Regenerating scene ${i + 1}…`);
  const showClip = show === "clip" && s.clip.status === "done" && s.clip.path;
  const len = s.timing ? (s.timing.end - s.timing.start).toFixed(1) : s.estDuration.toFixed(1);

  return (
    <div className="shot">
      <div className="media">
        {showClip ? (
          <video src={media(s.clip.path, s.clip.finishedAt)} muted loop autoPlay playsInline controls />
        ) : s.keyframe.path ? (
          <img src={media(s.keyframe.path, s.keyframe.finishedAt)} />
        ) : (
          <span className="muted">{working ? <span className="spinner" /> : "No frame yet"}</span>
        )}
        <div className="badge row" style={{ gap: 4 }}>
          <span className="chip">#{i + 1}</span>
          <span className="chip">{len}s</span>
          {(s.clip.draft || s.keyframe.draft) && <span className="chip warn">draft</span>}
        </div>
      </div>
      <div className="body">
        <div style={{ fontWeight: 600 }}>“{s.narration}”</div>
        <div className="row" style={{ gap: 4 }}>
          <StatusChip status={s.keyframe.status} label={`frame: ${s.keyframe.message ?? s.keyframe.status}`} />
          <StatusChip status={s.clip.status} label={`motion: ${s.clip.message ?? s.clip.status}`} />
        </div>
        {(s.keyframe.error || s.clip.error) && <div className="notice err small">{s.clip.error ?? s.keyframe.error}</div>}
        <div className="row" style={{ gap: 4 }}>
          <button className="sm" onClick={() => setShow(show === "clip" ? "key" : "clip")} disabled={!s.keyframe.path}>
            {show === "clip" ? "Show keyframe" : "Show clip"}
          </button>
        </div>
        <details>
          <summary>Retry / adjust</summary>
          <div className="col" style={{ gap: 6, marginTop: 6 }}>
            <textarea value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Notes for this retry, e.g. 'Kai should be facing the camera', 'more dramatic lighting'" />
            <div className="row" style={{ gap: 4 }}>
              <button className="sm" disabled={!!busy || working} onClick={() => regen("both")}>
                🔄 Frame + motion
              </button>
              <button className="sm" disabled={!!busy || working || s.keyframe.status !== "done"} onClick={() => regen("clip")}>
                🎞️ Motion only
              </button>
              <button className="sm" disabled={!!busy || working} onClick={() => regen("keyframe")}>
                🖼️ Frame only
              </button>
            </div>
            <div className="muted small">Mode: {mode === "final" ? "AI video model" : "animatic (draft)"}</div>
            {s.keyframe.model && (
              <div className="muted small">
                Frame: {s.keyframe.provider} / {s.keyframe.model}
                {s.clip.model && (
                  <>
                    <br />
                    Motion: {s.clip.provider} / {s.clip.model}
                  </>
                )}
              </div>
            )}
            {s.clip.prompt && (
              <details>
                <summary className="small">Prompts used</summary>
                <div className="mono" style={{ whiteSpace: "pre-wrap" }}>
                  {s.keyframe.prompt}
                  {"\n\n— motion —\n"}
                  {s.clip.prompt}
                </div>
              </details>
            )}
          </div>
        </details>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- 3D engine

function CastVoices({ p }: { p: ProjectWithMeta }) {
  const { data: chars } = useLoad(() => api.characters());
  const speakers = [...new Set((p.script?.scenes ?? []).flatMap((s) => (s.lines ?? []).map((l) => l.speaker)))];
  return (
    <div className="card col">
      <h2>Cast voices</h2>
      <div className="muted small">Every character speaks with their own voice (set on the Characters page). Lines are recorded one by one and lip-synced in Blender.</div>
      {speakers.map((sp) => {
        const c = chars?.find((x) => x.id === sp);
        const lines = (p.script?.scenes ?? []).flatMap((s) => s.lines ?? []).filter((l) => l.speaker === sp).length;
        return (
          <div key={sp} className="row between small">
            <span>
              <b>{sp === "narrator" ? "🎙 Narrator" : (c?.name ?? sp)}</b> · {lines} line{lines === 1 ? "" : "s"}
            </span>
            <span className="muted">{sp === "narrator" ? (p.narrator.voiceName ?? p.narrator.voiceId) : (c?.voice?.voiceName ?? c?.voice?.voiceId ?? `narrator voice (${p.narrator.voiceName ?? "default"})`)}</span>
          </div>
        );
      })}
      <a className="small" href="#/characters">
        Change character voices →
      </a>
    </div>
  );
}

function StoryboardTab({ p, reload, go }: { p: ProjectWithMeta; reload: () => Promise<unknown>; go: (to: string) => void }) {
  const { busy, run } = useAction();
  const scenes = p.script?.scenes ?? [];
  const drawing = scenes.some((s) => s.storyboard?.status === "running");
  return (
    <div>
      <div className="card col">
        <div className="row between">
          <div>
            <h2>Storyboard (rendered in Blender)</h2>
            <div className="muted small">
              Fast draft stills of the real 3D scene at the start, middle and end of each shot, so you can check sets, blocking, props and camera before the slow final render. Each scene is saved as an editable .blend
              file you can open in Blender.
            </div>
          </div>
          <div className="row" style={{ gap: 6 }}>
            <button disabled={!!busy || !!p.busy || drawing} onClick={() => run("all", async () => (await api.storyboard(p.id), await reload()), "Drawing the storyboard…")}>
              {drawing ? <span className="spinner" /> : "🗒️"} Draw {scenes.some((s) => s.storyboard?.stills) ? "again" : "storyboard"}
            </button>
            <button className="primary" disabled={!p.approved} onClick={() => go(`/project/${p.id}/voice`)} title={p.approved ? "" : "Approve the plan on the Script tab first"}>
              Next: voices →
            </button>
          </div>
        </div>
        {!p.approved && <div className="notice small">Happy with the storyboard? Approve the plan on the first tab, then record the voices.</div>}
      </div>
      <div className="gap" />
      <div className="col" style={{ gap: 12 }}>
        {scenes.map((s, i) => (
          <div key={s.id} className="card row top" style={{ gap: 14 }}>
            <div className="col" style={{ width: 230, gap: 6 }}>
              <b>
                #{i + 1} · {s.environment}
              </b>
              <span className="muted small">{s.visual}</span>
              <span className="small">🎥 {s.camera}</span>
              <div className="col small" style={{ gap: 2 }}>
                {(s.lines ?? []).map((l, k) => (
                  <span key={k}>
                    <b>{l.speaker}:</b> {l.text}
                  </span>
                ))}
              </div>
              <div className="row" style={{ gap: 4 }}>
                <button className="sm" disabled={!!busy || s.storyboard?.status === "running"} onClick={() => run(`s${i}`, async () => (await api.storyboard(p.id, s.id), await reload()))}>
                  🔄 Redraw
                </button>
                {s.blend && (
                  <a className="btn sm" href={api.blendUrl(p.id, s.id)}>
                    ⬇️ .blend
                  </a>
                )}
              </div>
              {s.storyboard?.status === "running" && (
                <span className="small">
                  <span className="spinner" /> {s.storyboard.message}
                </span>
              )}
              {s.storyboard?.message && s.storyboard.status !== "running" && <span className="chip warn small">{s.storyboard.message}</span>}
              {s.storyboard?.error && <div className="notice err small">{s.storyboard.error}</div>}
            </div>
            <div className="row" style={{ gap: 8, flex: 1 }}>
              {(s.storyboard?.stills ?? [null, null, null]).map((st, k) => (
                <div key={k} style={{ flex: 1, aspectRatio: "9/16", background: "#0b0b14", borderRadius: 10, overflow: "hidden", display: "grid", placeItems: "center", maxWidth: 200 }}>
                  {st ? <img src={media(st, s.storyboard?.finishedAt)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : <span className="muted small">{["start", "middle", "end"][k]}</span>}
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function Scenes3DTab({ p, reload }: { p: ProjectWithMeta; reload: () => Promise<unknown> }) {
  const { data: status } = useLoad(() => api.status(), [p.id]);
  const { busy, run } = useAction();
  const scenes = p.script?.scenes ?? [];
  const done = scenes.filter((s) => s.clip.status === "done").length;
  const running = scenes.filter((s) => s.clip.status === "running").length;
  if (!p.approved) return <div className="notice warn">Approve the plan first (first tab).</div>;
  return (
    <div>
      <div className="card col">
        <div className="row between">
          <div>
            <h2>Render the 3D scenes</h2>
            <div className="muted small">
              Each scene is built, animated (walks, gestures, lip sync to the recorded voices) and rendered frame by frame in Blender on this machine. Frames are kept, so a cancelled render resumes where it stopped.
            </div>
          </div>
          <div className="row" style={{ gap: 6 }}>
            <span className="chip ok">
              {done}/{scenes.length} rendered
            </span>
            {running > 0 && (
              <span className="chip info">
                <span className="spinner" /> rendering
              </span>
            )}
          </div>
        </div>
        <Progress value={(done / Math.max(1, scenes.length)) * 100} />
        {status && !status.blenderReady && <div className="notice err small">{status.blenderProblems.join(" ")}</div>}
        <div className="notice small">
          Render time depends on your hardware. On a 4-core CPU without a GPU, <b>Draft</b> takes ~1–3 s per frame and <b>Standard</b> ~8–20 s per frame (a 30-second video is 900 frames). A machine with an NVIDIA/AMD/Apple GPU is many
          times faster. <b>Animate on twos</b> (Settings) halves the frame count.
        </div>
        <div className="row">
          <button className="primary" disabled={!!busy || !!p.busy || !status?.blenderReady} onClick={() => run("go", async () => (await api.produce(p.id, "final"), await reload()), "Rendering in Blender…")}>
            🎬 Render all scenes + final edit
          </button>
          <select
            value={p.renderQuality ?? ""}
            onChange={(e) => void run("q", async () => (await api.patchProject(p.id, { renderQuality: (e.target.value || undefined) as never }), await reload()))}
            style={{ width: 220 }}
          >
            <option value="">Quality: default (Settings)</option>
            <option value="draft">Draft (Workbench)</option>
            <option value="standard">Standard (EEVEE 540p→1080p)</option>
            <option value="final">Final (EEVEE 1080p)</option>
            <option value="cycles">Cycles (path traced)</option>
          </select>
          {(running > 0 || p.busy) && (
            <button className="danger" onClick={() => run("cancel", async () => (await api.cancel(p.id), await reload()), "Cancelled")}>
              ⏹ Cancel render
            </button>
          )}
        </div>
      </div>
      <div className="gap" />
      <div className="sgrid">
        {scenes.map((s, i) => (
          <div key={s.id} className="shot">
            <div className="media" style={{ aspectRatio: "9/16" }}>
              {s.clip.status === "done" && s.clip.path ? (
                <video src={media(s.clip.path, s.clip.finishedAt)} muted loop autoPlay playsInline controls />
              ) : s.keyframe.path ? (
                <img src={media(s.keyframe.path, s.storyboard?.finishedAt)} />
              ) : (
                <span className="muted">No storyboard yet</span>
              )}
              <div className="badge row" style={{ gap: 4 }}>
                <span className="chip">#{i + 1}</span>
                <span className="chip">{s.timing ? (s.timing.end - s.timing.start).toFixed(1) : s.estDuration.toFixed(1)}s</span>
                {s.clip.model && <span className={`chip ${s.clip.draft ? "warn" : ""}`}>{s.clip.model}</span>}
              </div>
            </div>
            <div className="body">
              <div className="small">{(s.lines ?? []).map((l) => `${l.speaker}: ${l.text}`).join(" / ")}</div>
              <StatusChip status={s.clip.status} label={s.clip.message ?? s.clip.status} />
              {s.clip.error && <div className="notice err small">{s.clip.error}</div>}
              <div className="row" style={{ gap: 4 }}>
                <button
                  className="sm"
                  disabled={!!busy || s.clip.status === "running" || !!p.busy}
                  onClick={() => run(`r${i}`, async () => (await api.regenerateScene(p.id, s.id, "render", "final"), await reload()), `Rendering scene ${i + 1}…`)}
                >
                  🔄 {s.clip.status === "done" ? "Re-render" : "Render"} scene
                </button>
                {s.blend && (
                  <a className="btn sm" href={api.blendUrl(p.id, s.id)}>
                    ⬇️ .blend
                  </a>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- export

function ExportTab({ p, reload, go }: { p: ProjectWithMeta; reload: () => Promise<unknown>; go: (to: string) => void }) {
  const toast = useToast();
  const { busy, run } = useAction();
  const { data: kit } = useLoad(() => (p.script ? api.publish(p.id) : Promise.resolve(undefined)), [p.id, p.script?.caption]);
  const scenes = p.script?.scenes ?? [];
  const ready = scenes.length > 0 && scenes.every((s) => s.clip.status === "done");
  const r = p.render;

  return (
    <div className="grid2" style={{ gridTemplateColumns: "400px 1fr" }}>
      <div className="col">
        <div className="player">
          {r.status === "done" && r.path ? (
            <video src={media(r.path, r.finishedAt)} controls playsInline poster={media(r.thumbnail, r.finishedAt)} />
          ) : (
            <div style={{ display: "grid", placeItems: "center", height: "100%" }} className="muted">
              {r.status === "running" ? <span className="spinner" /> : "Not rendered yet"}
            </div>
          )}
        </div>
        {r.status === "running" && (
          <div className="col" style={{ gap: 4 }}>
            <Progress value={r.progress ?? 0} />
            <span className="muted small">{r.message}</span>
          </div>
        )}
        {r.error && <div className="notice err small">{r.error}</div>}
        {r.containsDraft && r.status === "done" && (
          <div className="notice warn small">This render contains animatic (draft) shots. Generate the animated video before posting.</div>
        )}
        <div className="row">
          {r.status === "done" && (
            <a className="btn primary" href={`/api/projects/${p.id}/download`}>
              ⬇️ Download MP4
            </a>
          )}
          {r.thumbnail && (
            <a className="btn" href={media(r.thumbnail)} download>
              🖼️ Thumbnail
            </a>
          )}
          <button disabled={!ready || !!busy || !!p.busy} onClick={() => run("render", async () => (await api.render(p.id), await reload()), "Rendering…")}>
            🔁 Re-render edit
          </button>
        </div>
        {!ready && (
          <div className="notice small">
            Some scenes aren't animated yet. <a onClick={() => go(`/project/${p.id}/scenes`)} style={{ cursor: "pointer", textDecoration: "underline" }}>Go to scenes</a>
          </div>
        )}
        <div className="muted small">Re-rendering reuses every generated clip and only re-does the edit (captions, music, branding), so it's free.</div>
      </div>

      <div className="col">
        <div className="card col">
          <h2>Publishing kit</h2>
          {!kit?.referralLink && (
            <div className="notice warn small">
              No referral link yet. <a href="#/brand">Add it in the Brand kit</a> and it'll be included in every description automatically.
            </div>
          )}
          {kit && (
            <>
              <KitBlock title="TikTok caption" text={kit.tiktok} onCopy={(t) => copy(t, toast)} />
              <KitBlock title="Instagram Reels caption" text={kit.instagram} onCopy={(t) => copy(t, toast)} />
              <KitBlock title="YouTube Shorts title" text={kit.youtube.title} onCopy={(t) => copy(t, toast)} />
              <KitBlock title="YouTube Shorts description" text={kit.youtube.description} onCopy={(t) => copy(t, toast)} />
              <KitBlock title="Pinned comment" text={kit.pinnedComment} onCopy={(t) => copy(t, toast)} />
            </>
          )}
        </div>
        {r.status === "done" && (
          <div className="card kv">
            <span className="muted">Duration</span>
            <span>{r.duration?.toFixed(1)}s</span>
            <span className="muted">Format</span>
            <span>1080×1920 · H.264 · {p.fps ?? 30}fps · AAC · −14 LUFS target</span>
            <span className="muted">File</span>
            <span className="mono">{r.path}</span>
          </div>
        )}
      </div>
    </div>
  );
}

function KitBlock({ title, text, onCopy }: { title: string; text: string; onCopy: (t: string) => void }) {
  return (
    <div className="col" style={{ gap: 4 }}>
      <div className="row between">
        <b className="small">{title}</b>
        <button className="sm ghost" onClick={() => onCopy(text)}>
          Copy
        </button>
      </div>
      <div className="mono" style={{ whiteSpace: "pre-wrap", background: "#0b0b14", padding: 10, borderRadius: 10 }}>
        {text}
      </div>
    </div>
  );
}
