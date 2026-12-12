import { api, type Catalog } from "./api";
import { ToastProvider, useLoad, useRoute } from "./ui";
import { NewVideo } from "./pages/NewVideo";
import { Library } from "./pages/Library";
import { ProjectPage } from "./pages/Project";
import { BatchPage } from "./pages/Batch";
import { CharactersPage } from "./pages/Characters";
import { BrandPage } from "./pages/Brand";
import { SettingsPage } from "./pages/Settings";

const NAV = [
  { to: "", icon: "✨", label: "New video" },
  { to: "library", icon: "🎞️", label: "Library" },
  { to: "batch", icon: "📦", label: "Batch studio" },
  { to: "characters", icon: "🧑‍🎤", label: "Characters" },
  { to: "brand", icon: "🎨", label: "Brand kit" },
  { to: "settings", icon: "⚙️", label: "Settings & keys" },
];

export function App() {
  const [route, go] = useRoute();
  const { data: catalog } = useLoad<Catalog>(() => api.catalog());
  const { data: status } = useLoad(() => api.status(), [route[0]]);
  const page = route[0] ?? "";
  return (
    <ToastProvider>
      <div className="app">
        <aside className="sidebar">
          <div className="logo">
            🎬 <span>Litbuy Toon Studio</span>
          </div>
          {NAV.map((n) => (
            <a key={n.to} className={`nav ${page === n.to || (n.to === "library" && page === "project") ? "active" : ""}`} href={`#/${n.to}`}>
              <span>{n.icon}</span> {n.label}
            </a>
          ))}
          <div className="grow" />
          {status && (
            <div className="card" style={{ padding: 12 }}>
              <div className="small muted" style={{ marginBottom: 6, fontWeight: 700 }}>
                PIPELINE
              </div>
              {status.providers.map((p) => (
                <div key={p.id} className="small" title={p.detail} style={{ display: "flex", gap: 6, padding: "2px 0" }}>
                  <span>{p.configured ? "🟢" : "🟠"}</span>
                  <span>{p.label}</span>
                </div>
              ))}
              {!status.brandReady && (
                <a className="small" href="#/brand" style={{ color: "var(--warn)", display: "block", marginTop: 6 }}>
                  Upload the official logo →
                </a>
              )}
              {!status.referralSet && (
                <a className="small" href="#/brand" style={{ color: "var(--warn)", display: "block", marginTop: 2 }}>
                  Add your referral link →
                </a>
              )}
            </div>
          )}
        </aside>
        <main className="main">
          {!catalog ? (
            <div className="muted">Loading…</div>
          ) : page === "" ? (
            <NewVideo catalog={catalog} go={go} />
          ) : page === "library" ? (
            <Library catalog={catalog} go={go} />
          ) : page === "project" && route[1] ? (
            <ProjectPage id={route[1]} tab={route[2]} catalog={catalog} go={go} />
          ) : page === "batch" ? (
            <BatchPage catalog={catalog} go={go} />
          ) : page === "characters" ? (
            <CharactersPage catalog={catalog} />
          ) : page === "brand" ? (
            <BrandPage />
          ) : page === "settings" ? (
            <SettingsPage catalog={catalog} />
          ) : (
            <div>Not found</div>
          )}
        </main>
      </div>
    </ToastProvider>
  );
}
