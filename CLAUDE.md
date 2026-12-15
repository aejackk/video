# Litbuy Toon Studio: working in Claude Code

This repo makes short 3D cartoon marketing videos (1080×1920) for Litbuy with Blender. **Claude Code is the
script writer**: when asked for a video, write the script JSON yourself and drive the pipeline with the
studio CLI. Do not call the Anthropic API from the app for scripts, and do not ask for an `ANTHROPIC_API_KEY`.

## Making a video

1. **Read the rules and building blocks**:
   `npm run -s studio -- guide [castIds...] --duration 15|30|45|60`.
   This prints:
   - the brand's verified facts, banned phrases and writing rules;
   - every set (with its marks, seats and surfaces), action, prop, shot and camera move;
   - the cast and their outfits.
   Use only what it lists.
2. **Write the script** to `scripts/videos/<slug>.json`. Copy the format of `scripts/videos/qc-wrong-color.json`.
   - The story has a beginning, middle and end.
   - Pick one of the guide's two formats: a **how-to story** (Ace does a Litbuy task step by step) or a **fit
     breakdown** (Ace explains a piece or outfit, then brings in Litbuy). Talk to the viewer as "you" and keep it
     interactive (questions, "pause and look", "save this", comment prompts). Examples: `howto-order.json`, `fit-stacked-jeans.json`.
   - The first line is the hook (heard in the first 1–3 s).
   - The last scene has `brandMoment: "logo-reveal"` and a CTA.
   - Stay within the word budget the guide prints (about 2.7 spoken words per second).
3. **Validate**: `npm run -s studio -- check scripts/videos/<slug>.json`.
   - Fix every `!` compliance warning.
   - Read every `~ auto-fixed` line; it means the engine changed something you wrote.
4. **Create the project and draw the storyboard**:
   `npm run -s studio -- new <file> --quality standard`, then `npm run -s studio -- storyboard <id>`.
   Open the printed still PNGs with the Read tool and check the shots:
   - heads are not cropped;
   - the speaking character is in frame;
   - props are visible.
5. **Fix and re-check**: edit the JSON, run `npm run -s studio -- update <id> <file>`, then redraw only the
   changed scene with `storyboard <id> <sceneNo>`. Unchanged scenes keep their storyboard and renders.
6. **Render**: `npm run -s studio -- render <id>`. This is long-running, so run it in the background.
   - The voices are recorded first, then every scene is rendered in Blender, then the final edit is made.
   - Interrupting is safe: rerunning the command resumes, and finished frames are kept.
   - If the project is stuck "busy" after a crash, run `npm run -s studio -- reset <id>`.
7. **Deliver**: `npm run -s studio -- show <id>` prints the MP4 path, the caption and the hashtags. Before
   sending the MP4, pull a few frames with ffmpeg and look at them.

You can also run several videos in one go: `npm run -s studio -- make a.json b.json ... --quality standard`.
It runs new, then storyboard, then render for each file without a review stop, so check each file first.

## Render cost on this kind of machine (4 CPU cores, no GPU)

- **Standard** (EEVEE at 540×960, upscaled): about 10–11 s per frame. Every frame is drawn by default for
  smooth motion, so a 15 s video takes about 80 min. Animating on twos
  (`npm run -s studio -- config blender.onTwos=true`) halves that, but the motion is choppier.
- **Draft** (Workbench): about 3× faster. Use it to check motion.
- **Final**: full resolution and much slower. On a machine with a GPU, everything takes minutes.

## Hard rules (brand safety)

- Product claims come only from the verified facts the guide prints. No prices, discounts, delivery times,
  guarantees or promo codes. Never use the banned phrases.
- No real brands, logos or trademarks on products. Products are generic: "chunky sneakers", "folded
  hoodie". The real Litbuy logo is placed by the engine on screens and signs (cards are off by default). Never draw or
  describe it yourself.
- **Ace is the main character** and the only one who speaks: every line is his, in the user's cloned voice; there is
  no narrator. Write him talking to camera. Background extras (`rocker`, `model`, `shopper`, `worker`) may fill
  scenes (a crowd, a band, a runway, staff) but never speak and are never the focus. Add them to `cast` when used. His outfit is fixed, so he stays consistent.
  **Dre** (dreads, olive overshirt, the cloned voice shifted 1.5 semitones deeper) is an alternate lead: put `"dre"` in `cast` instead of
  `"ace"` and Dre becomes the only speaker for that video. Never put both leads in one video.

## Other commands

- `npm run -s studio -- list`: lists the projects.
- `npm run -s studio -- config key=value`: changes settings, e.g. `blender.quality=draft` or `audio.music=none`.
- `npm run dev`: starts the dashboard at http://localhost:5173. It shows the same projects, because both use
  the same `data/` folder.
- `npm run typecheck`, `npm test`: checks. Run them after code changes.

## Layout

- `engine/`: Blender Python (bpy). Holds the characters, sets, props, animation, camera, look and `run.py`.
- `server/`: the pipeline:
  - `server/pipeline/story3d.ts`: the script format, the rules and the parser;
  - `server/pipeline/blender.ts`: runs Blender jobs;
  - `server/pipeline/produce.ts`: the end-to-end flow.
- `cli/studio.ts`: the CLI above.
- `web/`: the dashboard.
- `data/`: projects, renders and settings. It is gitignored and can hold API keys in `settings.json`, so never commit it.
- `scripts/videos/`: video scripts written by Claude Code. Commit these.
