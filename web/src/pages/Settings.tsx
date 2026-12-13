import { useEffect, useState } from "react";
import type { Settings } from "../../../shared/types";
import { api, type Catalog } from "../api";
import { Field, useAction, useLoad } from "../ui";

type S = Settings & { keySources: Record<string, string> };

const KEYS: { id: keyof Settings["keys"]; label: string; env: string; what: string; url: string }[] = [
  { id: "anthropic", label: "Anthropic (Claude)", env: "ANTHROPIC_API_KEY", what: "Script writing, storyboards, batch planning", url: "https://console.anthropic.com" },
  { id: "fal", label: "fal.ai", env: "FAL_KEY", what: "Keyframes (Nano Banana Pro / Seedream) and animation (Kling / Seedance / Veo)", url: "https://fal.ai/dashboard/keys" },
  { id: "elevenlabs", label: "ElevenLabs", env: "ELEVENLABS_API_KEY", what: "Narration with word timestamps, sound effects, music", url: "https://elevenlabs.io/app/settings/api-keys" },
  { id: "openai", label: "OpenAI (optional)", env: "OPENAI_API_KEY", what: "Alternative script writer, images and narration", url: "https://platform.openai.com/api-keys" },
];

export function SettingsPage({ catalog }: { catalog: Catalog }) {
  const { data, setData } = useLoad(() => api.settings());
  const { data: music, setData: setMusic } = useLoad(() => api.music());
  const { data: chars } = useLoad(() => api.characters());
  const [s, setS] = useState<S>();
  const [keys, setKeys] = useState<Record<string, string>>({});
  const { busy, run } = useAction();
  useEffect(() => setS(data), [data]);
  if (!s) return <div className="muted">Loading…</div>;
  const set = <K extends keyof Settings>(k: K, v: Partial<Settings[K]>) => setS({ ...s, [k]: { ...(s[k] as object), ...v } } as S);

  const save = () =>
    run(
      "save",
      async () => {
        const { keySources: _ignored, keys: _k, ...rest } = s;
        const next = await api.saveSettings({ ...rest, keys: keys as Settings["keys"] });
        setData(next);
        setKeys({});
      },
      "Settings saved",
    );

  return (
    <div>
      <h1>Settings & API keys</h1>
      <p className="muted">Keys are stored locally in data/settings.json (or read from environment variables, which take priority). They never leave your machine except to call the provider they belong to.</p>
      <div className="gap" />
      <div className="card col">
        <h2>API keys</h2>
        {KEYS.map((k) => (
          <div key={k.id} className="grid2" style={{ gridTemplateColumns: "260px 1fr", alignItems: "center" }}>
            <div>
              <b>{k.label}</b>
              <div className="muted small">{k.what}</div>
              <a className="small muted" href={k.url} target="_blank" rel="noreferrer">
                Get a key ↗
              </a>
            </div>
            <div className="row" style={{ flexWrap: "nowrap" }}>
              <input
                type="password"
                placeholder={s.keys[k.id] ? `${s.keys[k.id]} (saved${s.keySources[k.id] === "env" ? ` via ${k.env}` : ""})` : `Paste key or set ${k.env}`}
                value={keys[k.id] ?? ""}
                onChange={(e) => setKeys({ ...keys, [k.id]: e.target.value })}
                disabled={s.keySources[k.id] === "env"}
              />
              {s.keys[k.id] && s.keySources[k.id] !== "env" && (
                <button className="sm ghost danger" onClick={() => setKeys({ ...keys, [k.id]: "" })}>
                  Clear
                </button>
              )}
            </div>
          </div>
        ))}
      </div>

      <div className="card col" style={{ marginTop: 14 }}>
        <h2>🧊 3D engine (Blender, runs locally)</h2>
        <div className="muted small">
          Real 3D animation is built and rendered by Blender on this machine: no per-video cost, but render time depends on your hardware. A GPU (NVIDIA / AMD / Apple Silicon) is many times faster than CPU-only.
        </div>
        <div className="grid3">
          <label className="field">
            Blender binary
            <input value={s.blender.path} onChange={(e) => set("blender", { path: e.target.value })} placeholder="blender (on PATH) or BLENDER_PATH" />
          </label>
          <label className="field">
            Default render quality
            <select value={s.blender.quality} onChange={(e) => set("blender", { quality: e.target.value as Settings["blender"]["quality"] })}>
              <option value="draft">Draft: Workbench, very fast (checking timing)</option>
              <option value="standard">Standard: EEVEE 540×960 upscaled</option>
              <option value="final">Final: EEVEE full 1080×1920</option>
              <option value="cycles">Cycles: path traced (slowest, best light)</option>
            </select>
          </label>
          <label className="field">
            Timeout per Blender job (minutes)
            <input type="number" min={5} value={s.blender.timeoutMinutes} onChange={(e) => set("blender", { timeoutMinutes: Number(e.target.value) })} />
          </label>
          <label className="field">
            Parallel Blender jobs
            <input type="number" min={1} max={4} value={s.blender.concurrency} onChange={(e) => set("blender", { concurrency: Number(e.target.value) })} />
            <span className="muted small" style={{ fontWeight: 400 }}>
              1 is best unless you have several GPUs: each job already uses every CPU thread.
            </span>
          </label>
          <label className="field">
            <span>
              <input type="checkbox" checked={s.blender.onTwos} onChange={(e) => set("blender", { onTwos: e.target.checked })} style={{ width: "auto", marginRight: 6 }} />
              Animate on twos
            </span>
            <span className="muted small" style={{ fontWeight: 400 }}>
              Classic cartoon timing (every pose held 2 frames). Halves render time.
            </span>
          </label>
        </div>
      </div>

      <div className="grid2" style={{ marginTop: 14 }}>
        <div className="card col">
          <h2>Script writer</h2>
          <Field label="Provider">
            <select value={s.llm.provider} onChange={(e) => set("llm", { provider: e.target.value as "anthropic" })}>
              <option value="anthropic">Anthropic Claude (recommended)</option>
              <option value="openai">OpenAI</option>
            </select>
          </Field>
          {s.llm.provider === "anthropic" ? (
            <Field label="Claude model">
              <input value={s.llm.anthropicModel} onChange={(e) => set("llm", { anthropicModel: e.target.value })} />
            </Field>
          ) : (
            <Field label="OpenAI model">
              <input value={s.llm.openaiModel} onChange={(e) => set("llm", { openaiModel: e.target.value })} />
            </Field>
          )}

          <h2 style={{ marginTop: 8 }}>Keyframe images</h2>
          <Field label="Provider">
            <select value={s.image.provider} onChange={(e) => set("image", { provider: e.target.value as "fal" })}>
              <option value="fal">fal.ai (recommended)</option>
              <option value="openai">OpenAI gpt-image</option>
              <option value="draft">Draft storyboard cards only (no AI)</option>
            </select>
          </Field>
          {s.image.provider === "fal" && (
            <Field label="Image model (multi-reference edit for character consistency)">
              <select
                value={s.image.falEditModel}
                onChange={(e) => {
                  const m = catalog.imageModels.find((x) => x.id === e.target.value)!;
                  set("image", { falEditModel: m.id, falModel: m.t2i });
                }}
              >
                {catalog.imageModels.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.label}: {m.notes}
                  </option>
                ))}
              </select>
            </Field>
          )}

          <h2 style={{ marginTop: 8 }}>Animation</h2>
          <Field label="Provider">
            <select value={s.video.provider} onChange={(e) => set("video", { provider: e.target.value as "fal" })}>
              <option value="fal">fal.ai image-to-video (real animation)</option>
              <option value="animatic">Animatic only (camera moves on keyframes; drafts)</option>
            </select>
          </Field>
          {s.video.provider === "fal" && (
            <>
              <Field label="Video model">
                <select
                  value={s.video.falModel}
                  onChange={(e) => {
                    const m = catalog.videoModels.find((x) => x.id === e.target.value)!;
                    setS({ ...s, video: { ...s.video, falModel: m.id }, pricing: { ...s.pricing, videoPerSecond: m.pricePerSecond } });
                  }}
                >
                  {catalog.videoModels.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.label}
                    </option>
                  ))}
                </select>
              </Field>
              <div className="muted small">{catalog.videoModels.find((m) => m.id === s.video.falModel)?.notes}</div>
              <Field label="Resolution">
                <select value={s.video.resolution} onChange={(e) => set("video", { resolution: e.target.value as "1080p" })}>
                  <option value="1080p">1080p (best)</option>
                  <option value="720p">720p (cheaper/faster)</option>
                </select>
              </Field>
            </>
          )}
        </div>

        <div className="card col">
          <h2>Narration</h2>
          <Field label="ElevenLabs model">
            <select value={s.tts.elevenModel} onChange={(e) => set("tts", { elevenModel: e.target.value })}>
              {["eleven_v4", "eleven_v3", "eleven_multilingual_v2", "eleven_turbo_v2_5", "eleven_flash_v2_5"].map((m) => (
                <option key={m}>{m}</option>
              ))}
            </select>
          </Field>

          <h2 style={{ marginTop: 8 }}>Music & sound</h2>
          <Field label="Background music">
            <select value={s.audio.music} onChange={(e) => set("audio", { music: e.target.value as "elevenlabs" })}>
              <option value="elevenlabs">AI-composed per video (ElevenLabs Music)</option>
              <option value="library">Random track from my music library</option>
              <option value="none">None</option>
            </select>
          </Field>
          {s.audio.music === "library" && (
            <div className="col" style={{ gap: 6 }}>
              <div className="muted small">{music?.length ? music.join(", ") : "Library is empty."}</div>
              <label className="btn sm" style={{ alignSelf: "flex-start" }}>
                ⬆️ Add track (royalty-free only)
                <input type="file" accept="audio/*" hidden onChange={(e) => e.target.files?.[0] && run("music", async () => setMusic(await api.uploadMusic(e.target.files![0])))} />
              </label>
            </div>
          )}
          <Field label={`Music volume: ${Math.round(s.audio.musicVolume * 100)}%`}>
            <input type="range" min={0} max={0.5} step={0.01} value={s.audio.musicVolume} onChange={(e) => set("audio", { musicVolume: +e.target.value })} />
          </Field>
          <Field label="Sound effects">
            <select value={s.audio.sfx} onChange={(e) => set("audio", { sfx: e.target.value as "elevenlabs" })}>
              <option value="elevenlabs">AI sound effects (ElevenLabs)</option>
              <option value="none">None</option>
            </select>
          </Field>
          <Field label={`SFX volume: ${Math.round(s.audio.sfxVolume * 100)}%`}>
            <input type="range" min={0} max={1} step={0.05} value={s.audio.sfxVolume} onChange={(e) => set("audio", { sfxVolume: +e.target.value })} />
          </Field>

          <h2 style={{ marginTop: 8 }}>Dialogue</h2>
          <Field label="Who talks" hint="With one speaker, every line goes to that character and everyone else only acts.">
            <select value={s.dialogue.onlySpeaker} onChange={(e) => set("dialogue", { onlySpeaker: e.target.value })}>
              <option value="">Everyone (any cast member or narrator)</option>
              {chars?.map((c) => (
                <option key={c.id} value={c.id}>
                  Only {c.name}
                </option>
              ))}
            </select>
          </Field>

          <h2 style={{ marginTop: 8 }}>Captions</h2>
          <div className="grid2">
            <Field label="Font">
              <select value={s.captions.font} onChange={(e) => set("captions", { font: e.target.value })}>
                <option>Inter Black</option>
                <option>Inter ExtraBold</option>
                <option>Lilita One</option>
                <option>Baloo 2</option>
              </select>
            </Field>
            <Field label="Words per caption">
              <input type="number" min={1} max={5} value={s.captions.wordsPerChunk} onChange={(e) => set("captions", { wordsPerChunk: +e.target.value })} />
            </Field>
          </div>
          <Field label={`Vertical position: ${Math.round(s.captions.position * 100)}% from top`} hint="Keep between 55–72% to stay clear of TikTok/Reels UI.">
            <input type="range" min={0.45} max={0.8} step={0.01} value={s.captions.position} onChange={(e) => set("captions", { position: +e.target.value })} />
          </Field>
          <label className="row" style={{ gap: 6 }}>
            <input type="checkbox" checked={s.captions.uppercase} onChange={(e) => set("captions", { uppercase: e.target.checked })} /> UPPERCASE captions
          </label>

          <h2 style={{ marginTop: 8 }}>Throughput & cost</h2>
          <div className="grid2">
            <Field label="Parallel image jobs">
              <input type="number" min={1} max={8} value={s.concurrency.images} onChange={(e) => set("concurrency", { images: +e.target.value })} />
            </Field>
            <Field label="Parallel video jobs">
              <input type="number" min={1} max={8} value={s.concurrency.videos} onChange={(e) => set("concurrency", { videos: +e.target.value })} />
            </Field>
            <Field label="Est. $ per keyframe">
              <input type="number" step={0.01} value={s.pricing.imagePerFrame} onChange={(e) => set("pricing", { imagePerFrame: +e.target.value })} />
            </Field>
            <Field label="Est. $ per video second">
              <input type="number" step={0.001} value={s.pricing.videoPerSecond} onChange={(e) => set("pricing", { videoPerSecond: +e.target.value })} />
            </Field>
          </div>
        </div>
      </div>
      <div className="row" style={{ marginTop: 16 }}>
        <button className="primary" disabled={!!busy} onClick={save}>
          💾 Save settings
        </button>
      </div>
    </div>
  );
}
