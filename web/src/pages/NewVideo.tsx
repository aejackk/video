import { useState } from "react";
import type { Category, DurationTarget, RenderEngine, RenderQuality } from "../../../shared/types";
import { api, media, type Catalog } from "../api";
import { Field, useAction, useLoad } from "../ui";

const CATS: { id: Category; label: string; blurb: string }[] = [
  { id: "educational", label: "📚 Educational", blurb: "Explain how Litbuy and China shopping work" },
  { id: "entertaining", label: "🍿 Entertaining", blurb: "Stories, surprises, mistakes, discoveries" },
  { id: "promotional", label: "🚀 Promotional", blurb: "Benefits and reasons to sign up" },
];

export function NewVideo({ catalog, go }: { catalog: Catalog; go: (to: string) => void }) {
  const { data: settings } = useLoad(() => api.settings());
  const { data: chars } = useLoad(() => api.characters());
  const [category, setCategory] = useState<Category>("educational");
  const [topic, setTopic] = useState("");
  const [duration, setDuration] = useState<DurationTarget>(30);
  const [styleId, setStyleId] = useState<string>("");
  const [cast, setCast] = useState<string[]>(["kai", "nova"]);
  const [engine, setEngine] = useState<RenderEngine>("blender");
  const [quality, setQuality] = useState<RenderQuality | "">("");
  const [fps, setFps] = useState<30 | 60>(30);
  const [direction, setDirection] = useState("");
  const { busy, run } = useAction();
  const style = styleId || settings?.defaults.styleId || "toon3d";

  const create = (blank: boolean) =>
    run("create", async () => {
      const p = await api.createProject({
        topic, category, duration, styleId: style, castIds: cast, extraDirection: direction || undefined, blank,
        engine, renderQuality: quality || undefined, fps,
      });
      go(`/project/${p.id}/script`);
    });

  return (
    <div>
      <h1>New animated video</h1>
      <p className="muted">
        Pick a topic and a cast. Claude writes the story, dialogue and staging; you edit the script and check the storyboard before anything is rendered.
      </p>
      <div className="gap" />
      <div className="grid2" style={{ gridTemplateColumns: "1.3fr 1fr" }}>
        <div className="card col">
          <h2>1 · Topic</h2>
          <div className="row">
            {CATS.map((c) => (
              <span key={c.id} className={`chip pick ${category === c.id ? "on" : ""}`} onClick={() => setCategory(c.id)} title={c.blurb}>
                {c.label}
              </span>
            ))}
          </div>
          <Field label="Video topic">
            <input value={topic} onChange={(e) => setTopic(e.target.value)} placeholder="e.g. What QC pictures are and why they matter" autoFocus />
          </Field>
          <div className="row" style={{ gap: 6 }}>
            {catalog.topics[category].map((t) => (
              <span key={t} className={`chip pick ${topic === t ? "on" : ""}`} onClick={() => setTopic(t)}>
                {t}
              </span>
            ))}
          </div>
          <Field label="Extra direction (optional)" hint="Anything the writer should know: a joke to include, a product type to feature, a tone…">
            <textarea value={direction} onChange={(e) => setDirection(e.target.value)} placeholder="e.g. Feature chunky retro sneakers and a silver chain. Make Dex the butt of the joke." />
          </Field>
        </div>

        <div className="card col">
          <h2>2 · Format</h2>
          <Field label="Duration">
            <div className="row">
              {catalog.durations.map((d) => (
                <span key={d} className={`chip pick ${duration === d ? "on" : ""}`} onClick={() => setDuration(d)}>
                  {d}s
                </span>
              ))}
            </div>
          </Field>
          <Field label="Animation engine">
            <div className="col" style={{ gap: 6 }}>
              <div className={`chip pick ${engine === "blender" ? "on" : ""}`} style={{ borderRadius: 10, padding: "8px 12px", display: "block" }} onClick={() => setEngine("blender")}>
                <b>🧊 3D cartoon (Blender, local)</b>
                <div className="muted small" style={{ fontWeight: 400 }}>
                  Real 3D animation: rigged characters walk, talk with lip sync, use phones and open packages in 3D sets with real cameras. Renders on this machine (no per-video cost; a GPU makes it much faster).
                </div>
              </div>
              <div className={`chip pick ${engine === "ai" ? "on" : ""}`} style={{ borderRadius: 10, padding: "8px 12px", display: "block" }} onClick={() => setEngine("ai")}>
                <b>🤖 AI image-to-video (fal.ai, paid)</b>
                <div className="muted small" style={{ fontWeight: 400 }}>
                  AI keyframes animated by Kling / Seedance / Veo. Narrator voiceover only, no lip sync; characters may drift between shots.
                </div>
              </div>
            </div>
          </Field>
          {engine === "blender" ? (
            <div className="grid2">
              <Field label="Render quality" hint="Draft is fast for checking; Standard/Final for posting.">
                <select value={quality} onChange={(e) => setQuality(e.target.value as RenderQuality)}>
                  <option value="">Default (Settings)</option>
                  <option value="draft">Draft (Workbench, very fast)</option>
                  <option value="standard">Standard (EEVEE, 540p→1080p)</option>
                  <option value="final">Final (EEVEE, full 1080×1920)</option>
                  <option value="cycles">Cycles (path traced, slowest)</option>
                </select>
              </Field>
              <Field label="Frame rate">
                <select value={fps} onChange={(e) => setFps(Number(e.target.value) as 30 | 60)}>
                  <option value={30}>30 fps</option>
                  <option value={60}>60 fps (2× render time)</option>
                </select>
              </Field>
            </div>
          ) : (
            <Field label="Animation direction (locked for the whole video)">
              <select value={style} onChange={(e) => setStyleId(e.target.value)}>
                {catalog.styles.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name}
                  </option>
                ))}
              </select>
            </Field>
          )}
        </div>
      </div>

      <div className="card col" style={{ marginTop: 14 }}>
        <h2>3 · Cast</h2>
        <p className="muted small">Recurring original characters keep the channel recognisable. Each has a fixed 3D model and their own voice. Pick 1-4.</p>
        <div className="row">
          {chars?.map((c) => {
            const on = cast.includes(c.id);
            const ref = engine === "blender" ? c.preview?.front : c.references[style];
            return (
              <div
                key={c.id}
                className={`chip pick ${on ? "on" : ""}`}
                style={{ borderRadius: 12, padding: 8, gap: 10 }}
                onClick={() => setCast(on ? cast.filter((x) => x !== c.id) : [...cast, c.id])}
              >
                {ref ? (
                  <img src={media(ref)} style={engine === "blender" ? { width: 34, height: 54, objectFit: "cover", borderRadius: 6 } : { width: 54, height: 34, objectFit: "cover", borderRadius: 6 }} />
                ) : (
                  <span style={{ fontSize: 20 }}>🧩</span>
                )}
                <span>
                  <b>{c.name}</b>
                  <div className="muted small" style={{ fontWeight: 400 }}>
                    {c.role}
                  </div>
                </span>
              </div>
            );
          })}
        </div>
      </div>

      <div className="row" style={{ marginTop: 18 }}>
        <button className="primary" disabled={!topic.trim() || !!busy} onClick={() => create(false)}>
          {busy ? <span className="spinner" /> : "✍️"} Generate script
        </button>
        <button disabled={!topic.trim() || !!busy} onClick={() => create(true)}>
          Write it myself (blank script)
        </button>
        <span className="muted small">
          {engine === "blender"
            ? "Next: edit the script & staging → draw the storyboard → approve → render in Blender → export."
            : "Next: edit & approve the script → choose a narrator → generate the animation → export."}
        </span>
      </div>
    </div>
  );
}
