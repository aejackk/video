import { getSettings } from "../config.js";
import { videoModelById } from "../catalog.js";
import { download, ProviderError, run } from "../util.js";
import { falRun, falUpload } from "./fal.js";

export interface AnimateRequest {
  image: string;
  prompt: string;
  negative: string;
  /** Desired seconds; snapped to what the model supports. */
  duration: number;
  dest: string;
  mode: "final" | "animatic";
  resume?: { requestId: string; endpoint: string };
  onQueued?: (requestId: string, endpoint: string) => void | Promise<void>;
  onProgress?: (msg: string) => void;
  /** Camera hint used by the animatic fallback. */
  cameraHint?: string;
}

export interface AnimateResult {
  path: string;
  provider: string;
  model: string;
  draft: boolean;
  requestedDuration: number;
}

export function snapDuration(model: string, seconds: number): number {
  const allowed = videoModelById(model).durations;
  return allowed.find((d) => d >= seconds - 0.05) ?? allowed[allowed.length - 1];
}

export async function animate(req: AnimateRequest): Promise<AnimateResult> {
  const s = getSettings();
  if (req.mode === "animatic" || s.video.provider === "animatic") return animatic(req);
  const endpoint = req.resume?.endpoint ?? s.video.falModel;
  const duration = snapDuration(endpoint, req.duration);
  const imageUrl = await falUpload(req.image);
  const input = buildInput(endpoint, { prompt: req.prompt, negative: req.negative, imageUrl, duration, resolution: s.video.resolution });
  const out = await falRun<{ video?: { url: string } }>({
    endpoint,
    input,
    resumeRequestId: req.resume?.requestId,
    onQueued: (id) => req.onQueued?.(id, endpoint),
    onProgress: req.onProgress,
    timeoutMs: 30 * 60_000,
  });
  const url = out.video?.url;
  if (!url) throw new ProviderError(`fal ${endpoint} returned no video`, "fal", undefined, true);
  await download(url, req.dest);
  return { path: req.dest, provider: "fal", model: endpoint, draft: false, requestedDuration: duration };
}

function buildInput(
  endpoint: string,
  p: { prompt: string; negative: string; imageUrl: string; duration: number; resolution: string },
): Record<string, unknown> {
  // We add our own music and SFX in the edit, so native audio is disabled (it is also cheaper).
  if (endpoint.includes("kling-video")) {
    return { prompt: p.prompt, start_image_url: p.imageUrl, duration: String(p.duration), generate_audio: false, negative_prompt: p.negative, cfg_scale: 0.5 };
  }
  if (endpoint.includes("seedance")) {
    return { prompt: p.prompt, image_url: p.imageUrl, duration: String(p.duration), resolution: p.resolution, aspect_ratio: "9:16", generate_audio: false };
  }
  if (endpoint.includes("veo3")) {
    return { prompt: p.prompt, image_url: p.imageUrl, duration: `${p.duration}s`, aspect_ratio: "9:16", resolution: p.resolution, generate_audio: false, negative_prompt: p.negative };
  }
  // Generic image-to-video contract used by most fal models.
  return { prompt: p.prompt, image_url: p.imageUrl, duration: p.duration, aspect_ratio: "9:16", negative_prompt: p.negative };
}

/**
 * Animatic: a local camera move over the keyframe. This is NOT AI animation. It exists for
 * cheap timing previews and is always marked as a draft in the UI and the export.
 */
async function animatic(req: AnimateRequest): Promise<AnimateResult> {
  const d = Math.max(1, req.duration);
  const frames = Math.round(d * 30);
  const hint = (req.cameraHint ?? "").toLowerCase();
  let z = `1+0.12*on/${frames}`;
  let x = "iw/2-(iw/zoom/2)";
  let y = "ih/2-(ih/zoom/2)";
  if (/pull|out|reveal/.test(hint)) z = `1.14-0.12*on/${frames}`;
  if (/pan.*left|left/.test(hint)) x = `(iw-iw/zoom)*(1-on/${frames})`;
  else if (/pan.*right|right|track/.test(hint)) x = `(iw-iw/zoom)*on/${frames}`;
  if (/tilt.*up|crane up/.test(hint)) y = `(ih-ih/zoom)*(1-on/${frames})`;
  await run("ffmpeg", [
    "-y", "-loop", "1", "-i", req.image,
    "-vf", `scale=2160:3840,zoompan=z='${z}':x='${x}':y='${y}':d=${frames}:s=1080x1920:fps=30,format=yuv420p`,
    "-frames:v", String(frames), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", req.dest,
  ]);
  return { path: req.dest, provider: "animatic", model: "local-camera-move", draft: true, requestedDuration: d };
}
