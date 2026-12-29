"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { Badge, Empty, ErrorBox, Prio, Skeleton } from "@/components/ui";
import { api, fmtDate, useApi } from "@/lib/api";
import { STATUTS, STATUT_HINT, STATUT_LABEL, type Colis, type Page } from "@/lib/types";

export default function Tableau() {
  const [counts, setCounts] = useState<number[]>();
  const [error, setError] = useState("");
  const recent = useApi<Page<Colis>>("colis?sort_by=date_creation&order=desc&size=6");
  const urgent = useApi<Page<Colis>>("colis?priorite=HAUTE&sort_by=date_creation&size=100");
  useEffect(() => {
    Promise.all(STATUTS.map((s) => api<Page<Colis>>(`colis?statut=${s}&size=1`).then((r) => r.total)))
      .then(setCounts, (e: Error) => setError(e.message));
  }, []);
  const total = counts?.reduce((a, b) => a + b, 0) ?? 0;
  const open = urgent.data?.items.filter((c) => c.statut !== "LIVRE") ?? [];
  return (
    <>
      <header className="page-head"><div><h1>Tableau de bord</h1><p className="muted">{counts ? `${total} colis · ${total - counts[4]} en cours` : "Chargement…"}</p></div></header>
      {error && <ErrorBox message={error} />}
      <section className="flow" aria-label="Colis par étape">
        {STATUTS.map((s, i) => (
          <Link key={s} href={`/espace/colis?statut=${s}`} className={`stop s-${s}`}>
            <b>{counts ? counts[i] : "–"}</b><span>{STATUT_LABEL[s]}</span><small>{STATUT_HINT[s]}</small>
            <i style={{ width: `${total && counts ? (counts[i] / total) * 100 : 0}%` }} />
          </Link>
        ))}
      </section>
      <div className="grid-2">
        {([["Derniers colis", recent.data?.items, recent.loading], ["Priorité haute à livrer", open.slice(0, 6), urgent.loading]] as const).map(([title, items, loading]) => (
          <section key={title} className="card">
            <h2>{title}</h2>
            {loading ? <Skeleton /> : !items?.length ? <Empty title="Rien ici" /> : (
              <ul className="rows">{items.map((c) => (
                <li key={c.id}><Link href={`/espace/colis/${c.id}`}>
                  <span><b className="mono">{c.numero_suivi}</b><small>{c.ville_destination} · {fmtDate(c.date_creation)}</small></span>
                  <Prio p={c.priorite} /><Badge statut={c.statut} />
                </Link></li>
              ))}</ul>
            )}
          </section>
        ))}
      </div>
    </>
  );
}
