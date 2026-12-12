// Integration run: real narration/SFX/music via ElevenLabs, draft keyframes, animatic clips, full render.
import { getSettings, saveSettings } from "../server/config.js";
import { newProject } from "../server/pipeline/batch.js";
import { produce } from "../server/pipeline/produce.js";
import { mustGetProject, saveProject } from "../server/store.js";
import { fixtureScript } from "./fixture.js";

saveSettings({ image: { ...getSettings().image, provider: "draft" }, video: { ...getSettings().video, provider: "animatic" } });
const p = newProject({ topic: "How Litbuy works", category: "educational", duration: 15, castIds: ["kai", "bo", "parcel"] });
p.script = fixtureScript();
p.approved = true;
p.status = "approved";
saveProject(p);
const t0 = Date.now();
await produce(p.id, "animatic");
const done = mustGetProject(p.id);
console.log(JSON.stringify({ status: done.status, render: done.render, timings: done.script!.scenes.map((s) => s.timing), took: (Date.now() - t0) / 1000 }, null, 2));
for (const l of done.log) console.log(l.level, l.msg);
