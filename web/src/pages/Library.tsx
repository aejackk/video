import { useState } from "react";
import { api, media, type Catalog, type ProjectSummary } from "../api";
import { StatusChip, useLoad } from "../ui";

export function Library({ catalog, go }: { catalog: Catalog; go: (to: string) => void }) {
  const { data } = useLoad(() => api.projects(), [], (d) => (d?.some((p) => p.busy || ["scripting", "generating", "rendering"].includes(p.status)) ? 3000 : 15000));
  const [filter, setFilter] = useState<"all" | "rendered" | "progress" | "failed">("all");
  const list = (data ?? []).filter((p) =>
    filter === "all" ? true : filter === "rendered" ? p.status === "rendered" : filter === "failed" ? p.status === "failed" : p.status !== "rendered" && p.status !== "failed",
  );
  return (
    <div>
      <div className="row between">
        <div>
          <h1>Video library</h1>
          <p className="muted">Every video you've generated, newest first.</p>
        </div>
        <div className="row" style={{ gap: 6 }}>
          {(["all", "rendered", "progress", "failed"] as const).map((f) => (
            <span key={f} className={`chip pick ${filter === f ? "on" : ""}`} onClick={() => setFilter(f)}>
              {f === "progress" ? "in progress" : f}
            </span>
          ))}
          <button className="primary" onClick={() => go("/")}>
            ✨ New video
          </button>
        </div>
      </div>
      <div className="gap" />
      {!data ? (
        <div className="muted">Loading…</div>
      ) : list.length === 0 ? (
        <div className="card muted">Nothing here yet. Create your first video or run a batch.</div>
      ) : (
        <div className="lib">
          {list.map((p) => (
            <Tile key={p.id} p={p} styleName={catalog.styles.find((s) => s.id === p.styleId)?.name} onOpen={() => go(`/project/${p.id}/${p.status === "rendered" ? "export" : p.approved ? "scenes" : "script"}`)} />
          ))}
        </div>
      )}
    </div>
  );
}

function Tile({ p, styleName, onOpen }: { p: ProjectSummary; styleName?: string; onOpen: () => void }) {
  return (
    <div className="tile" onClick={onOpen}>
      <div className="thumb">{p.thumbnail ? <img src={media(p.thumbnail, p.render.finishedAt)} /> : "🎬"}</div>
      <div className="info">
        <b>{p.title ?? p.topic}</b>
        <div className="row" style={{ gap: 4 }}>
          <StatusChip status={p.status} label={p.busy ?? undefined} />
          <span className="chip">{p.duration}s</span>
          {p.render.containsDraft && p.status === "rendered" && <span className="chip warn">animatic</span>}
        </div>
        <span className="muted small">
          {styleName} · {p.scenesDone}/{p.scenes} scenes · {new Date(p.createdAt).toLocaleDateString()}
        </span>
        {p.status === "failed" && p.lastError && <span className="small" style={{ color: "var(--err)" }}>{p.lastError.slice(0, 120)}</span>}
      </div>
    </div>
  );
}
