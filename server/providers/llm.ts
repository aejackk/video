import Anthropic from "@anthropic-ai/sdk";
import { zodOutputFormat } from "@anthropic-ai/sdk/helpers/zod";
import OpenAI from "openai";
import { z } from "zod";
import { getSettings } from "../config.js";
import { ProviderError } from "../util.js";

export interface LlmRequest<T> {
  system: string;
  user: string;
  schema: z.ZodType<T>;
  /** Short label for logs. */
  label: string;
  effort?: "low" | "medium" | "high" | "xhigh";
}

/** Generate a JSON object that validates against `schema` using the configured LLM. */
export async function generateJson<T>(req: LlmRequest<T>): Promise<T> {
  const s = getSettings();
  if (s.llm.provider === "openai") return openaiJson(req);
  return anthropicJson(req);
}

async function anthropicJson<T>(req: LlmRequest<T>): Promise<T> {
  const s = getSettings();
  if (!s.keys.anthropic) {
    throw new ProviderError("No Anthropic API key configured. Add one in Settings (or switch the script writer to OpenAI).", "anthropic");
  }
  const client = new Anthropic({ apiKey: s.keys.anthropic, maxRetries: 3 });
  try {
    const stream = client.beta.messages.stream({
      model: s.llm.anthropicModel,
      max_tokens: 64000,
      thinking: { type: "adaptive" },
      output_config: { effort: req.effort ?? "high", format: zodOutputFormat(req.schema as z.ZodType) },
      // Re-run on a fallback model if a safety classifier declines.
      betas: ["server-side-fallback-2026-07-01"],
      fallbacks: "default",
      system: req.system,
      messages: [{ role: "user", content: req.user }],
    });
    const msg = await stream.finalMessage();
    if (msg.stop_reason === "refusal") {
      throw new ProviderError("The script model declined this request. Try rephrasing the topic.", "anthropic");
    }
    if (msg.stop_reason === "max_tokens") {
      throw new ProviderError("The script model ran out of output tokens. Try a shorter video.", "anthropic");
    }
    const text = msg.content.map((b) => (b.type === "text" ? b.text : "")).join("");
    return parseWithSchema(text, req.schema, "anthropic");
  } catch (e) {
    if (e instanceof ProviderError) throw e;
    if (e instanceof Anthropic.AuthenticationError) throw new ProviderError("Anthropic rejected the API key (401). Check it in Settings.", "anthropic", 401);
    if (e instanceof Anthropic.NotFoundError) throw new ProviderError(`Anthropic model not found: ${s.llm.anthropicModel}`, "anthropic", 404);
    if (e instanceof Anthropic.RateLimitError) throw new ProviderError("Anthropic rate limit hit. Wait a minute and retry.", "anthropic", 429, true);
    if (e instanceof Anthropic.APIConnectionError) throw new ProviderError(`Could not reach Anthropic: ${e.message}`, "anthropic", undefined, true);
    if (e instanceof Anthropic.APIError) throw new ProviderError(`Anthropic error ${e.status}: ${e.message}`, "anthropic", e.status, (e.status ?? 0) >= 500);
    throw e;
  }
}

async function openaiJson<T>(req: LlmRequest<T>): Promise<T> {
  const s = getSettings();
  if (!s.keys.openai) throw new ProviderError("No OpenAI API key configured. Add one in Settings.", "openai");
  const client = new OpenAI({ apiKey: s.keys.openai, maxRetries: 3 });
  const jsonSchema = z.toJSONSchema(req.schema);
  try {
    const res = await client.chat.completions.create({
      model: s.llm.openaiModel,
      response_format: { type: "json_object" },
      messages: [
        { role: "system", content: `${req.system}\n\nRespond with a single JSON object matching this JSON Schema:\n${JSON.stringify(jsonSchema)}` },
        { role: "user", content: req.user },
      ],
    });
    return parseWithSchema(res.choices[0]?.message?.content ?? "", req.schema, "openai");
  } catch (e) {
    if (e instanceof ProviderError) throw e;
    if (e instanceof OpenAI.APIError) throw new ProviderError(`OpenAI error ${e.status}: ${e.message}`, "openai", e.status, (e.status ?? 0) === 429 || (e.status ?? 0) >= 500);
    throw e;
  }
}

function parseWithSchema<T>(text: string, schema: z.ZodType<T>, provider: string): T {
  let raw: unknown;
  try {
    const start = text.indexOf("{");
    const end = text.lastIndexOf("}");
    raw = JSON.parse(text.slice(start, end + 1));
  } catch {
    throw new ProviderError("The script model returned invalid JSON. Retry.", provider, undefined, true);
  }
  const parsed = schema.safeParse(raw);
  if (!parsed.success) {
    throw new ProviderError(`The script model returned an unexpected shape: ${parsed.error.issues.slice(0, 3).map((i) => `${i.path.join(".")}: ${i.message}`).join("; ")}`, provider, undefined, true);
  }
  return parsed.data;
}
