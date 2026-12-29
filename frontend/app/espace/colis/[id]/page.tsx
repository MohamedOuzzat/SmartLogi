"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { use, useState } from "react";
import { Badge, ErrorBox, Field, Modal, Prio, Skeleton, Timeline, Trajet, useAction } from "@/components/ui";
import { api, fmtDate, useAll, useApi } from "@/lib/api";
import { PRIORITE_LABEL, type Colis, type Etape, type Livreur, type Personne, type Zone } from "@/lib/types";

export default function Detail({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const router = useRouter();
  const colis = useApi<Colis>(`colis/${id}`);
  const histo = useApi<Etape[]>(`colis/${id}/historique`);
  const c = colis.data;
  const dest = useApi<Personne>(c ? `destinataires/${c.destinataire_id}` : null);
  const sender = useApi<Personne>(c ? `clients/${c.client_expediteur_id}` : null);
  const [zones] = useAll<Zone>("zones");
  const [livreurs] = useAll<Livreur>("livreurs");
  const [editing, setEditing] = useState(false);
  const { busy, run } = useAction();

  if (colis.error) return <ErrorBox message={colis.error} />;
  if (!c) return <Skeleton rows={6} />;
  const assignable = ["CREE", "COLLECTE", "EN_STOCK"].includes(c.statut);
  const inZone = livreurs.filter((l) => l.zone_id === c.zone_id);
  const current = livreurs.find((l) => l.id === c.livreur_id);
  const refresh = () => { colis.reload(); histo.reload(); };
  const person = (title: string, p?: Personne) => (
    <section className="card"><h2>{title}</h2>{p ? <p><b>{p.prenom} {p.nom}</b><br />{p.adresse}<br /><a href={`tel:${p.telephone}`}>{p.telephone}</a> · {p.email}</p> : <Skeleton rows={2} />}</section>
  );

  return (
    <>
      <Link href="/espace/colis" className="muted">← Tous les colis</Link>
      <header className="page-head">
        <div><h1 className="mono">{c.numero_suivi}</h1><p><Badge statut={c.statut} /> <Prio p={c.priorite} /> <span className="muted">créé le {fmtDate(c.date_creation, true)}</span></p></div>
        <div className="actions">
          <Link className="btn ghost" href={`/suivi/${c.numero_suivi}`}>Vue publique</Link>
          {c.statut !== "LIVRE" && <button className="btn ghost" onClick={() => setEditing(true)}>Modifier</button>}
          {c.statut === "CREE" && <button className="btn danger" disabled={busy} onClick={async () => {
            if (confirm(`Supprimer définitivement ${c.numero_suivi} ?`) && await run(() => api(`colis/${id}`, "DELETE"), "Colis supprimé")) router.replace("/espace/colis");
          }}>Supprimer</button>}
        </div>
      </header>
      <section className="card"><Trajet statut={c.statut} /></section>
      <div className="grid-2">
        <div className="stack">
          <section className="card">
            <h2>Envoi</h2>
            <dl>
              <dt>Contenu</dt><dd>{c.description}</dd>
              <dt>Poids</dt><dd>{c.poids} kg</dd>
              <dt>Destination</dt><dd>{c.ville_destination}</dd>
              <dt>Zone</dt><dd>{zones.find((z) => z.id === c.zone_id)?.nom ?? `#${c.zone_id}`}</dd>
              <dt>Preuve</dt><dd>{c.chemin_preuve_livraison ? "✓ Fichier reçu" : "Pas encore"}</dd>
            </dl>
          </section>
          <section className="card">
            <h2>Livreur</h2>
            {current ? <p><b>{current.prenom} {current.nom}</b> · {current.vehicule}<br /><a href={`tel:${current.telephone}`}>{current.telephone}</a></p> : <p className="warn">Aucun livreur affecté.</p>}
            {assignable ? (inZone.length ? (
              <div className="inline">
                <select value="" disabled={busy} aria-label="Affecter un livreur" onChange={async (e) => {
                  if (await run(() => api(`colis/${id}/affectation`, "PUT", { livreur_id: Number(e.target.value) }), "Livreur affecté")) refresh();
                }}>
                  <option value="" disabled>{current ? "Changer de livreur…" : "Affecter un livreur de la zone…"}</option>
                  {inZone.filter((l) => l.id !== c.livreur_id).map((l) => <option key={l.id} value={l.id}>{l.prenom} {l.nom} · {l.vehicule}</option>)}
                </select>
                {current && <button className="btn ghost" disabled={busy} onClick={async () => { if (await run(() => api(`colis/${id}/affectation`, "DELETE"), "Affectation retirée")) refresh(); }}>Retirer</button>}
              </div>
            ) : <p className="muted">Aucun livreur dans cette zone. <Link href="/espace/livreurs">Gérer les livreurs</Link></p>) : <p className="muted">L&apos;affectation est figée à partir du transit.</p>}
          </section>
          {person("Destinataire", dest.data)}
          {person("Expéditeur", sender.data)}
        </div>
        <section className="card"><h2>Historique</h2>{histo.data ? <Timeline etapes={histo.data} /> : <Skeleton />}</section>
      </div>
      {editing && (
        <Modal title="Modifier le colis" onClose={() => setEditing(false)}>
          <form className="stack" onSubmit={async (e) => {
            e.preventDefault();
            const f = Object.fromEntries(new FormData(e.currentTarget)) as Record<string, string>;
            const body: Record<string, unknown> = { priorite: f.priorite };
            if (c.statut === "CREE") Object.assign(body, { description: f.description, poids: f.poids, ville_destination: f.ville_destination, zone_id: Number(f.zone_id) });
            if (await run(() => api(`colis/${id}`, "PATCH", body), "Colis mis à jour")) { setEditing(false); refresh(); }
          }}>
            <Field label="Priorité"><select name="priorite" defaultValue={c.priorite}>{Object.entries(PRIORITE_LABEL).map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select></Field>
            {c.statut === "CREE" ? <>
              <Field label="Contenu"><input name="description" defaultValue={c.description} minLength={3} maxLength={500} required /></Field>
              <Field label="Poids (kg)"><input name="poids" type="number" step="0.01" min="0.01" defaultValue={c.poids} required /></Field>
              <Field label="Ville"><input name="ville_destination" defaultValue={c.ville_destination} minLength={2} required /></Field>
              <Field label="Zone" hint="Changer de zone retire le livreur."><select name="zone_id" defaultValue={c.zone_id}>{zones.map((z) => <option key={z.id} value={z.id}>{z.nom}</option>)}</select></Field>
            </> : <p className="muted">Après la collecte, seule la priorité reste modifiable.</p>}
            <button className="btn" disabled={busy}>Enregistrer</button>
          </form>
        </Modal>
      )}
    </>
  );
}
