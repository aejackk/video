import { useState } from "react";
import type { Character } from "../../../shared/types";
import { api, media, type Catalog } from "../api";
import { Field, useAction, useLoad } from "../ui";

export function CharactersPage({ catalog }: { catalog: Catalog }) {
  const { data: chars, setData } = useLoad(() => api.characters());
  const { data: settings } = useLoad(() => api.settings());
  const [styleId, setStyleId] = useState("");
  const [adding, setAdding] = useState(false);
  const style = styleId || settings?.defaults.styleId || "toon3d";
  return (
    <div>
      <div className="row between">
        <div>
          <h1>Recurring cast</h1>
          <p className="muted">
            Original characters that star in every video. Each one gets a reference sheet per animation style; the sheet is fed to the image model with every scene so faces, hair and outfits stay the same from shot to
            shot and video to video.
          </p>
        </div>
        <div className="row">
          <select value={style} onChange={(e) => setStyleId(e.target.value)} style={{ width: 220 }}>
            {catalog.styles.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>
          <button className="primary" onClick={() => setAdding(true)}>
            + New character
          </button>
        </div>
      </div>
      <div className="gap" />
      {adding && <NewCharacter onDone={(list) => (list && setData(list), setAdding(false))} />}
      <div className="grid2">
        {chars?.map((c) => (
          <CharacterCard key={c.id} c={c} styleId={style} onChange={setData} />
        ))}
      </div>
    </div>
  );
}

function CharacterCard({ c, styleId, onChange }: { c: Character; styleId: string; onChange: (l: Character[]) => void }) {
  const [edit, setEdit] = useState(c);
  const { busy, run } = useAction();
  const ref = c.references[styleId];
  const dirty = JSON.stringify(edit) !== JSON.stringify(c);
  return (
    <div className="card col">
      <div className="row top" style={{ gap: 14 }}>
        <div style={{ width: 220, aspectRatio: "16/9", background: "#0b0b14", borderRadius: 10, overflow: "hidden", display: "grid", placeItems: "center", flexShrink: 0 }}>
          {ref ? <img src={media(ref)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : <span className="muted small">No sheet for this style</span>}
        </div>
        <div className="col grow" style={{ gap: 6 }}>
          <div className="row" style={{ gap: 6 }}>
            <input value={edit.name} onChange={(e) => setEdit({ ...edit, name: e.target.value })} style={{ fontWeight: 700, maxWidth: 160 }} />
            <input value={edit.role} onChange={(e) => setEdit({ ...edit, role: e.target.value })} placeholder="Role" />
          </div>
          <div className="row" style={{ gap: 6 }}>
            <button className="sm" disabled={!!busy} onClick={() => run("sheet", async () => onChange(await api.characterSheet(c.id, styleId)), "Reference sheet generated")}>
              {busy === "sheet" ? <span className="spinner" /> : "🎨"} {ref ? "Regenerate" : "Generate"} sheet
            </button>
            <label className="btn sm">
              ⬆️ Upload reference
              <input
                type="file"
                accept="image/*"
                hidden
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  if (f) void run("up", async () => onChange(await api.uploadReference(c.id, styleId, f)), "Reference uploaded");
                }}
              />
            </label>
          </div>
        </div>
      </div>
      <Field label="Personality (guides acting and reactions)">
        <input value={edit.personality} onChange={(e) => setEdit({ ...edit, personality: e.target.value })} />
      </Field>
      <Field label="Appearance bible (inserted verbatim into every prompt; be specific about colours and outfit)">
        <textarea value={edit.appearance} onChange={(e) => setEdit({ ...edit, appearance: e.target.value })} rows={4} />
      </Field>
      <div className="row">
        <button disabled={!dirty || !!busy} onClick={() => run("save", async () => onChange(await api.saveCharacter(edit)), "Saved")}>
          Save
        </button>
        {dirty && edit.appearance !== c.appearance && <span className="muted small">Changing the look resets this character's reference sheets.</span>}
        <div className="grow" />
        {!c.builtIn && (
          <button className="ghost danger sm" onClick={() => confirm(`Delete ${c.name}?`) && run("del", async () => onChange(await api.deleteCharacter(c.id)))}>
            Delete
          </button>
        )}
      </div>
    </div>
  );
}

function NewCharacter({ onDone }: { onDone: (l?: Character[]) => void }) {
  const [c, setC] = useState({ name: "", role: "", personality: "", appearance: "" });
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
      <Field label="Appearance bible">
        <textarea value={c.appearance} onChange={(e) => setC({ ...c, appearance: e.target.value })} placeholder="Name: age, build, skin tone, hair, eyes, exact outfit with colours, accessories, signature details" />
      </Field>
      <div className="row">
        <button className="primary" disabled={!c.name || !c.appearance || !!busy} onClick={() => run("add", async () => onDone(await api.addCharacter(c)), "Character added")}>
          Add
        </button>
        <button className="ghost" onClick={() => onDone()}>
          Cancel
        </button>
      </div>
    </div>
  );
}
