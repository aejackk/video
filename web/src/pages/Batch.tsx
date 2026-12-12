import { useState } from "react";
import type { BatchOptions, Category, DurationTarget } from "../../../shared/types";
import { api, type Catalog } from "../api";
import { Field, StatusChip, useAction, useLoad } from "../ui";

export function BatchPage({ catalog, go }: { catalog: Catalog; go: (to: string) => void }) {
  const { data: batches, reload } = useLoad(() => api.batches(), [], (d) => (d?.some((b) => b.status === "planning" || b.status === "running") ? 4000 : 20000));
  const { data: projects } = useLoad(() => api.projects(), [], () => 5000);
  const { data: settings } = useLoad(() => api.settings());
  const [count, setCount] = useState(10);
  const [cats, setCats] = useState<Category[]>(["educational", "entertaining", "promotional"]);
  const [duration, setDuration] = useState<DurationTarget>(30);
  const [styleId, setStyleId] = useState("");
  const [topics, setTopics] = useState("");
  const [voices, setVoices] = useState<string[]>([]);
  const [autoRun, setAutoRun] = useState<BatchOptions["autoRun"]>("script");
  const [engine, setEngine] = useState<"blender" | "ai">("blender");
  const [direction, setDirection] = useState("");
  const { busy, run } = useAction();
  const style = styleId || settings?.defaults.styleId || "toon3d";

  return (
    <div>
      <h1>Batch studio</h1>
      <p className="muted">
        Plan and produce many videos at once. A planner gives every video a different hook, storyline, lead character, set of environments and call to action, and avoids titles already in your library.
      </p>
      <div className="gap" />
      <div className="grid2">
        <div className="card col">
          <Field label={`How many videos: ${count}`}>
            <input type="range" min={1} max={20} value={count} onChange={(e) => setCount(+e.target.value)} />
          </Field>
          <Field label="Categories to mix">
            <div className="row" style={{ gap: 6 }}>
              {(["educational", "entertaining", "promotional"] as Category[]).map((c) => (
                <span key={c} className={`chip pick ${cats.includes(c) ? "on" : ""}`} onClick={() => setCats(cats.includes(c) ? cats.filter((x) => x !== c) : [...cats, c])}>
                  {c}
                </span>
              ))}
            </div>
          </Field>
          <Field label="Duration">
            <div className="row" style={{ gap: 6 }}>
              {catalog.durations.map((d) => (
                <span key={d} className={`chip pick ${duration === d ? "on" : ""}`} onClick={() => setDuration(d)}>
                  {d}s
                </span>
              ))}
            </div>
          </Field>
          <Field label="Animation direction (shared so the channel looks consistent)">
            <select value={style} onChange={(e) => setStyleId(e.target.value)}>
              {catalog.styles.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Specific topics (optional, one per line)" hint="Leave empty and the planner picks the strongest Litbuy topics.">
            <textarea value={topics} onChange={(e) => setTopics(e.target.value)} rows={4} placeholder={catalog.topics.educational.slice(0, 3).join("\n")} />
          </Field>
        </div>
        <div className="card col">
          <Field label="Narrators to rotate through" hint="Videos alternate between the selected voices. None selected = your default narrator.">
            <div className="row" style={{ gap: 6 }}>
              {catalog.recommendedVoices.map((v) => (
                <span key={v.id} className={`chip pick ${voices.includes(v.id) ? "on" : ""}`} onClick={() => setVoices(voices.includes(v.id) ? voices.filter((x) => x !== v.id) : [...voices, v.id])}>
                  {v.gender === "female" ? "♀" : "♂"} {v.name.split(":")[0]}
                </span>
              ))}
            </div>
          </Field>
          <Field label="Engine">
            <div className="row">
              <span className={`chip pick ${engine === "blender" ? "on" : ""}`} onClick={() => (setEngine("blender"), autoRun === "animatic" && setAutoRun("storyboard"))}>
                🧊 3D (Blender)
              </span>
              <span className={`chip pick ${engine === "ai" ? "on" : ""}`} onClick={() => (setEngine("ai"), autoRun === "storyboard" && setAutoRun("animatic"))}>
                🤖 AI image-to-video
              </span>
            </div>
          </Field>
          <Field label="How far to go automatically">
            <div className="col" style={{ gap: 6 }}>
              {(engine === "blender"
                ? ([
                    ["script", "Scripts + staging only: I'll review and approve each one (recommended)"],
                    ["storyboard", "Scripts + Blender storyboards (fast draft stills)"],
                    ["render", "Everything: render every video in Blender (long on CPU)"],
                  ] as const)
                : ([
                    ["script", "Scripts only: I'll review and approve each one (recommended)"],
                    ["animatic", "Scripts + animatic previews (free, draft visuals)"],
                    ["final", "Everything: fully animated videos (uses paid generation)"],
                  ] as const)
              ).map(([v, label]) => (
                <label key={v} className="row" style={{ gap: 8, cursor: "pointer" }}>
                  <input type="radio" checked={autoRun === v} onChange={() => setAutoRun(v)} /> {label}
                </label>
              ))}
            </div>
          </Field>
          {autoRun !== "script" && <div className="notice warn small">Auto-run approves scripts without your review. Check each video's claim warnings before posting.</div>}
          <Field label="Direction for the whole batch (optional)">
            <textarea value={direction} onChange={(e) => setDirection(e.target.value)} placeholder="e.g. Lean into sneaker culture this week; one video should feature Dex's beginner mistakes." />
          </Field>
          <button
            className="primary"
            disabled={!!busy || !cats.length}
            onClick={() =>
              run(
                "batch",
                async () => {
                  await api.createBatch({
                    count,
                    categories: cats,
                    duration,
                    styleId: style,
                    topics: topics.split("\n").map((t) => t.trim()).filter(Boolean),
                    narratorVoiceIds: voices,
                    autoRun,
                    engine,
                    extraDirection: direction || undefined,
                  });
                  await reload();
                },
                "Batch started: planning briefs…",
              )
            }
          >
            📦 Generate {count} videos
          </button>
        </div>
      </div>

      <h2 style={{ marginTop: 24 }}>Batches</h2>
      {!batches?.length && <div className="card muted">No batches yet.</div>}
      {batches?.map((b) => {
        const ps = (projects ?? []).filter((p) => p.batchId === b.id);
        return (
          <div key={b.id} className="card col">
            <div className="row between">
              <div className="row">
                <StatusChip status={b.status === "done" ? "done" : b.status === "failed" ? "failed" : "running"} label={b.status} />
                <b>{b.count} videos</b>
                <span className="muted small">
                  {b.options.duration}s · {b.options.categories.join(", ")} · auto: {b.options.autoRun} · {new Date(b.createdAt).toLocaleString()}
                </span>
              </div>
            </div>
            {b.error && <div className="notice err small">{b.error}</div>}
            <div className="col" style={{ gap: 4 }}>
              {ps.map((p) => (
                <div key={p.id} className="row" style={{ cursor: "pointer" }} onClick={() => go(`/project/${p.id}/${p.status === "rendered" ? "export" : "script"}`)}>
                  <StatusChip status={p.status} label={p.busy ?? undefined} />
                  <span>{p.title ?? p.topic}</span>
                  <span className="muted small">{p.category}</span>
                  {p.status === "failed" && p.lastError && <span className="small" style={{ color: "var(--err)" }}>{p.lastError.slice(0, 100)}</span>}
                </div>
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
}
