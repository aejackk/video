import fs from "node:fs";
import { createFalClient, ApiError, type FalClient } from "@fal-ai/client";
import { getSettings } from "../config.js";
import { mimeFor, ProviderError, sleep } from "../util.js";

let cached: { key: string; client: FalClient } | null = null;

export function falClient(): FalClient {
  const key = getSettings().keys.fal;
  if (!key) throw new ProviderError("No fal.ai API key configured. Add FAL_KEY in Settings to generate images and animation.", "fal");
  if (cached?.key !== key) cached = { key, client: createFalClient({ credentials: key }) };
  return cached.client;
}

const uploads = new Map<string, { url: string; at: number }>();

/** Upload a local file to fal storage (cached by path + mtime for 6 hours). */
export async function falUpload(file: string): Promise<string> {
  const stat = fs.statSync(file);
  const cacheKey = `${file}:${stat.mtimeMs}`;
  const hit = uploads.get(cacheKey);
  if (hit && Date.now() - hit.at < 6 * 3600_000) return hit.url;
  const blob = new Blob([fs.readFileSync(file)], { type: mimeFor(file) });
  const url = await falClient().storage.upload(blob);
  uploads.set(cacheKey, { url, at: Date.now() });
  return url;
}

export interface FalRunOptions {
  endpoint: string;
  input: Record<string, unknown>;
  /** Called once the request is queued, so the id can be persisted for resume. */
  onQueued?: (requestId: string) => void | Promise<void>;
  onProgress?: (msg: string) => void;
  resumeRequestId?: string;
  timeoutMs?: number;
}

/** Submit to the fal queue (or resume an existing request) and wait for the result. */
export async function falRun<T = Record<string, unknown>>(opts: FalRunOptions): Promise<T> {
  const fal = falClient();
  let requestId = opts.resumeRequestId;
  try {
    if (requestId) {
      try {
        await fal.queue.status(opts.endpoint, { requestId });
      } catch {
        requestId = undefined; // expired / unknown; submit fresh
      }
    }
    if (!requestId) {
      const queued = await fal.queue.submit(opts.endpoint, { input: opts.input });
      requestId = queued.request_id;
      await opts.onQueued?.(requestId);
    }
    const deadline = Date.now() + (opts.timeoutMs ?? 25 * 60_000);
    let delay = 2500;
    for (;;) {
      const st = await fal.queue.status(opts.endpoint, { requestId, logs: false });
      if (st.status === "COMPLETED") break;
      if (st.status === "IN_QUEUE") opts.onProgress?.(`queued (position ${(st as { queue_position?: number }).queue_position ?? "?"})`);
      else opts.onProgress?.("generating…");
      if (Date.now() > deadline) throw new ProviderError("fal request timed out", "fal", 504, true);
      await sleep(delay);
      delay = Math.min(delay * 1.3, 10_000);
    }
    const result = await fal.queue.result(opts.endpoint, { requestId });
    return result.data as T;
  } catch (e) {
    if (e instanceof ProviderError) throw e;
    if (e instanceof ApiError) {
      const body = e.body as { detail?: unknown } | undefined;
      const detail = typeof body?.detail === "string" ? body.detail : JSON.stringify(body?.detail ?? e.message).slice(0, 400);
      const status = e.status;
      const hint = status === 401 || status === 403 ? " (check your FAL_KEY)" : status === 422 ? " (the model rejected the input; content filters can also cause this)" : "";
      throw new ProviderError(`fal ${opts.endpoint} ${status}: ${detail}${hint}`, "fal", status, status === 429 || status >= 500);
    }
    throw new ProviderError(`fal ${opts.endpoint}: ${(e as Error).message}`, "fal", undefined, true);
  }
}
