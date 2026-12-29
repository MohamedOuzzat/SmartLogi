"use client";
import { useCallback, useEffect, useState } from "react";
import type { Page } from "./types";

export class ApiError extends Error {
  constructor(message: string, public status: number) { super(message); }
}

export async function api<T>(path: string, method = "GET", body?: unknown): Promise<T> {
  const isForm = body instanceof FormData;
  const r = await fetch(`/api/backend/${path}`, {
    method,
    headers: body && !isForm ? { "content-type": "application/json" } : undefined,
    body: isForm ? body : body ? JSON.stringify(body) : undefined,
  });
  if (r.status === 204) return undefined as T;
  const data = await r.json().catch(() => ({}));
  if (!r.ok) {
    if (r.status === 401 && location.pathname.startsWith("/espace")) location.assign("/login");
    const details: { field: string; message: string }[] = data.details?.errors ?? [];
    const message = details.length
      ? details.map((d) => `${d.field.replace(/^body\.?/, "") || "Formulaire"} : ${d.message}`).join(" · ")
      : data.message ?? "Une erreur est survenue.";
    throw new ApiError(message, r.status);
  }
  return data as T;
}

/** GET with loading / error state. Pass null to skip. */
export function useApi<T>(path: string | null) {
  const [state, setState] = useState<{ data?: T; error?: string; loading: boolean }>({ loading: !!path });
  const [tick, setTick] = useState(0);
  useEffect(() => {
    if (!path) return;
    let alive = true;
    setState((s) => ({ ...s, loading: true }));
    api<T>(path).then(
      (data) => alive && setState({ data, loading: false }),
      (e: Error) => alive && setState({ error: e.message, loading: false }),
    );
    return () => { alive = false; };
  }, [path, tick]);
  const reload = useCallback(() => setTick((t) => t + 1), []);
  return { ...state, reload };
}

/** Every item of a paginated list (the API caps a page at 100). */
export async function fetchAll<T>(path: string): Promise<T[]> {
  const out: T[] = [];
  for (let page = 1; ; page++) {
    const r = await api<Page<T>>(`${path}?page=${page}&size=100`);
    out.push(...r.items);
    if (page >= r.pages) return out;
  }
}

export function useAll<T>(path: string | null) {
  const [items, setItems] = useState<T[]>([]);
  const [tick, setTick] = useState(0);
  useEffect(() => {
    if (!path) return;
    let alive = true;
    fetchAll<T>(path).then((r) => alive && setItems(r)).catch(() => {});
    return () => { alive = false; };
  }, [path, tick]);
  return [items, useCallback(() => setTick((t) => t + 1), [])] as const;
}

export const fmtDate = (s: string, time = false) =>
  new Intl.DateTimeFormat("fr-MA", { day: "2-digit", month: "short", year: "numeric", ...(time && { hour: "2-digit", minute: "2-digit" }) }).format(new Date(s));
