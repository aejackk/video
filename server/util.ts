import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

export class ProviderError extends Error {
  constructor(
    message: string,
    public provider: string,
    public status?: number,
    public retryable = false,
  ) {
    super(message);
  }
}

export const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

/** Retry transient failures (network, 429, 5xx) with exponential backoff. */
export async function withRetry<T>(fn: () => Promise<T>, opts: { tries?: number; label?: string; baseMs?: number } = {}): Promise<T> {
  const tries = opts.tries ?? 3;
  let last: unknown;
  for (let i = 0; i < tries; i++) {
    try {
      return await fn();
    } catch (e) {
      last = e;
      const retryable = e instanceof ProviderError ? e.retryable : isTransient(e);
      if (!retryable || i === tries - 1) throw e;
      const wait = (opts.baseMs ?? 1500) * 2 ** i + Math.random() * 500;
      console.warn(`[retry] ${opts.label ?? "call"} failed (${(e as Error).message}); retrying in ${Math.round(wait)}ms`);
      await sleep(wait);
    }
  }
  throw last;
}

function isTransient(e: unknown): boolean {
  const msg = String((e as Error)?.message ?? e);
  const status = (e as { status?: number })?.status;
  if (status && (status === 429 || status >= 500)) return true;
  return /ECONNRESET|ETIMEDOUT|fetch failed|socket hang up|network|EAI_AGAIN/i.test(msg);
}

export async function fetchJson<T = unknown>(url: string, init: RequestInit & { provider: string }): Promise<T> {
  const res = await fetch(url, init);
  const text = await res.text();
  if (!res.ok) {
    let detail = text.slice(0, 400);
    try {
      const j = JSON.parse(text);
      detail = j?.detail?.message ?? j?.detail ?? j?.error?.message ?? j?.message ?? detail;
      if (typeof detail !== "string") detail = JSON.stringify(detail).slice(0, 400);
    } catch {
      /* keep raw */
    }
    throw new ProviderError(`${init.provider} ${res.status}: ${detail}`, init.provider, res.status, res.status === 429 || res.status >= 500);
  }
  return (text ? JSON.parse(text) : {}) as T;
}

export async function fetchBinary(url: string, init: RequestInit & { provider: string }): Promise<Buffer> {
  const res = await fetch(url, init);
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new ProviderError(`${init.provider} ${res.status}: ${text.slice(0, 400)}`, init.provider, res.status, res.status === 429 || res.status >= 500);
  }
  return Buffer.from(await res.arrayBuffer());
}

export async function download(url: string, dest: string): Promise<string> {
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  if (url.startsWith("data:")) {
    const b64 = url.slice(url.indexOf(",") + 1);
    fs.writeFileSync(dest, Buffer.from(b64, "base64"));
    return dest;
  }
  const buf = await withRetry(() => fetchBinary(url, { provider: "download" }), { label: "download" });
  fs.writeFileSync(dest, buf);
  return dest;
}

export interface RunResult {
  stdout: string;
  stderr: string;
}

/** Run ffmpeg/ffprobe (or any binary) and reject with the tail of stderr on failure. */
export function run(bin: string, args: string[], opts: { onStderr?: (line: string) => void; cwd?: string } = {}): Promise<RunResult> {
  return new Promise((resolve, reject) => {
    const child = spawn(bin, args, { cwd: opts.cwd, stdio: ["ignore", "pipe", "pipe"] });
    let stdout = "";
    let stderr = "";
    child.stdout.on("data", (d) => (stdout += d));
    child.stderr.on("data", (d) => {
      const s = d.toString();
      stderr += s;
      if (stderr.length > 200_000) stderr = stderr.slice(-100_000);
      opts.onStderr?.(s);
    });
    child.on("error", reject);
    child.on("close", (code) => {
      if (code === 0) resolve({ stdout, stderr });
      else reject(new Error(`${bin} exited with ${code}: ${stderr.split("\n").slice(-12).join("\n")}`));
    });
  });
}

export async function probeDuration(file: string): Promise<number> {
  const { stdout } = await run("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", file]);
  const d = parseFloat(stdout.trim());
  if (!Number.isFinite(d)) throw new Error(`Could not read duration of ${path.basename(file)}`);
  return d;
}

/** Minimal promise pool (like p-limit). */
export function limiter(concurrency: number) {
  let active = 0;
  const queue: (() => void)[] = [];
  const next = () => {
    if (active >= concurrency) return;
    const job = queue.shift();
    if (job) {
      active++;
      job();
    }
  };
  return <T>(fn: () => Promise<T>): Promise<T> =>
    new Promise<T>((resolve, reject) => {
      queue.push(() => {
        fn()
          .then(resolve, reject)
          .finally(() => {
            active--;
            next();
          });
      });
      next();
    });
}

export function errMsg(e: unknown): string {
  return e instanceof Error ? e.message : String(e);
}

export function hashString(s: string): string {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return (h >>> 0).toString(36);
}

export function mimeFor(file: string): string {
  const ext = path.extname(file).toLowerCase();
  return (
    { ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".mp4": "video/mp4", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".svg": "image/svg+xml" }[ext] ??
    "application/octet-stream"
  );
}
