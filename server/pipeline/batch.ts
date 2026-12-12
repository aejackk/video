import type { Batch, BatchBrief, BatchOptions, Project } from "../../shared/types.js";
import { getSettings } from "../config.js";
import { getBatch, listProjects, log, newId, saveBatch, saveProject, updateProject } from "../store.js";
import { errMsg } from "../util.js";
import { generateScript, produce, storyboard3d } from "./produce.js";
import { planBatch } from "./script.js";

export function newProject(input: Partial<Project> & Pick<Project, "topic" | "category">): Project {
  const s = getSettings();
  const now = new Date().toISOString();
  return {
    id: newId(),
    createdAt: now,
    updatedAt: now,
    topic: input.topic,
    category: input.category,
    duration: input.duration ?? s.defaults.duration,
    styleId: input.styleId ?? s.defaults.styleId,
    castIds: input.castIds?.length ? input.castIds : ["kai", "nova", "bo"],
    narrator: input.narrator ?? s.defaults.narrator,
    extraDirection: input.extraDirection,
    batchId: input.batchId,
    brief: input.brief,
    status: "draft",
    approved: false,
    voice: { status: "idle" },
    music: { status: "idle" },
    render: { status: "idle" },
    log: [],
    engine: input.engine ?? "blender",
    renderQuality: input.renderQuality,
    fps: input.fps ?? 30,
  };
}

/**
 * Plan N distinct briefs (different hooks, storylines, leads, environments and CTAs), create a
 * project per brief, write the scripts, and optionally carry on through production.
 */
export async function runBatch(opts: BatchOptions): Promise<Batch> {
  const batch: Batch = { id: newId(), createdAt: new Date().toISOString(), count: opts.count, projectIds: [], status: "planning", options: opts };
  saveBatch(batch);
  void (async () => {
    try {
      const existing = listProjects().filter((p) => p.script).map((p) => p.script!.title);
      const briefs: BatchBrief[] = await planBatch({
        count: opts.count,
        categories: opts.categories.length ? opts.categories : ["educational", "entertaining", "promotional"],
        topics: opts.topics,
        duration: opts.duration,
        existingTitles: existing,
        extraDirection: opts.extraDirection,
      });
      const defaults = getSettings().defaults.narrator;
      const voices = opts.narratorVoiceIds?.length ? opts.narratorVoiceIds : [defaults.voiceId];
      const projects = briefs.map((b, i) =>
        saveProject(
          newProject({
            topic: b.topic,
            category: b.category,
            duration: opts.duration,
            styleId: opts.styleId,
            castIds: b.castIds.length ? b.castIds : undefined,
            narrator: { ...defaults, voiceId: voices[i % voices.length], voiceName: undefined },
            batchId: batch.id,
            engine: opts.engine ?? "blender",
            brief: b,
            extraDirection: opts.extraDirection,
          }),
        ),
      );
      batch.projectIds = projects.map((p) => p.id);
      batch.status = "running";
      saveBatch(batch);

      // Scripts are written two at a time; production then runs per project (the scene
      // workers share the global image/video concurrency limits).
      const queue = [...projects];
      const worker = async () => {
        for (let p = queue.shift(); p; p = queue.shift()) {
          try {
            await generateScript(p.id);
            if (opts.autoRun !== "script") {
              if (opts.autoRun !== "storyboard") {
                await updateProject(p.id, (x) => void (x.approved = true));
                await log(p.id, "info", "Auto-approved by batch run. Review the claim warnings before posting.");
              }
              const fresh = listProjects().find((x) => x.id === p.id) ?? p;
              if (fresh.engine === "blender") {
                if (opts.autoRun === "storyboard" || opts.autoRun === "animatic") await storyboard3d(p.id);
                else await produce(p.id, "final");
              } else {
                await produce(p.id, opts.autoRun === "final" || opts.autoRun === "render" ? "final" : "animatic");
              }
            }
          } catch (e) {
            await log(p.id, "error", `Batch step failed: ${errMsg(e)}`).catch(() => undefined);
          }
        }
      };
      await Promise.all([worker(), worker()]);
      const b = getBatch(batch.id)!;
      b.status = "done";
      saveBatch(b);
    } catch (e) {
      const b = getBatch(batch.id) ?? batch;
      b.status = "failed";
      b.error = errMsg(e);
      saveBatch(b);
    }
  })();
  return batch;
}
