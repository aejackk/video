import assert from "node:assert/strict";
import { test } from "node:test";
import { buildAss, wordWindows } from "../server/pipeline/captions.js";
import { blankScene, checkCompliance } from "../server/pipeline/script.js";
import { alignWords, joinNarration, sceneWindows } from "../server/pipeline/timing.js";
import { estimateAlignment } from "../server/providers/audio.js";
import { snapDuration } from "../server/providers/video.js";
import { DEFAULT_BRAND, DEFAULT_SETTINGS } from "../server/config.js";
import { fixtureScript } from "./fixture.js";

test("narration is joined with scene ranges that map back to each line", () => {
  const n = joinNarration(["Hello there.", "  Second   line! ", "Third"]);
  assert.equal(n.text, "Hello there. Second line! Third");
  assert.deepEqual(n.ranges.map(([a, b]) => n.text.slice(a, b)), ["Hello there.", "Second line!", "Third"]);
});

test("word timings are tagged with scenes and scene windows tile the timeline", () => {
  const n = joinNarration(["Wait, really?", "Yes. Totally real.", "Sign up now."]);
  const a = estimateAlignment(n.text, 6);
  const words = alignWords(n, a);
  assert.equal(words.length, 8);
  assert.deepEqual([...new Set(words.map((w) => w.scene))], [0, 1, 2]);
  for (let i = 1; i < words.length; i++) assert.ok(words[i].start >= words[i - 1].start);
  const win = sceneWindows(words, 3, 6, 1.5);
  assert.equal(win[0].start, 0);
  for (let i = 1; i < win.length; i++) assert.equal(win[i].start, win[i - 1].end, "windows must be contiguous");
  assert.ok(Math.abs(win[2].end - 7.5) < 0.01, "last window runs to voice end + tail");
  // Each scene's first word starts inside its own window.
  for (let s = 0; s < 3; s++) {
    const first = words.find((w) => w.scene === s)!;
    assert.ok(first.start >= win[s].start - 1e-6 && first.start < win[s].end);
  }
});

test("captions show one word at a time and never overlap", () => {
  const n = joinNarration(["One two three four five", "six seven"]);
  const words = alignWords(n, estimateAlignment(n.text, 4));
  const win = wordWindows(words);
  assert.equal(win.length, words.length);
  for (let i = 1; i < win.length; i++) assert.ok(win[i - 1].end <= win[i].start + 1e-6, "previous word is gone before the next appears");
});

test("ASS output contains hook, highlighted words and emphasis colour", () => {
  const sc = fixtureScript();
  const n = joinNarration(sc.scenes.map((s) => s.narration));
  const words = alignWords(n, estimateAlignment(n.text, 18));
  const win = sceneWindows(words, sc.scenes.length, 18, 1.5);
  sc.scenes.forEach((s, i) => (s.timing = win[i]));
  const ass = buildAss({ words, scenes: sc.scenes, hookText: sc.hookText, brand: DEFAULT_BRAND, settings: DEFAULT_SETTINGS.captions, duration: 19.5 });
  assert.match(ass, /Style: Hook/);
  assert.match(ass, /WAIT, IT SHIPS/);
  assert.match(ass, /STEP 1: ORDER/);
  assert.ok((ass.match(/^Dialogue: 2,/gm) ?? []).length >= words.length - 2, "one caption event per spoken word");
  assert.match(ass, /CHINA/);
});

test("claim checker flags invented offers, counterfeits and real brands", () => {
  const sc = fixtureScript();
  sc.scenes[0].narration = "Get 50% off with this promo code!";
  sc.scenes[1].narration = "These Nike reps are guaranteed to arrive in 7 days.";
  const w = checkCompliance(sc, DEFAULT_BRAND).join("\n");
  assert.match(w, /percentage/);
  assert.match(w, /discount or promotion/);
  assert.match(w, /counterfeit/);
  assert.match(w, /real brand/);
  assert.match(w, /guarantee/);
  assert.match(w, /delivery time/);
  assert.deepEqual(checkCompliance(fixtureScript(), DEFAULT_BRAND), []);
});

test("video durations snap to what each model supports", () => {
  assert.equal(snapDuration("fal-ai/veo3.1/image-to-video", 4.3), 6);
  assert.equal(snapDuration("fal-ai/veo3.1/image-to-video", 12), 8);
  assert.equal(snapDuration("fal-ai/kling-video/v3/pro/image-to-video", 2.1), 3);
  assert.equal(snapDuration("bytedance/seedance-2.0/image-to-video", 5), 5);
});

test("blank scenes start idle", () => {
  const s = blankScene();
  assert.equal(s.keyframe.status, "idle");
  assert.equal(s.clip.status, "idle");
});

test("confirmed offers are allowed verbatim, other discounts are still flagged", () => {
  const brand = { ...DEFAULT_BRAND, offers: ["40% off shipping"] };
  const sc = fixtureScript();
  sc.scenes[0].narration = "Sign up with the link in my bio for 40% off shipping.";
  assert.deepEqual(checkCompliance(sc, brand), []);
  sc.scenes[0].narration = "Sign up for 50% off shipping.";
  assert.ok(checkCompliance(sc, brand).length > 0);
  assert.ok(checkCompliance({ ...sc, scenes: [{ ...sc.scenes[0], narration: "Get 40% off shipping." }] }, DEFAULT_BRAND).length > 0);
});
