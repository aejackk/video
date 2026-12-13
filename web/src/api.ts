import type {
  AnimationStyle, Batch, BatchOptions, BrandKit, Category, Character, DurationTarget, NarratorConfig,
  Project, ProviderStatus, RenderEngine, RenderQuality, Script, Settings, VideoModelInfo,
} from "../../shared/types";

export type ProjectWithMeta = Project & {
  meta: { cost: { images: number; videoSeconds: number; usd: number }; wordCount: number; wordBudget: { words: [number, number]; scenes: [number, number] }; voiceStale: boolean };
};

export interface ProjectSummary {
  id: string; createdAt: string; topic: string; category: Category; duration: DurationTarget; styleId: string;
  status: Project["status"]; busy?: string | null; title?: string; hookText?: string; batchId?: string;
  render: Project["render"]; thumbnail?: string; approved: boolean; scenes: number; scenesDone: number; lastError?: string;
  engine: "ai" | "blender";
}

export interface Catalog {
  styles: AnimationStyle[];
  topics: Record<Category, string[]>;
  hookArchetypes: string[];
  videoModels: VideoModelInfo[];
  imageModels: { id: string; t2i: string; label: string; notes: string }[];
  recommendedVoices: { id: string; name: string; gender: string }[];
  openaiVoices: string[];
  durations: DurationTarget[];
  engine: EngineCatalog;
  /** When set, only this character talks (settings → dialogue). */
  onlySpeaker: string | null;
}

export interface EngineCatalog {
  sets: Record<string, { marks: string[]; seats: string[]; surfaces: string[]; props: string[] }>;
  setDescriptions: Record<string, string>;
  actions: string[];
  emotions: string[];
  shots: string[];
  moves: string[];
  props: string[];
  timeOfDay: string[];
  tops: string[];
  bottoms: string[];
  shoes: string[];
  hairStyles: string[];
  accessories: string[];
  patterns?: string[];
  layers?: string[];
  metals?: string[];
  bodyTypes: string[];
  species: string[];
  characterDefaults: Record<string, unknown>;
}

export interface Voice { id: string; name: string; gender?: string; accent?: string; description?: string; previewUrl?: string; provider: "elevenlabs" | "openai" }

async function req<T>(method: string, url: string, body?: unknown): Promise<T> {
  const init: RequestInit = { method, headers: {} };
  if (body instanceof FormData) init.body = body;
  else if (body !== undefined) {
    init.body = JSON.stringify(body);
    (init.headers as Record<string, string>)["Content-Type"] = "application/json";
  }
  const res = await fetch(url, init);
  const text = await res.text();
  const data = text ? JSON.parse(text) : {};
  if (!res.ok) throw new Error(data.error ?? `${res.status} ${res.statusText}`);
  return data as T;
}

export const media = (rel?: string, bust?: string) => (rel ? `/media/${rel}${bust ? `?v=${encodeURIComponent(bust)}` : ""}` : "");

export const api = {
  catalog: () => req<Catalog>("GET", "/api/catalog"),
  status: () =>
    req<{ providers: ProviderStatus[]; finalReady: boolean; finalProblems: string[]; blenderReady: boolean; blenderProblems: string[]; brandReady: boolean; referralSet: boolean }>(
      "GET", "/api/status"),
  settings: () => req<Settings & { keySources: Record<string, string> }>("GET", "/api/settings"),
  saveSettings: (s: Partial<Settings>) => req<Settings & { keySources: Record<string, string> }>("PUT", "/api/settings", s),
  voices: () => req<{ eleven: Voice[]; elevenError?: string; recommended: Catalog["recommendedVoices"]; openai: Voice[] }>("GET", "/api/voices"),
  previewVoice: (narrator: NarratorConfig, text?: string) => req<{ url: string }>("POST", "/api/voices/preview", { narrator, text }),
  brand: () => req<BrandKit>("GET", "/api/brand"),
  saveBrand: (b: Partial<BrandKit>) => req<BrandKit>("PUT", "/api/brand", b),
  uploadLogo: (file: File, variant: "main" | "light") => {
    const fd = new FormData();
    fd.append("file", file);
    return req<{ brand: BrandKit; width: number; height: number; hasAlpha: boolean }>("POST", `/api/brand/logo?variant=${variant}`, fd);
  },
  characters: () => req<Character[]>("GET", "/api/characters"),
  saveCharacter: (c: Partial<Character> & { id: string }) => req<Character[]>("PUT", `/api/characters/${c.id}`, c),
  addCharacter: (c: Partial<Character>) => req<Character[]>("POST", "/api/characters", c),
  deleteCharacter: (id: string) => req<Character[]>("DELETE", `/api/characters/${id}`),
  characterSheet: (id: string, styleId: string) => req<Character[]>("POST", `/api/characters/${id}/sheet`, { styleId }),
  uploadReference: (id: string, styleId: string, file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    return req<Character[]>("POST", `/api/characters/${id}/reference?styleId=${styleId}`, fd);
  },
  music: () => req<string[]>("GET", "/api/music"),
  uploadMusic: (file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    return req<string[]>("POST", "/api/music", fd);
  },
  projects: () => req<ProjectSummary[]>("GET", "/api/projects"),
  project: (id: string) => req<ProjectWithMeta>("GET", `/api/projects/${id}`),
  characterPreview: (id: string, force = false) => req<Character[]>("POST", `/api/characters/${id}/preview`, { force }),
  buildLibrary: () => req<{ path: string; url: string }>("POST", "/api/library/build"),
  createProject: (b: {
    topic: string; category: Category; duration: DurationTarget; styleId: string; castIds: string[]; narrator?: NarratorConfig; extraDirection?: string; blank?: boolean;
    engine?: RenderEngine; renderQuality?: RenderQuality; fps?: 30 | 60;
  }) =>
    req<ProjectWithMeta>("POST", "/api/projects", b),
  patchProject: (id: string, b: Partial<Project>) => req<ProjectWithMeta>("PATCH", `/api/projects/${id}`, b),
  deleteProject: (id: string) => req("DELETE", `/api/projects/${id}`),
  regenerateScript: (id: string, extraDirection?: string) => req("POST", `/api/projects/${id}/script/generate`, { extraDirection }),
  saveScript: (id: string, s: Script) => req<ProjectWithMeta>("PUT", `/api/projects/${id}/script`, s),
  approve: (id: string, approved = true) => req<ProjectWithMeta>("POST", `/api/projects/${id}/approve`, { approved }),
  voice: (id: string, force = false) => req("POST", `/api/projects/${id}/voice`, { force }),
  produce: (id: string, mode: "final" | "animatic", render = true) => req("POST", `/api/projects/${id}/produce`, { mode, render }),
  render: (id: string) => req("POST", `/api/projects/${id}/render`),
  storyboard: (id: string, sceneId?: string) => req("POST", `/api/projects/${id}/storyboard`, { sceneId }),
  cancel: (id: string) => req<{ cancelled: number }>("POST", `/api/projects/${id}/cancel`),
  blendUrl: (id: string, sceneId: string) => `/api/projects/${id}/scenes/${sceneId}/blend`,
  regenerateScene: (id: string, sceneId: string, what: "keyframe" | "clip" | "both" | "storyboard" | "render", mode: "final" | "animatic", promptNotes?: string) =>
    req("POST", `/api/projects/${id}/scenes/${sceneId}/regenerate`, { what, mode, promptNotes }),
  publish: (id: string) =>
    req<{ title: string; tiktok: string; instagram: string; youtube: { title: string; description: string }; hashtags: string[]; referralLink: string; pinnedComment: string }>(
      "GET", `/api/projects/${id}/publish`),
  batches: () => req<Batch[]>("GET", "/api/batches"),
  createBatch: (b: BatchOptions) => req<Batch>("POST", "/api/batches", b),
};
