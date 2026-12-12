import { useState } from "react";
import type { Category, DurationTarget } from "../../../shared/types";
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
  const [cast, setCast] = useState<string[]>(["kai", "nova", "bo"]);
  const [direction, setDirection] = useState("");
  const { busy, run } = useAction();
  const style = styleId || settings?.defaults.styleId || "toon3d";

  const create = (blank: boolean) =>
    run("create", async () => {
      const p = await api.createProject({ topic, category, duration, styleId: style, castIds: cast, extraDirection: direction || undefined, blank });
      go(`/project/${p.id}/script`);
    });

  return (
    <div>
      <h1>New animated video</h1>
      <p className="muted">Pick a topic and a direction. Claude writes the script and shot list; you edit and approve it before anything is animated.</p>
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
          <Field label="Animation direction (locked for the whole video)">
            <div className="col" style={{ gap: 6 }}>
              {catalog.styles.map((s) => (
                <div
                  key={s.id}
                  className={`chip pick ${style === s.id ? "on" : ""}`}
                  style={{ borderRadius: 10, padding: "8px 12px", display: "block" }}
                  onClick={() => setStyleId(s.id)}
                >
                  <b>{s.name}</b>
                  <div className="muted small" style={{ fontWeight: 400 }}>
                    {s.description}
                  </div>
                </div>
              ))}
            </div>
          </Field>
        </div>
      </div>

      <div className="card col" style={{ marginTop: 14 }}>
        <h2>3 · Cast</h2>
        <p className="muted small">Recurring original characters keep the channel recognisable. Their reference sheets keep faces and outfits consistent across scenes.</p>
        <div className="row">
          {chars?.map((c) => {
            const on = cast.includes(c.id);
            const ref = c.references[style];
            return (
              <div
                key={c.id}
                className={`chip pick ${on ? "on" : ""}`}
                style={{ borderRadius: 12, padding: 8, gap: 10 }}
                onClick={() => setCast(on ? cast.filter((x) => x !== c.id) : [...cast, c.id])}
              >
                {ref ? <img src={media(ref)} style={{ width: 54, height: 34, objectFit: "cover", borderRadius: 6 }} /> : <span style={{ fontSize: 20 }}>🧩</span>}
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
        <span className="muted small">Next: edit &amp; approve the script → choose a narrator → generate the animation → export.</span>
      </div>
    </div>
  );
}
