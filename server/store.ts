import fs from "node:fs";
import path from "node:path";
import { customAlphabet } from "nanoid";
import type { Batch, LogEntry, Project } from "../shared/types.js";
import { DATA_DIR, readJson, writeJsonAtomic } from "./config.js";

export const newId = customAlphabet("0123456789abcdefghijklmnopqrstuvwxyz", 10);

const PROJECTS = path.join(DATA_DIR, "projects");
const BATCHES = path.join(DATA_DIR, "batches");

export function projectDir(id: string): string {
  if (!/^[a-z0-9]+$/.test(id)) throw new Error("Invalid project id");
  return path.join(PROJECTS, id);
}

const cache = new Map<string, Project>();

export function getProject(id: string): Project | undefined {
  if (cache.has(id)) return cache.get(id);
  const file = path.join(projectDir(id), "project.json");
  if (!fs.existsSync(file)) return undefined;
  const p = readJson<Project | null>(file, null);
  if (p) cache.set(id, p);
  return p ?? undefined;
}

export function mustGetProject(id: string): Project {
  const p = getProject(id);
  if (!p) throw Object.assign(new Error("Project not found"), { status: 404 });
  return p;
}

export function listProjects(): Project[] {
  if (!fs.existsSync(PROJECTS)) return [];
  return fs
    .readdirSync(PROJECTS)
    .map((id) => {
      try {
        return getProject(id);
      } catch {
        return undefined;
      }
    })
    .filter((p): p is Project => !!p)
    .sort((a, b) => b.createdAt.localeCompare(a.createdAt));
}

export function saveProject(p: Project): Project {
  p.updatedAt = new Date().toISOString();
  if (p.log.length > 300) p.log = p.log.slice(-300);
  cache.set(p.id, p);
  writeJsonAtomic(path.join(projectDir(p.id), "project.json"), p);
  return p;
}

/**
 * Serialised read-modify-write per project. Many scene workers finish concurrently, so every
 * mutation goes through this lock to avoid lost updates.
 */
const locks = new Map<string, Promise<unknown>>();
export function updateProject(id: string, fn: (p: Project) => void | Promise<void>): Promise<Project> {
  const prev = locks.get(id) ?? Promise.resolve();
  const next = prev
    .catch(() => undefined)
    .then(async () => {
      const p = mustGetProject(id);
      await fn(p);
      return saveProject(p);
    });
  locks.set(id, next);
  return next;
}

export function log(id: string, level: LogEntry["level"], msg: string): Promise<Project> {
  const prefix = level === "error" ? "✖" : level === "warn" ? "!" : "·";
  console.log(`[${id}] ${prefix} ${msg}`);
  return updateProject(id, (p) => {
    p.log.push({ at: new Date().toISOString(), level, msg });
  });
}

export function deleteProject(id: string): void {
  cache.delete(id);
  fs.rmSync(projectDir(id), { recursive: true, force: true });
}

// ---------------------------------------------------------------- batches

export function saveBatch(b: Batch): Batch {
  writeJsonAtomic(path.join(BATCHES, `${b.id}.json`), b);
  return b;
}

export function getBatch(id: string): Batch | undefined {
  return readJson<Batch | undefined>(path.join(BATCHES, `${id}.json`), undefined);
}

export function listBatches(): Batch[] {
  if (!fs.existsSync(BATCHES)) return [];
  return fs
    .readdirSync(BATCHES)
    .filter((f) => f.endsWith(".json"))
    .map((f) => readJson<Batch | null>(path.join(BATCHES, f), null))
    .filter((b): b is Batch => !!b)
    .sort((a, b) => b.createdAt.localeCompare(a.createdAt));
}

/**
 * Mark work that was in flight when the server stopped, so the user can retry it. Remote
 * request ids are kept: a retry first tries to collect the finished remote result instead of
 * paying for a new generation.
 */
export function recoverInterrupted(): void {
  for (const p of listProjects()) if (resetInterrupted(p, "Interrupted by a server restart. Retry to resume.")) saveProject(p);
}

/** Clear in-flight markers on one project (busy flag, running assets). Returns true if anything changed. */
export function resetInterrupted(p: Project, reason: string): boolean {
  let changed = false;
  const fix = (a: { status: string; error?: string }) => {
    if (a.status === "running" || a.status === "queued") {
      a.status = "failed";
      a.error = reason;
      changed = true;
    }
  };
  for (const s of p.script?.scenes ?? []) {
    fix(s.keyframe);
    fix(s.clip);
    fix(s.sfxAudio);
  }
  fix(p.voice);
  fix(p.music);
  fix(p.render);
  if (p.busy) {
    p.busy = null;
    changed = true;
  }
  if (p.status === "generating" || p.status === "rendering" || p.status === "scripting") {
    p.status = p.status === "scripting" ? "draft" : "failed";
    changed = true;
  }
  return changed;
}
