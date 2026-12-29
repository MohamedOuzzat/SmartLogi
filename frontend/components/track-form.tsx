"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";

export function TrackForm({ initial = "" }: { initial?: string }) {
  const router = useRouter();
  const [n, setN] = useState(initial);
  return (
    <form className="track" onSubmit={(e) => { e.preventDefault(); if (n.trim()) router.push(`/suivi/${encodeURIComponent(n.trim().toUpperCase())}`); }}>
      <input className="mono" value={n} onChange={(e) => setN(e.target.value)} placeholder="SL-2026-000123" aria-label="Numéro de suivi" required />
      <button className="btn lg">Suivre →</button>
    </form>
  );
}
