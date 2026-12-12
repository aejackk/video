---
name: make-video
description: Write, storyboard and render a Litbuy 3D cartoon video with the Blender studio. Use when asked to make, write, render or batch videos (e.g. "make a 15s video about QC photos", "make 5 videos").
---

Follow the "Making a video" steps in CLAUDE.md exactly. In short:

1. Run `npm run -s studio -- guide <cast ids> --duration <15|30|45|60>` and follow every rule it prints.
2. Write `scripts/videos/<slug>.json`, then run `npm run -s studio -- check` on it until it is clean.
3. Run `new` (with `--quality`), then `storyboard`. Read the still PNGs, fix the staging, then run `update`
   and storyboard only the changed scene.
4. Run `render` in the background. When it finishes, check a few frames, then send the MP4 to the user
   along with the caption and hashtags from `show`.

For several videos, give each one a different hook, storyline, set and lead character. Check each
script, then render them one after another. Tell the user how long the renders will take before you start.
