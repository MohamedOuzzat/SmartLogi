"use client";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { Badge, Empty, ErrorBox, Pager, Prio, Skeleton, Trajet } from "@/components/ui";
import { fmtDate, useAll, useApi } from "@/lib/api";
import { PRIORITE_LABEL, STATUTS, STATUT_LABEL, type Colis, type Livreur, type Page, type Zone } from "@/lib/types";

/** Filters live in the URL, so a view can be bookmarked and "back" works. */
function List() {
  const router = useRouter();
  const sp = useSearchParams();
  const [q, setQ] = useState(sp.get("q") ?? "");
  const set = (patch: Record<string, string>) => {
    const next = new URLSearchParams(sp);
    if (!("page" in patch)) next.delete("page");
    Object.entries(patch).forEach(([k, v]) => (v ? next.set(k, v) : next.delete(k)));
    router.replace(`?${next}`, { scroll: false });
  };
  useEffect(() => {
    const value = q.trim().length >= 2 ? q.trim() : "";
    if (value === (sp.get("q") ?? "")) return;
    const t = setTimeout(() => set({ q: value }), 300);
    return () => clearTimeout(t);
  });

  const query = new URLSearchParams(sp);
  if (!query.has("sort_by")) { query.set("sort_by", "date_creation"); query.set("order", "desc"); }
  const { data, error, loading, reload } = useApi<Page<Colis>>(`colis?${query}`);
  const [zones] = useAll<Zone>("zones");
  const [livreurs] = useAll<Livreur>("livreurs");
  const select = (name: string, label: string, options: [string, string][]) => (
    <select value={sp.get(name) ?? ""} onChange={(e) => set({ [name]: e.target.value })} aria-label={label}>
      <option value="">{label}</option>
      {options.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
    </select>
  );

  return (
    <>
      <header className="page-head"><div><h1>Colis</h1><p className="muted">Les envois sont créés par les clients expéditeurs.</p></div></header>
      <div className="filters">
        <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Rechercher (2 caractères min.)" aria-label="Rechercher" />
        {select("statut", "Tous les statuts", STATUTS.map((s) => [s, STATUT_LABEL[s]]))}
        {select("priorite", "Toute priorité", Object.entries(PRIORITE_LABEL))}
        {select("zone_id", "Toutes les zones", zones.map((z) => [String(z.id), z.nom]))}
        {select("livreur_id", "Tous les livreurs", livreurs.map((l) => [String(l.id), `${l.prenom} ${l.nom}`]))}
        {select("sort_by", "Tri : date", [["poids", "Tri : poids"], ["priorite", "Tri : priorité"], ["ville", "Tri : ville"], ["statut", "Tri : statut"]])}
      </div>
      {error && <ErrorBox message={error} retry={reload} />}
      {loading && !data ? <Skeleton rows={6} /> : data && (data.items.length === 0 ? <Empty title="Aucun colis"><p className="muted">Modifiez les filtres.</p></Empty> : (
        <div className="table-wrap card">
          <table>
            <thead><tr><th>Numéro</th><th>Destination</th><th>Livreur</th><th>Priorité</th><th>Trajet</th><th>Créé le</th></tr></thead>
            <tbody>{data.items.map((c) => {
              const l = livreurs.find((x) => x.id === c.livreur_id);
              return (
                <tr key={c.id} onClick={() => router.push(`/espace/colis/${c.id}`)}>
                  <td><Link className="mono" href={`/espace/colis/${c.id}`}>{c.numero_suivi}</Link><small>{c.description}</small></td>
                  <td>{c.ville_destination}<small>{zones.find((z) => z.id === c.zone_id)?.nom}</small></td>
                  <td>{l ? `${l.prenom} ${l.nom}` : <span className="warn">À affecter</span>}</td>
                  <td><Prio p={c.priorite} /></td>
                  <td><Badge statut={c.statut} /><Trajet statut={c.statut} compact /></td>
                  <td>{fmtDate(c.date_creation)}</td>
                </tr>
              );
            })}</tbody>
          </table>
        </div>
      ))}
      {data && <Pager page={data.page} pages={data.pages} total={data.total} onPage={(p) => set({ page: String(p) })} />}
    </>
  );
}

export default function ColisPage() { return <Suspense fallback={<Skeleton />}><List /></Suspense>; }
