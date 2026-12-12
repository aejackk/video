import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import type { AssetStatus } from "../../shared/types";

// ---------------------------------------------------------------- routing (hash based)

export function useRoute(): [string[], (to: string) => void] {
  const parse = () => window.location.hash.replace(/^#\/?/, "").split("/").filter(Boolean);
  const [parts, setParts] = useState(parse);
  useEffect(() => {
    const on = () => setParts(parse());
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);
  return [parts, (to: string) => (window.location.hash = to)];
}

// ---------------------------------------------------------------- toasts

const ToastCtx = createContext<(msg: string, kind?: "ok" | "err") => void>(() => undefined);
export const useToast = () => useContext(ToastCtx);

export function ToastProvider({ children }: { children: ReactNode }) {
  const [t, setT] = useState<{ msg: string; kind: "ok" | "err" } | null>(null);
  const timer = useRef<number | undefined>(undefined);
  const show = useCallback((msg: string, kind: "ok" | "err" = "ok") => {
    setT({ msg, kind });
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setT(null), kind === "err" ? 9000 : 3500);
  }, []);
  return (
    <ToastCtx.Provider value={show}>
      {children}
      {t && (
        <div className={`toast ${t.kind === "err" ? "err" : ""}`} onClick={() => setT(null)}>
          {t.kind === "err" ? "⚠️ " : "✅ "}
          {t.msg}
        </div>
      )}
    </ToastCtx.Provider>
  );
}

/** Wrap an async action: disables while running, toasts errors. */
export function useAction() {
  const toast = useToast();
  const [busy, setBusy] = useState<string | null>(null);
  const run = useCallback(
    async (label: string, fn: () => Promise<unknown>, success?: string) => {
      setBusy(label);
      try {
        await fn();
        if (success) toast(success);
      } catch (e) {
        toast((e as Error).message, "err");
      } finally {
        setBusy(null);
      }
    },
    [toast],
  );
  return { busy, run };
}

/** Load data and optionally poll. */
export function useLoad<T>(fn: () => Promise<T>, deps: unknown[] = [], pollMs?: (d: T | undefined) => number | undefined) {
  const [data, setData] = useState<T>();
  const [error, setError] = useState<string>();
  const fnRef = useRef(fn);
  fnRef.current = fn;
  const reload = useCallback(async () => {
    try {
      const d = await fnRef.current();
      setData(d);
      setError(undefined);
      return d;
    } catch (e) {
      setError((e as Error).message);
      return undefined;
    }
  }, []);
  useEffect(() => {
    let alive = true;
    let timer: number | undefined;
    const tick = async () => {
      const d = await reload();
      if (!alive) return;
      const ms = pollMs?.(d);
      if (ms) timer = window.setTimeout(tick, ms);
    };
    void tick();
    return () => {
      alive = false;
      window.clearTimeout(timer);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
  return { data, setData, error, reload };
}

export function StatusChip({ status, label }: { status: AssetStatus | string; label?: string }) {
  const cls = status === "done" || status === "rendered" ? "ok" : status === "failed" ? "err" : status === "running" || status === "queued" || status === "generating" || status === "rendering" || status === "scripting" ? "info" : "";
  return (
    <span className={`chip ${cls}`}>
      {(status === "running" || status === "queued" || status === "generating" || status === "rendering" || status === "scripting") && <span className="spinner" />}
      {label ?? status.replace(/_/g, " ")}
    </span>
  );
}

export function Field({ label, children, hint }: { label: string; children: ReactNode; hint?: ReactNode }) {
  return (
    <label className="field">
      {label}
      {children}
      {hint && <span className="muted small" style={{ fontWeight: 400 }}>{hint}</span>}
    </label>
  );
}

export function Progress({ value }: { value: number }) {
  return (
    <div className="progress">
      <div style={{ width: `${Math.max(2, Math.min(100, value))}%` }} />
    </div>
  );
}

export function copy(text: string, toast: (m: string) => void) {
  void navigator.clipboard.writeText(text).then(() => toast("Copied"));
}
