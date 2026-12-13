import { useState } from "react";
import type { Character, NarratorConfig } from "../../../shared/types";
import { api, media, type Catalog } from "../api";
import { Field, useAction, useLoad, useToast } from "../ui";

export function CharactersPage({ catalog }: { catalog: Catalog }) {
  const { data: chars, setData } = useLoad(() => api.characters());
  const { data: settings } = useLoad(() => api.settings());
  const [adding, setAdding] = useState(false);
  const { busy, run } = useAction();
  const [lib, setLib] = useState<string>();
  const style = settings?.defaults.styleId || "toon3d";
  return (
    <div>
      <div className="row between">
        <div>
          <h1>Character library</h1>
          <p className="muted">
            Original rigged 3D characters, built in Blender from these specs. A character looks identical in every scene and every video because the same spec builds it every time. Each one has their own voice.
          </p>
        </div>
        <div className="row">
          <button
            disabled={!!busy}
            title="One .blend with every character (rigged) and every prop marked as assets for Blender's Asset Browser"
            onClick={() => run("lib", async () => setLib((await api.buildLibrary()).url), "Asset library built")}
          >
            {busy === "lib" ? <span className="spinner" /> : "📚"} Build Blender asset library
          </button>
          {lib && (
            <a className="btn" href={lib} download>
              ⬇️ litbuy_toon_assets.blend
            </a>
          )}
          <button className="primary" onClick={() => setAdding(true)}>
            + New character
          </button>
        </div>
      </div>
      <div className="gap" />
      {adding && <NewCharacter catalog={catalog} onDone={(list) => (list && setData(list), setAdding(false))} />}
      <div className="grid2">
        {chars?.map((c) => (
          <CharacterCard key={c.id} c={c} catalog={catalog} styleId={style} onChange={setData} />
        ))}
      </div>
    </div>
  );
}

const COLOR_KEYS: [string, string][] = [
  ["skinTone", "Skin"],
  ["hairColor", "Hair"],
  ["topColor", "Top"],
  ["topColor2", "Sleeves / panels"],
  ["innerColor", "Inner shirt"],
  ["bottomColor", "Bottoms"],
  ["shoeColor", "Shoes"],
  ["shoeColor2", "Shoe accent"],
  ["hatColor", "Hat"],
  ["gearColor", "Bags / gear"],
  ["layerColor", "Vest"],
  ["accentColor", "Accents / trims"],
  ["bodyColor", "Robot / box body"],
  ["glowColor", "Robot glow"],
];

export function SpecEditor({ spec, onChange, catalog }: { spec: Record<string, unknown>; onChange: (s: Record<string, unknown>) => void; catalog: Catalog }) {
  const e = catalog.engine;
  const full = { ...e.characterDefaults, ...spec };
  const set = (k: string, v: unknown) => onChange({ ...spec, [k]: v });
  const sel = (k: string, label: string, opts: string[]) => (
    <Field label={label}>
      <select value={String(full[k] ?? "")} onChange={(ev) => set(k, ev.target.value)}>
        {opts.map((o) => (
          <option key={o} value={o}>
            {o ? o.replace(/_/g, " ") : "default"}
          </option>
        ))}
      </select>
    </Field>
  );
  const acc = (full.accessories as string[]) ?? [];
  const human = full.species === "human";
  return (
    <div className="col" style={{ gap: 8 }}>
      <div className="grid3">
        {sel("species", "Species", e.species)}
        {sel("bodyType", "Body", e.bodyTypes)}
        {human && sel("eyeStyle", "Eyes", ["dot", "round"])}
        {human && sel("hairStyle", "Hair", e.hairStyles)}
        {human && sel("top", "Top", e.tops)}
        {human && sel("bottom", "Bottoms", e.bottoms)}
        {human && sel("shoes", "Shoes", e.shoes)}
        {human && sel("topPattern", "Top fabric", ["", ...(e.patterns ?? [])])}
        {human && sel("bottomPattern", "Bottoms fabric", ["", ...(e.patterns ?? [])])}
        {human && sel("layer", "Layer", e.layers ?? [""])}
        {human && sel("metal", "Jewellery", e.metals ?? ["gold"])}
      </div>
      {human && (
        <Field label="Accessories">
          <div className="row" style={{ gap: 6 }}>
            {e.accessories.map((a) => (
              <span key={a} className={`chip pick ${acc.includes(a) ? "on" : ""}`} onClick={() => set("accessories", acc.includes(a) ? acc.filter((x) => x !== a) : [...acc, a])}>
                {a.replace(/_/g, " ")}
              </span>
            ))}
          </div>
        </Field>
      )}
      <div className="row" style={{ gap: 10, flexWrap: "wrap" }}>
        {COLOR_KEYS.filter(([k]) => (human ? !["bodyColor", "glowColor"].includes(k) : ["bodyColor", "glowColor"].includes(k))).map(([k, label]) => (
          <label key={k} className="small" style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <input type="color" value={String(full[k] || "#888888")} onChange={(ev) => set(k, ev.target.value)} style={{ width: 34, height: 26, padding: 0 }} />
            {label}
          </label>
        ))}
      </div>
    </div>
  );
}

function VoicePicker({ voice, onChange, catalog }: { voice?: NarratorConfig; onChange: (v: NarratorConfig) => void; catalog: Catalog }) {
  const toast = useToast();
  const v: NarratorConfig = voice ?? { provider: "elevenlabs", voiceId: catalog.recommendedVoices[0].id, speed: 1.05, stability: 0.4, style: 0.4 };
  const known = catalog.recommendedVoices.some((r) => r.id === v.voiceId);
  const { busy, run } = useAction();
  return (
    <div className="row" style={{ gap: 6 }}>
      <select
        value={known ? v.voiceId : "custom"}
        onChange={(e) => {
          const r = catalog.recommendedVoices.find((x) => x.id === e.target.value);
          if (r) onChange({ ...v, provider: "elevenlabs", voiceId: r.id, voiceName: r.name.split(":")[0] });
        }}
        style={{ maxWidth: 260 }}
      >
        {catalog.recommendedVoices.map((r) => (
          <option key={r.id} value={r.id}>
            {r.gender === "female" ? "♀" : "♂"} {r.name}
          </option>
        ))}
        {!known && <option value="custom">Custom: {v.voiceName ?? v.voiceId}</option>}
      </select>
      <input value={v.voiceId} onChange={(e) => onChange({ ...v, voiceId: e.target.value.trim(), voiceName: undefined })} placeholder="ElevenLabs voice id" style={{ maxWidth: 200 }} title="Any ElevenLabs voice id" />
      <input type="number" step={0.05} min={0.7} max={1.2} value={v.speed} onChange={(e) => onChange({ ...v, speed: Number(e.target.value) })} style={{ width: 70 }} title="Speed" />
      <button
        className="sm"
        disabled={!!busy}
        onClick={() =>
          run("pv", async () => {
            const { url } = await api.previewVoice(v, "Yo, wait till you see what just landed on my doorstep.");
            new Audio(url).play().catch(() => toast("Could not play audio", "err"));
          })
        }
      >
        {busy ? <span className="spinner" /> : "🔊"}
      </button>
    </div>
  );
}

function CharacterCard({ c, catalog, styleId, onChange }: { c: Character; catalog: Catalog; styleId: string; onChange: (l: Character[]) => void }) {
  const [edit, setEdit] = useState(c);
  const [view, setView] = useState<"front" | "threeQuarter">("threeQuarter");
  const [aiTools, setAiTools] = useState(false);
  const { busy, run } = useAction();
  const dirty = JSON.stringify({ ...edit, preview: null }) !== JSON.stringify({ ...c, preview: null });
  const specDirty = JSON.stringify(edit.spec ?? {}) !== JSON.stringify(c.spec ?? {});
  const img = c.preview?.[view];
  const save = async () => {
    const list = await api.saveCharacter(edit);
    onChange(list);
    return list;
  };
  return (
    <div className="card col">
      <div className="row top" style={{ gap: 14 }}>
        <div style={{ width: 170, flexShrink: 0 }}>
          <div style={{ width: 170, aspectRatio: "9/16", background: "#0b0b14", borderRadius: 10, overflow: "hidden", display: "grid", placeItems: "center" }}>
            {img ? <img src={media(img, c.preview?.hash)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : <span className="muted small" style={{ padding: 10, textAlign: "center" }}>Render a 3D preview →</span>}
          </div>
          {c.preview && (
            <div className="row" style={{ gap: 4, marginTop: 6 }}>
              <span className={`chip pick ${view === "front" ? "on" : ""}`} onClick={() => setView("front")}>
                front
              </span>
              <span className={`chip pick ${view === "threeQuarter" ? "on" : ""}`} onClick={() => setView("threeQuarter")}>
                ¾
              </span>
              {c.preview.blend && (
                <a className="chip" href={media(c.preview.blend)} download title="Rigged character .blend">
                  .blend
                </a>
              )}
            </div>
          )}
        </div>
        <div className="col grow" style={{ gap: 8 }}>
          <div className="row" style={{ gap: 6 }}>
            <input value={edit.name} onChange={(e) => setEdit({ ...edit, name: e.target.value })} style={{ fontWeight: 700, maxWidth: 140 }} />
            <input value={edit.role} onChange={(e) => setEdit({ ...edit, role: e.target.value })} placeholder="Role" />
          </div>
          <Field label="Personality (drives dialogue and acting)">
            <input value={edit.personality} onChange={(e) => setEdit({ ...edit, personality: e.target.value })} />
          </Field>
          <Field label="Voice">
            <VoicePicker voice={edit.voice} catalog={catalog} onChange={(voice) => setEdit({ ...edit, voice })} />
          </Field>
          <SpecEditor spec={edit.spec ?? {}} catalog={catalog} onChange={(spec) => setEdit({ ...edit, spec })} />
        </div>
      </div>
      <div className="row">
        <button disabled={!dirty || !!busy} onClick={() => run("save", save, "Saved")}>
          Save
        </button>
        <button
          className="primary"
          disabled={!!busy}
          onClick={() =>
            run(
              "preview",
              async () => {
                if (dirty) await save();
                onChange(await api.characterPreview(c.id, !specDirty && !!c.preview));
              },
              "3D preview rendered",
            )
          }
        >
          {busy === "preview" ? <span className="spinner" /> : "🧊"} {busy === "preview" ? "Rendering in Blender…" : dirty ? "Save + render 3D preview" : "Render 3D preview"}
        </button>
        <div className="grow" />
        <button className="ghost sm" onClick={() => setAiTools(!aiTools)}>
          AI-engine sheet {aiTools ? "▴" : "▾"}
        </button>
        {!c.builtIn && (
          <button className="ghost danger sm" onClick={() => confirm(`Delete ${c.name}?`) && run("del", async () => onChange(await api.deleteCharacter(c.id)))}>
            Delete
          </button>
        )}
      </div>
      {aiTools && (
        <div className="col" style={{ gap: 8, borderTop: "1px solid var(--line)", paddingTop: 10 }}>
          <span className="muted small">Only used by the optional AI image/video engine (not Blender).</span>
          <Field label="Appearance bible (inserted into AI image prompts)">
            <textarea value={edit.appearance} onChange={(e) => setEdit({ ...edit, appearance: e.target.value })} rows={3} />
          </Field>
          <div className="row" style={{ gap: 6 }}>
            {c.references[styleId] && <img src={media(c.references[styleId])} style={{ height: 60, borderRadius: 6 }} />}
            <button className="sm" disabled={!!busy} onClick={() => run("sheet", async () => onChange(await api.characterSheet(c.id, styleId)), "Reference sheet generated")}>
              🎨 {c.references[styleId] ? "Regenerate" : "Generate"} AI sheet
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

function NewCharacter({ catalog, onDone }: { catalog: Catalog; onDone: (l?: Character[]) => void }) {
  const [c, setC] = useState<Partial<Character>>({ name: "", role: "", personality: "", appearance: "", spec: { top: "hoodie", bottom: "cargo", hairStyle: "spiky", shoes: "chunky", accessories: ["chain"] } });
  const { busy, run } = useAction();
  return (
    <div className="card col" style={{ marginBottom: 14 }}>
      <h2>New character</h2>
      <div className="grid3">
        <Field label="Name">
          <input value={c.name} onChange={(e) => setC({ ...c, name: e.target.value })} />
        </Field>
        <Field label="Role">
          <input value={c.role} onChange={(e) => setC({ ...c, role: e.target.value })} placeholder="e.g. Thrift-flipper rival" />
        </Field>
        <Field label="Personality">
          <input value={c.personality} onChange={(e) => setC({ ...c, personality: e.target.value })} />
        </Field>
      </div>
      <Field label="Voice">
        <VoicePicker voice={c.voice} catalog={catalog} onChange={(voice) => setC({ ...c, voice })} />
      </Field>
      <SpecEditor spec={c.spec ?? {}} catalog={catalog} onChange={(spec) => setC({ ...c, spec })} />
      <div className="row">
        <button className="primary" disabled={!c.name || !!busy} onClick={() => run("add", async () => onDone(await api.addCharacter(c)), "Character added. Render a 3D preview to see them.")}>
          Add
        </button>
        <button className="ghost" onClick={() => onDone()}>
          Cancel
        </button>
      </div>
    </div>
  );
}
