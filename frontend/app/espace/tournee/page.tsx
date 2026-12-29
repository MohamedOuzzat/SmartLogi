"use client";
import { useState } from "react";
import { useMe } from "@/components/me";
import { Badge, Empty, Prio, Trajet, useAction } from "@/components/ui";
import { api, useAll } from "@/lib/api";
import { STATUTS, STATUT_LABEL, type Colis } from "@/lib/types";

const RANK = { HAUTE: 0, NORMALE: 1, BASSE: 2 };

function Carte({ c, base, reload }: { c: Colis; base: string; reload: () => void }) {
  const { busy, run } = useAction();
  const [note, setNote] = useState("");
  const next = STATUTS[STATUTS.indexOf(c.statut) + 1];
  const needsProof = c.statut === "EN_TRANSIT" && !c.chemin_preuve_livraison;
  return (
    <article className="waybill">
      <header><span className="mono">{c.numero_suivi}</span><Prio p={c.priorite} /></header>
      <h2>{c.ville_destination}</h2>
      <p className="muted">{c.description} · {c.poids} kg</p>
      <Badge statut={c.statut} /><Trajet statut={c.statut} compact />
      {next && <>
        <input value={note} onChange={(e) => setNote(e.target.value)} maxLength={500} placeholder="Commentaire (facultatif)" aria-label="Commentaire" />
        {c.statut === "EN_TRANSIT" && (
          <label className="upload">
            {c.chemin_preuve_livraison ? "✓ Preuve jointe · remplacer" : "Joindre la preuve (JPEG, PNG, PDF · 5 Mo)"}
            <input type="file" accept="image/jpeg,image/png,application/pdf" capture="environment" disabled={busy} onChange={async (e) => {
              const file = e.target.files?.[0];
              if (!file) return;
              const form = new FormData(); form.append("file", file);
              if (await run(() => api(`${base}/${c.id}/preuve`, "PUT", form), "Preuve enregistrée")) reload();
            }} />
          </label>
        )}
        <button className="btn lg" disabled={busy || needsProof} onClick={async () => {
          if (await run(() => api(`${base}/${c.id}/statut`, "PATCH", { commentaire: note || null }), `${c.numero_suivi} : ${STATUT_LABEL[next]}`)) { setNote(""); reload(); }
        }}>{needsProof ? "Preuve requise pour livrer" : `Marquer « ${STATUT_LABEL[next]} »`}</button>
      </>}
    </article>
  );
}

export default function Tournee() {
  const me = useMe();
  const base = `livreurs/${me.id_livreur}/colis`;
  const [items, reload] = useAll<Colis>(base);
  const [done, setDone] = useState(false);
  const todo = items.filter((c) => c.statut !== "LIVRE").sort((a, b) => RANK[a.priorite] - RANK[b.priorite]);
  const shown = done ? items.filter((c) => c.statut === "LIVRE") : todo;
  return (
    <>
      <header className="page-head"><div><h1>Ma tournée</h1><p className="muted">{todo.length} à traiter · {items.length - todo.length} livré{items.length - todo.length > 1 ? "s" : ""}</p></div></header>
      <div className="tabs">
        <button aria-pressed={!done} onClick={() => setDone(false)}>À traiter</button>
        <button aria-pressed={done} onClick={() => setDone(true)}>Livrés</button>
      </div>
      {shown.length === 0 ? <Empty title={done ? "Aucune livraison terminée" : "Tournée terminée"} /> : (
        <div className="cards">{shown.map((c) => <Carte key={c.id} c={c} base={base} reload={reload} />)}</div>
      )}
    </>
  );
}
