# Litbuy Toon Studio

An AI animated-video production studio for Litbuy short-form marketing (TikTok, Instagram Reels, YouTube Shorts).
Enter a topic and the studio writes the script and shot list, paints consistent cartoon keyframes, animates them with a
real image-to-video model, records creator-style narration, and edits everything into a finished vertical video:
word-by-word captions, transitions, camera moves, sound effects, music, the official Litbuy logo, and a publishing kit
with your referral link.

```
Topic ─▶ Claude: script + storyboard ─▶ you edit & approve
      ─▶ ElevenLabs narration (word timestamps) ─▶ scene timing locked to the voice
      ─▶ character reference sheets ─▶ keyframe per scene (Nano Banana Pro / Seedream, multi-reference)
      ─▶ image-to-video per scene (Kling 3.0 / Seedance 2.0 / Veo 3.1)
      ─▶ SFX + music ─▶ ffmpeg edit (xfade transitions, camera FX, karaoke captions, logo, end card)
      ─▶ 1080×1920 MP4 + thumbnail + platform captions
```

## Quick start

Requirements: Node 20+, `ffmpeg`/`ffprobe` on the PATH.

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

1. **Brand kit**: upload the official Litbuy logo (transparent PNG or SVG), set the official colours, paste your
   referral link, and review the *verified facts* list. The writer may only claim what is on that list.
2. **New video**: pick a category, a topic, a duration (15/30/45/60s), an animation direction, and the cast.
3. **Script**: edit narration and shot direction, check the claim warnings, then approve.
4. **Narrator**: choose a voice (male and female creator-style voices, with previews), speed and expressiveness, then record.
5. **Animate scenes**: run a free **animatic** to check timing, or **Generate animated video** (a cost estimate is shown
   on the button). Retry any scene individually, optionally with notes ("Kai should face the camera").
6. **Preview & export**: watch, download the MP4 and thumbnail, and copy the TikTok, Reels and Shorts captions.

**Batch studio** plans N different videos at once (different hooks, storylines, lead characters, environments and
CTAs, avoiding titles already in your library) and can stop at scripts for review, or run through to animatics or final videos.

## API keys and paid services

| Service | Used for | Key | Typical cost |
|---|---|---|---|
| **Anthropic** (Claude Opus 5.5) | Script, storyboard and shot direction; batch planning | `ANTHROPIC_API_KEY` | A few cents per script |
| **fal.ai** | Keyframes (Nano Banana Pro edit / Seedream 4 edit) **and** animation (Kling 3.0 Pro, Seedance 2.0, Veo 3.1) | `FAL_KEY` | Kling 3.0 Pro ≈ $0.11/s of video without audio; keyframes ≈ $0.15 each. **About $4–9 for a 30s video.** |
| **ElevenLabs** | Narration with word-level timestamps, sound effects, music | `ELEVENLABS_API_KEY` | Covered by an ElevenLabs plan's credits |
| OpenAI *(optional)* | Alternative writer, image model (gpt-image-1) and TTS | `OPENAI_API_KEY` | n/a |

The prices are fal's list prices as of December 2026, and they change often. The app's estimate uses the per-second
and per-frame prices set under Settings. Native audio is turned off on every video model: the studio adds its own SFX
and music, which also makes generation cheaper.

## Why these technologies

- **Real animation, not slideshows.** Each scene is a separate image-to-video generation starting from a designed
  keyframe, so characters actually walk, react and handle props. Current leaderboards put **Seedance 2.0** first for
  image-to-video and identity retention, **Kling 3.0** strongest on full-body motion and multi-shot work (the default,
  and the best value), and **Veo 3.1** highest on fidelity (4/6/8s clips only). All three are behind one fal.ai key and
  can be swapped in Settings. New fal models can be added in `server/catalog.ts` and `server/providers/video.ts`.
- **Character consistency.** Every cast member has an *appearance bible* (exact text injected into every prompt) and a
  *reference sheet* per art style. Keyframes are generated with a multi-reference image-editing model that receives the
  reference sheets of the characters in the shot, plus **scene 1's keyframe as a style frame** so lighting and
  rendering match across the whole video. The video model then animates from that frame.
- **One locked art style per video.** Five directions (3D feature cartoon, 2D vector explainer, anime cel,
  claymation, retro TV cartoon) each carry fixed image, motion and negative prompts, appended to every shot.
- **Voice-driven timing.** ElevenLabs `with-timestamps` gives per-character timing. The narration is recorded as one
  take (natural flow), split back into scenes, and every scene's clip is fitted to its exact window (trim, gentle
  slow-motion, hold). Transitions start the moment the next line starts, and captions are word-accurate.
- **The logo is never AI-generated.** The writer is told to keep text and logos out of the artwork. The official file
  is only scaled proportionally and composited in the edit: animated "app popup" cards when a character looks at
  Litbuy on a device, a corner watermark, the end card and the thumbnail.

## Guardrails (conversion without false claims)

- The writer may state only the **verified facts** in the Brand kit. The default facts describe the standard shopping-agent flow
  (order → warehouse → QC photos → international shipping); **check that they match Litbuy's current service.**
- The writer is forbidden from inventing discounts, prices, delivery times, guarantees and promo codes, and from
  referencing counterfeits or real brands.
- A deterministic **claim checker** flags percentages, prices, guarantees, promos, delivery times, superlatives,
  counterfeit terms, real brand names and banned phrases in the narration, stickers, CTA and caption, so you see them
  before approving.
- Batch "auto-run" approves scripts without review, so the UI warns you to check them before posting.

## Reliability

- Every scene has its own status, error message, attempt counter and retry buttons (frame, motion or both).
- Finished, non-draft assets are reused, so re-running production only pays for what is missing or failed.
  Re-rendering the edit is free.
- fal request ids are persisted. After a restart, a retry first collects the remote result instead of paying again.
- Transient errors (network, 429, 5xx) are retried with backoff. Provider errors are translated into actionable messages.
- **Animatic mode** produces a complete, correctly timed video from keyframes with camera moves. It is always labelled
  as a draft, never presented as AI animation, and the file name ends in `-animatic`.

## Project layout

```
server/
  index.ts              REST API + static UI
  catalog.ts            styles, cast, topics, video/image model registry, recommended voices
  config.ts             settings, brand kit, characters (JSON in data/)
  store.ts              project store (atomic writes, per-project lock), batches, restart recovery
  providers/            llm.ts (Claude/OpenAI) · fal.ts · image.ts · video.ts · audio.ts (ElevenLabs/OpenAI)
  pipeline/             script.ts · prompts.ts · timing.ts · produce.ts · render.ts · captions.ts · graphics.ts · batch.ts · publish.ts
shared/types.ts         types shared by server and UI
web/src/                React dashboard (Vite)
assets/fonts/           bundled OFL caption fonts
tests/                  unit tests + offline fixture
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
