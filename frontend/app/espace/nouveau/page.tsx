"use client";
import Link from "next/link";
import { useState } from "react";
import { PERSON } from "@/components/crud";
import { useMe } from "@/components/me";
import { Field, useAction } from "@/components/ui";
import { api, useAll } from "@/lib/api";
import { PRIORITE_LABEL, type Colis, type Personne, type Zone } from "@/lib/types";

const STEPS = ["Destinataire", "Colis", "Terminé"];

export default function Nouveau() {
  const me = useMe();
  const [zones] = useAll<Zone>("zones");
  const [dest, setDest] = useState<Personne>();
  const [colis, setColis] = useState<Colis>();
  const { busy, run } = useAction();
  const step = colis ? 2 : dest ? 1 : 0;
  const values = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    return Object.fromEntries(new FormData(e.currentTarget)) as Record<string, string>;
  };
  return (
    <div className="wizard">
      <header className="page-head"><h1>Nouvel envoi</h1></header>
      <ol className="steps">{STEPS.map((s, i) => <li key={s} className={i < step ? "done" : i === step ? "now" : ""}><b>{i + 1}</b>{s}</li>)}</ol>
      {step === 0 && (
        <form className="card stack" onSubmit={(e) => { const body = values(e); run(async () => setDest(await api<Personne>("destinataires", "POST", body)), "Destinataire enregistré"); }}>
          <h2>À qui envoyez-vous ?</h2>
          <div className="form-grid">{PERSON.map((i) => <Field key={i.name} label={i.label} hint={i.hint}><input name={i.name} type={i.type ?? "text"} pattern={i.pattern} minLength={i.minLength} required /></Field>)}</div>
          <button className="btn lg" disabled={busy}>Continuer</button>
        </form>
      )}
      {step === 1 && dest && (
        <form className="card stack" onSubmit={(e) => {
          const f = values(e);
          run(async () => setColis(await api<Colis>(`clients/${me.id_client_expediteur}/colis`, "POST", { ...f, zone_id: Number(f.zone_id), destinataire_id: dest.id })), "Colis créé");
        }}>
          <h2>Que contient le colis pour {dest.prenom} {dest.nom} ?</h2>
          <Field label="Contenu"><input name="description" minLength={3} maxLength={500} required autoFocus /></Field>
          <div className="form-grid">
            <Field label="Poids (kg)"><input name="poids" type="number" step="0.01" min="0.01" required /></Field>
            <Field label="Priorité"><select name="priorite" defaultValue="NORMALE">{Object.entries(PRIORITE_LABEL).map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select></Field>
            <Field label="Ville de destination"><input name="ville_destination" minLength={2} required /></Field>
            <Field label="Zone"><select name="zone_id" defaultValue="" required><option value="" disabled>Choisir…</option>{zones.map((z) => <option key={z.id} value={z.id}>{z.nom} ({z.code_postal})</option>)}</select></Field>
          </div>
          <button className="btn lg" disabled={busy}>Créer l&apos;envoi</button>
        </form>
      )}
      {colis && (
        <article className="waybill big center">
          <p>Votre colis est enregistré. Numéro de suivi :</p>
          <h1 className="mono">{colis.numero_suivi}</h1>
          <div className="inline">
            <Link className="btn" href={`/suivi/${colis.numero_suivi}`}>Suivre ce colis</Link>
            <button className="btn ghost" onClick={() => { setColis(undefined); setDest(undefined); }}>Nouvel envoi</button>
          </div>
        </article>
      )}
    </div>
  );
}
