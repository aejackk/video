import fs from "node:fs";
import path from "node:path";
import OpenAI, { toFile } from "openai";
import sharp from "sharp";
import { getBrand, getSettings } from "../config.js";
import { download, ProviderError } from "../util.js";
import { falRun, falUpload } from "./fal.js";

export interface ImageRequest {
  prompt: string;
  /** Absolute paths of reference images (character sheets, style frame). */
  refs: string[];
  aspect: "9:16" | "1:1" | "16:9";
  dest: string;
  /** Text shown on the offline draft card. */
  draftTitle?: string;
}

export interface ImageResult {
  path: string;
  provider: string;
  model: string;
  draft: boolean;
}

export async function generateImage(req: ImageRequest, opts: { forceDraft?: boolean } = {}): Promise<ImageResult> {
  const s = getSettings();
  const provider = s.image.provider;
  if (provider === "draft" || opts.forceDraft) return draftCard(req);
  if (provider === "openai") return openaiImage(req);
  return falImage(req);
}

async function falImage(req: ImageRequest): Promise<ImageResult> {
  const s = getSettings();
  const useEdit = req.refs.length > 0;
  const endpoint = useEdit ? s.image.falEditModel : s.image.falModel;
  const imageUrls = useEdit ? await Promise.all(req.refs.slice(0, 8).map(falUpload)) : [];
  let input: Record<string, unknown>;
  if (endpoint.includes("seedream")) {
    const size = req.aspect === "9:16" ? { width: 1152, height: 2048 } : req.aspect === "16:9" ? { width: 2048, height: 1152 } : { width: 1536, height: 1536 };
    input = { prompt: req.prompt, image_size: size, num_images: 1, enable_safety_checker: true, ...(useEdit ? { image_urls: imageUrls } : {}) };
  } else {
    // Nano Banana (Gemini image) family and most other fal image models.
    input = { prompt: req.prompt, aspect_ratio: req.aspect, resolution: "2K", num_images: 1, output_format: "png", ...(useEdit ? { image_urls: imageUrls } : {}) };
  }
  const out = await falRun<{ images?: { url: string }[] }>({ endpoint, input, timeoutMs: 6 * 60_000 });
  const url = out.images?.[0]?.url;
  if (!url) throw new ProviderError(`fal ${endpoint} returned no image`, "fal", undefined, true);
  await download(url, req.dest);
  await normalizeTo(req.dest, req.aspect);
  return { path: req.dest, provider: "fal", model: endpoint, draft: false };
}

async function openaiImage(req: ImageRequest): Promise<ImageResult> {
  const s = getSettings();
  if (!s.keys.openai) throw new ProviderError("No OpenAI API key configured for image generation.", "openai");
  const client = new OpenAI({ apiKey: s.keys.openai, maxRetries: 2 });
  const size = req.aspect === "9:16" ? "1024x1536" : req.aspect === "16:9" ? "1536x1024" : "1024x1024";
  try {
    const res = req.refs.length
      ? await client.images.edit({
          model: s.image.openaiModel,
          image: await Promise.all(req.refs.slice(0, 8).map((f) => toFile(fs.createReadStream(f), path.basename(f), { type: "image/png" }))),
          prompt: req.prompt,
          size,
        })
      : await client.images.generate({ model: s.image.openaiModel, prompt: req.prompt, size });
    const b64 = res.data?.[0]?.b64_json;
    const url = res.data?.[0]?.url;
    if (b64) fs.writeFileSync(req.dest, Buffer.from(b64, "base64"));
    else if (url) await download(url, req.dest);
    else throw new ProviderError("OpenAI returned no image", "openai", undefined, true);
  } catch (e) {
    if (e instanceof ProviderError) throw e;
    if (e instanceof OpenAI.APIError) throw new ProviderError(`OpenAI image error ${e.status}: ${e.message}`, "openai", e.status, (e.status ?? 0) >= 500 || e.status === 429);
    throw e;
  }
  await normalizeTo(req.dest, req.aspect);
  return { path: req.dest, provider: "openai", model: s.image.openaiModel, draft: false };
}

/** Center-crop to the exact aspect so every keyframe matches the 9:16 canvas. */
async function normalizeTo(file: string, aspect: ImageRequest["aspect"]): Promise<void> {
  const [w, h] = aspect === "9:16" ? [1080, 1920] : aspect === "16:9" ? [1920, 1080] : [1536, 1536];
  const buf = await sharp(file).resize(w, h, { fit: "cover", position: "attention" }).png().toBuffer();
  fs.writeFileSync(file, buf);
}

// ---------------------------------------------------------------- offline draft card

export function escapeXml(s: string): string {
  return s.replace(/[<>&'"]/g, (c) => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;", "'": "&apos;", '"': "&quot;" })[c]!);
}

export function wrap(text: string, maxChars: number, maxLines = 99): string[] {
  const words = text.split(/\s+/).filter(Boolean);
  const lines: string[] = [];
  let cur = "";
  for (const w of words) {
    if ((cur + " " + w).trim().length > maxChars && cur) {
      lines.push(cur);
      cur = w;
    } else cur = (cur + " " + w).trim();
  }
  if (cur) lines.push(cur);
  if (lines.length > maxLines) {
    const kept = lines.slice(0, maxLines);
    kept[maxLines - 1] = kept[maxLines - 1].replace(/\s*\S*$/, "") + "…";
    return kept;
  }
  return lines;
}

/**
 * Storyboard card used when no image provider is configured. It is clearly labelled as a
 * draft so it can never be mistaken for real generated artwork.
 */
export async function draftCard(req: ImageRequest): Promise<ImageResult> {
  const brand = getBrand();
  const [W, H] = req.aspect === "9:16" ? [1080, 1920] : req.aspect === "16:9" ? [1920, 1080] : [1536, 1536];
  const lines = wrap(req.prompt.split(" STYLE:")[0].replace(/\s+/g, " "), 34, 16);
  const title = escapeXml(req.draftTitle ?? "Storyboard frame");
  const body = lines
    .map((l, i) => `<text x="90" y="${560 + i * 62}" font-family="'Baloo 2', Inter, sans-serif" font-size="44" fill="#ffffff" fill-opacity="0.92">${escapeXml(l)}</text>`)
    .join("");
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${brand.colors.secondary}"/><stop offset="1" stop-color="${brand.colors.primary}"/></linearGradient></defs>
  <rect width="100%" height="100%" fill="url(#g)"/>
  <circle cx="${W * 0.82}" cy="${H * 0.15}" r="220" fill="#ffffff" fill-opacity="0.07"/>
  <circle cx="${W * 0.12}" cy="${H * 0.88}" r="300" fill="#ffffff" fill-opacity="0.06"/>
  <rect x="60" y="140" width="${W - 120}" height="110" rx="28" fill="#000" fill-opacity="0.35"/>
  <text x="90" y="215" font-family="'Lilita One', Inter, sans-serif" font-size="56" fill="${brand.colors.accent}">DRAFT FRAME · no image AI</text>
  <text x="90" y="420" font-family="'Lilita One', Inter, sans-serif" font-size="78" fill="#ffffff">${title}</text>
  ${body}
</svg>`;
  await sharp(Buffer.from(svg)).png().toFile(req.dest);
  return { path: req.dest, provider: "draft", model: "storyboard-card", draft: true };
}
