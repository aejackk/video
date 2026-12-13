# Litbuy Toon Studio

A 3D cartoon video production studio for Litbuy short-form marketing (TikTok, Instagram Reels, YouTube Shorts).
Enter a topic and the studio writes an original story with dialogue, stages every scene for a real 3D engine, lets
you edit the script and check a storyboard, then **builds, animates and renders every scene in Blender**: rigged
characters walking, talking with lip sync in their own voices, using phones, opening packages and reacting, in 3D
sets with real camera moves. The result is edited into a finished vertical video with captions, transitions, sound,
music, the official Litbuy logo and a publishing kit that includes your referral link.

![Cast](docs/style/characters-lineup.jpg)

```
Topic ─▶ Claude: story (beginning/middle/end) + dialogue + staging (sets, marks, actions, props, cameras)
      ─▶ you edit the script & staging ─▶ Blender storyboard (draft stills + editable .blend per scene) ─▶ approve
      ─▶ ElevenLabs: every line in its speaker's own voice (char timestamps → lip sync, word timestamps → captions)
      ─▶ Blender (bpy, headless): build set + rigged characters, bake animation, render frames → scene MP4
      ─▶ SFX + music ─▶ ffmpeg edit (transitions, one-word-at-a-time captions, animated brand cards) ─▶ 1080×1920 MP4 (30 or 60 fps)
```

## What runs where (honest version)

| Part | Where | Cost |
|---|---|---|
| **3D animation**: modelling, rigging, acting, lip sync, cameras, lighting, rendering | **Blender, locally** (`engine/*.py`, driven via bpy) | Free. Uses your CPU/GPU and time. |
| Story, dialogue and staging | Claude Code writes it (part of your Claude Code usage), or the Anthropic API from the dashboard | API: a few cents per script |
| Voices (several male and female), SFX, music | ElevenLabs API | Covered by an ElevenLabs plan |
| Editing, captions, branding | ffmpeg, locally | Free |
| *Optional* AI engine: AI keyframes + image-to-video | fal.ai (Nano Banana Pro, Kling 3.0, Seedance 2.0, Veo 3.1) | ≈ $4–9 per 30s video |

Nothing in the 3D engine is "image generation pretending to be animation". Every frame is rendered from an actual
animated 3D scene, and the `.blend` file of every scene is saved so you can open it in Blender and tweak it.

### Render times

Measured on a 4-core cloud CPU with **no GPU** (software OpenGL):

| Quality | Renderer | Per frame (1080×1920 output) | 30 s video (900 frames) |
|---|---|---|---|
| Draft | Workbench (flat studio light) | ~1–3 s | ~20–45 min |
| Standard | EEVEE at 540×960, 8 samples, upscaled | ~10–11 s (measured) | ~1.3 h on twos, ~2.7 h full |
| Final | EEVEE at 1080×1920 | ~30–45 s (estimated) | many hours |
| Cycles | path traced, denoised | ~10–40 s at 540×960 | hours |

Measured example: the 9.9 s two-scene test video ([docs/samples/sample-standard.mp4](docs/samples/sample-standard.mp4)) took
23 min end to end at Standard, on twos (storyboard 15 s, dialogue 8 s, scenes 15.0 + 7.2 min, edit about 1 min).

**Animate on twos** (Settings → 3D engine) holds every pose for two frames and halves these times, but the motion is
choppier. It is off by default: every frame is drawn, and the motion is smoothed (eased transitions between actions, a
light temporal filter on the body, and a steady camera). On a desktop with a modern NVIDIA, AMD or Apple Silicon GPU, EEVEE renders take well under a second per
frame, so a final 30 s video takes minutes. For volume (batches of 10+ videos), run the studio on a GPU machine. You
can also install Blender on a GPU box and point **Settings → 3D engine → Blender binary** at it. Renders are
resumable: finished frames are kept, and a cancelled or crashed render continues where it stopped.

## Quick start

Requirements: Node 20+, `ffmpeg`/`ffprobe`, and **Blender 4.2 LTS or newer** (tested with 5.2 LTS) on the PATH,
in `BLENDER_PATH`, or set in Settings.

```bash
npm install
```

```bash
cp .env.example .env   # or paste the keys in the app under Settings & keys
```

```bash
npm run build && npm start   # http://127.0.0.1:8787
```

For development with hot reload (UI on http://localhost:5173):

```bash
npm run dev
```

Then:

1. **Brand kit**: upload the official logo (transparent PNG or SVG), set the brand colours, paste your referral link,
   and review the *verified facts*. The writer may only claim what is on that list.
2. **Characters**: the recurring cast (Ace the main character, Kai, Jax, Dex, Zee, Milo, Bo the robot and Parcel the box; all male) wear streetwear
   (puffers, varsity, leather and denim jackets, cargos, baggy jeans, chunky sneakers, chains, sunglasses…). Edit their
   wardrobe, colours and voice, add new characters, and render 3D previews. **Build Blender asset library** exports
   every rigged character and prop to one `.blend` for Blender's Asset Browser.
3. **New video**: category, topic, duration (15/30/45/60 s), cast, engine (3D Blender or AI), quality and fps.
4. **Story, dialogue & staging**: edit the three acts, every line (speaker, emotion, text), and the staging of each
   scene: set and time of day, who stands where, props, timed acting beats (walk, run, talk, use the phone, type, open a
   box, reveal the item, celebrate, shocked…), and the camera (shot size, move, angle). Check the claim warnings.
5. **Storyboard**: draft stills of every scene straight from Blender, plus a downloadable `.blend` per scene. Redraw
   any scene after editing, then approve.
6. **Voices**: by default only Ace talks (setting `dialogue.onlySpeaker`, also under Settings → Dialogue); the others act. Set it to everyone and each character speaks with their own voice, and the narrator voice is used for narrator lines.
7. **Render 3D scenes**: render everything, or re-render any single scene. Progress shows frames done and the time
   left. Renders can be cancelled.
8. **Preview & export**: watch, download the MP4 and thumbnail, and copy the TikTok, Reels and Shorts captions (with
   the referral link).

**Batch studio** plans N different videos (different hooks, storylines, lead characters, sets and CTAs, avoiding
titles already in your library) and can stop at scripts, continue to storyboards, or render everything.

## Making videos with Claude Code (no script-writer API key)

Claude Code can write the scripts itself, so the studio does not need an Anthropic API key. Open the repo in
Claude Code and ask for a video, for example "make a 15 s video about checking QC photos with Kai and Jax".
`CLAUDE.md` and the `/make-video` skill walk it through these steps:

```bash
npm run -s studio -- guide kai jax --duration 15             # brand rules, verified facts, sets/actions/props/shots
npm run -s studio -- check scripts/videos/qc-wrong-color.json # validate the script Claude wrote
npm run -s studio -- new scripts/videos/qc-wrong-color.json --quality standard
npm run -s studio -- storyboard <id>                          # draft stills to review, plus an editable .blend per scene
npm run -s studio -- update <id> <file> && npm run -s studio -- storyboard <id> 2   # fix one scene and redraw it
npm run -s studio -- render <id>                              # voices, Blender scenes, final MP4 (resumable)
npm run -s studio -- show <id>                                # MP4 path, caption, hashtags, referral link
npm run -s studio -- make a.json b.json --quality draft       # batch: new, storyboard and render for each file
```

Voices, music and SFX still come from ElevenLabs, and rendering still runs in Blender on your machine.
Projects made this way also appear in the dashboard.

## The 3D engine (`engine/`)

Modular bpy scripts, run headless as `blender -b --factory-startup -P engine/run.py -- job.json`:

| Module | What it does |
|---|---|
| `character.py` | Parametric toon characters (big round heads with drawn-on faces, bean bodies, noodle limbs) with a full armature (hips, spine, chest, neck, head, arms, legs), face rig (eyes, blink lids, brows, mouth shape keys) and a streetwear wardrobe (10 tops, 7 bottoms, 5 shoes, 14 hairstyles, 14 accessories); also a robot and a living cardboard box. The same spec always builds the same character, so characters stay consistent across scenes and videos. |
| `animate.py` | 39 procedural actions with crossfades, idle breathing, talk gestures, walk and run cycles along paths, 16 emotion presets, viseme lip sync from character timestamps, seeded blinks, and props attached to hands. |
| `sets.py` | 10 sets with named marks, seats and surfaces: bedroom, living room, doorstep, street, warehouse, QC station, streetwear store, cafe, office and studio. Five times of day. |
| `props.py` | About 50 props: packages with opening flaps, sneakers, hoodies, phones and laptops with brand screens, furniture, warehouse gear and more. Signs, shopping bags and screens use the official logo, never distorted. |
| `camera.py` | 14 shot sizes and 17 moves (push in, orbit, crane, whip, zoom punch, handheld…), framed for 9:16, with depth of field and automatic reframing for floor-level action. |
| `look.py` | Toon look (outline shells, stylised procedural materials), lighting and render presets. |
| `run.py` | Job runner. Modes: scene, storyboard, character_preview, library, manifest. Prints `@@PROGRESS` and `@@ERROR` lines that the server parses. |

`engine/manifest.json` is generated by the engine (`{"mode": "manifest"}`) and is the single source of truth for
what the script writer may use. Anything the writer or a user enters is validated against it before rendering.

## Optional AI engine

The original pipeline is still there for projects created with the **AI** engine. It paints keyframes with a
multi-reference image model and animates them with Kling, Seedance or Veo via fal.ai (paid, about $4–9 per 30 s
video), with a narrator voiceover. Its keys:

| Service | Used for | Key |
|---|---|---|
| **Anthropic** | Scripts and batch planning (both engines) | `ANTHROPIC_API_KEY` |
| **ElevenLabs** | Voices with timestamps, SFX, music (both engines) | `ELEVENLABS_API_KEY` |
| **fal.ai** | AI keyframes and image-to-video (AI engine only) | `FAL_KEY` |
| OpenAI *(optional)* | Alternative writer, image model and TTS | `OPENAI_API_KEY` |

## Guardrails (conversion without false claims)

- The writer may state only the **verified facts** in the Brand kit. The default facts describe the standard shopping-agent flow
  (order → warehouse → QC photos → international shipping); **check that they match Litbuy's current service.**
- The writer is forbidden from inventing discounts, prices, delivery times, guarantees and promo codes, and from
  referencing counterfeits or real brands.
- A deterministic **claim checker** flags percentages, prices, guarantees, promos, delivery times, superlatives,
  counterfeit terms, real brand names and banned phrases in the narration, stickers, CTA and caption, so you see them
  before approving.
- **The logo is never redrawn or AI-generated.** The official file is only scaled proportionally: on phone, laptop
  and TV screens and on shop signs in the 3D sets (fitted at its true aspect ratio), and in the edit as pop-up cards,
  a corner watermark, the end card and the thumbnail. The pop-up and end cards are animated (starburst, light rays,
  bounce-in, pulsing button) in black and white; the logo itself is only ever scaled uniformly and kept upright.
- **Cards are off by default**: no corner logo, end card, logo pop-ups, hook title bar or sticker text, just the video and the
  captions. Each can be switched back on under Brand (`showCornerLogo`, `showEndCard`, `showPopups`, `showTitleCards` in the brand kit).
- **Captions** show one word at a time: only the word being said is on screen, popping in with a small bounce.
  Emphasis words flip to black on a white box. During the end card they move above the logo. With no logo uploaded, screens stay neutral.
- Character clothing uses abstract shapes only (no real brand logos), and no real people or existing IP are recreated.
- Batch "auto-run" approves scripts without review, so the UI warns you to check them before posting.

## Reliability

- Blender jobs run with a configurable timeout and concurrency, report progress per frame, and can be cancelled.
  Scene frames are cached per scene plan, so a re-render after a crash resumes, and only changed scenes are
  re-rendered. Changing a scene's dialogue or staging marks just that scene as stale.
- Every scene has its own status, error message and retry button.
- Finished, non-draft assets are reused, so re-running production only pays for what is missing or failed.
  Re-rendering the edit is free.
- fal request ids are persisted. After a restart, a retry first collects the remote result instead of paying again.
- Transient errors (network, 429, 5xx) are retried with backoff. Provider errors are translated into actionable messages.
- **Animatic mode** produces a complete, correctly timed video from keyframes with camera moves. It is always labelled
  as a draft, never presented as AI animation, and the file name ends in `-animatic`.

## Project layout

```
engine/                 Blender (bpy) engine: run.py, character.py, animate.py, sets.py, props.py, camera.py, look.py, common.py
server/
  index.ts              REST API + static UI
  engine3d.ts           engine vocabulary (manifest) + stage validation
  catalog.ts            styles, cast, topics, video/image model registry, recommended voices
  config.ts             settings, brand kit, characters (JSON in data/)
  store.ts              project store (atomic writes, per-project lock), batches, restart recovery
  providers/            llm.ts (Claude/OpenAI) · fal.ts · image.ts · video.ts · audio.ts (ElevenLabs/OpenAI)
  pipeline/             story3d.ts (3D writer) · dialogue.ts (multi-voice) · blender.ts (runner, jobs, screens, previews)
                        script.ts · prompts.ts · timing.ts · produce.ts · render.ts · captions.ts · graphics.ts · batch.ts · publish.ts
shared/types.ts         types shared by server and UI
web/src/                React dashboard (Vite)
assets/fonts/           bundled OFL caption fonts
tests/                  unit tests, offline fixture, e2e3d.manual.ts (full 3D pipeline without a script-writer key)
docs/style/             style reference renders
data/                   your projects, renders, keys (git-ignored)
```

```bash
npm test
```

```bash
npm run typecheck
```

## Notes

- Behind a corporate or egress proxy, start Node with `NODE_USE_ENV_PROXY=1` so `fetch` honours `HTTPS_PROXY`.
- The server binds to `127.0.0.1` by default. Set `HOST=0.0.0.0` only on a trusted network, because there is no login.
- Music: use AI-composed tracks (ElevenLabs Music) or your own royalty-free library (Settings → Music).
