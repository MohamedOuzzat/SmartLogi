"use client";
import { ThemeToggle } from "@/components/theme";
import Link from "next/link";
import { use } from "react";
import { TrackForm } from "@/components/track-form";
import { Badge, Empty, Logo, Skeleton, Timeline, Trajet } from "@/components/ui";
import { useApi } from "@/lib/api";
import { STATUT_HINT, type Etape } from "@/lib/types";

export default function Suivi({ params }: { params: Promise<{ numero: string }> }) {
  const numero = decodeURIComponent(use(params).numero);
  const { data, error, loading } = useApi<Etape[]>(`suivi/${encodeURIComponent(numero)}`);
  const last = data?.[data.length - 1];
  return (
    <div className="public narrow">
      <nav className="topbar"><Logo /><div className="inline"><ThemeToggle /><Link href="/login" className="btn ghost">Se connecter</Link></div></nav>
      <main className="stack">
        <TrackForm key={numero} initial={numero} />
        {loading && <Skeleton />}
        {error && <Empty title="Aucun colis trouvé"><p>{error}</p><p className="muted">Vérifiez le numéro « {numero} ».</p></Empty>}
        {last && !loading && (
          <article className="waybill big">
            <header><span className="mono">{numero}</span><Badge statut={last.statut} /></header>
            <h1>{STATUT_HINT[last.statut]}</h1>
            <Trajet statut={last.statut} />
            <Timeline etapes={data!} />
            <button className="btn ghost" onClick={() => window.dispatchEvent(new CustomEvent("sdms:ask", { detail: numero }))}>Poser une question sur ce colis</button>
          </article>
        )}
      </main>
    </div>
  );
}
