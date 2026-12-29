"use client";
import Link from "next/link";
import { useState } from "react";
import { useMe } from "@/components/me";
import { Badge, Empty, ErrorBox, Pager, Skeleton, Trajet, useToast } from "@/components/ui";
import { fmtDate, useApi } from "@/lib/api";
import { STATUTS, STATUT_LABEL, type Colis, type Page } from "@/lib/types";

export default function MesColis() {
  const me = useMe();
  const toast = useToast();
  const [page, setPage] = useState(1);
  const [statut, setStatut] = useState("");
  const { data, error, loading, reload } = useApi<Page<Colis>>(`clients/${me.id_client_expediteur}/colis?page=${page}&size=9&sort_by=date_creation&order=desc${statut && `&statut=${statut}`}`);
  return (
    <>
      <header className="page-head"><h1>Mes colis</h1><Link className="btn" href="/espace/nouveau">+ Nouvel envoi</Link></header>
      <div className="tabs">
        {["", ...STATUTS].map((s) => <button key={s} aria-pressed={statut === s} onClick={() => { setStatut(s); setPage(1); }}>{s ? STATUT_LABEL[s as Colis["statut"]] : "Tous"}</button>)}
      </div>
      {error && <ErrorBox message={error} retry={reload} />}
      {loading && !data ? <Skeleton /> : data && (data.items.length === 0 ? <Empty title="Aucun colis"><Link className="btn" href="/espace/nouveau">Envoyer un colis</Link></Empty> : (
        <div className="cards">{data.items.map((c) => (
          <article key={c.id} className="waybill">
            <header><span className="mono">{c.numero_suivi}</span><Badge statut={c.statut} /></header>
            <h2>{c.ville_destination}</h2>
            <p className="muted">{c.description} · {c.poids} kg · {fmtDate(c.date_creation)}</p>
            <Trajet statut={c.statut} compact />
            <div className="inline">
              <Link className="btn ghost sm" href={`/suivi/${c.numero_suivi}`}>Voir le suivi</Link>
              <button className="btn ghost sm" onClick={() => navigator.clipboard.writeText(`${location.origin}/suivi/${c.numero_suivi}`).then(() => toast("Lien de suivi copié"), () => toast("Copie impossible", true))}>Copier le lien</button>
            </div>
          </article>
        ))}</div>
      ))}
      {data && <Pager page={data.page} pages={data.pages} total={data.total} onPage={setPage} />}
    </>
  );
}
