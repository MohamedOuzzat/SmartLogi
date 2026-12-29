"use client";
import { useState } from "react";
import { useMe } from "@/components/me";
import { ErrorBox, Field, Modal, Pager, Skeleton, useAction } from "@/components/ui";
import { api, fmtDate, useAll, useApi } from "@/lib/api";
import type { Livreur, Me, Page, Personne, Role } from "@/lib/types";

export default function Comptes() {
  const me = useMe();
  const [page, setPage] = useState(1);
  const [filter, setFilter] = useState("");
  const [open, setOpen] = useState(false);
  const [role, setRole] = useState<Role>("LIVREUR");
  const { busy, run } = useAction();
  const { data, error, loading, reload } = useApi<Page<Me>>(`utilisateurs?page=${page}&size=10${filter && `&role=${filter}`}`);
  const [livreurs] = useAll<Livreur>("livreurs");
  const [clients] = useAll<Personne>("clients");
  const sheet = (u: Me) => {
    const p = u.id_livreur ? livreurs.find((l) => l.id === u.id_livreur) : clients.find((c) => c.id === u.id_client_expediteur);
    return p ? `${p.prenom} ${p.nom}` : "–";
  };
  return (
    <>
      <header className="page-head"><h1>Comptes</h1><button className="btn" onClick={() => setOpen(true)}>+ Nouveau compte</button></header>
      <div className="filters">
        <select value={filter} onChange={(e) => { setFilter(e.target.value); setPage(1); }} aria-label="Rôle">
          <option value="">Tous les rôles</option><option value="GESTIONNAIRE">Gestionnaires</option><option value="LIVREUR">Livreurs</option><option value="CLIENT">Clients</option>
        </select>
      </div>
      {error && <ErrorBox message={error} retry={reload} />}
      {loading && !data ? <Skeleton /> : data && (
        <div className="table-wrap card"><table>
          <thead><tr><th>Email</th><th>Rôle</th><th>Fiche</th><th>Créé le</th><th><span className="sr">Actions</span></th></tr></thead>
          <tbody>{data.items.map((u) => (
            <tr key={u.id} className="static">
              <td><b>{u.email}</b></td><td>{u.role.toLowerCase()}</td><td>{sheet(u)}</td><td>{fmtDate(u.date_creation)}</td>
              <td className="actions">{u.id !== me.id && <button className="btn ghost sm danger" disabled={busy} onClick={async () => {
                if (confirm(`Supprimer le compte ${u.email} ?`) && await run(() => api(`utilisateurs/${u.id}`, "DELETE"), "Compte supprimé")) reload();
              }}>Supprimer</button>}</td>
            </tr>
          ))}</tbody>
        </table></div>
      )}
      {data && <Pager page={data.page} pages={data.pages} total={data.total} onPage={setPage} />}
      {open && (
        <Modal title="Nouveau compte" onClose={() => setOpen(false)}>
          <form className="stack" onSubmit={async (e) => {
            e.preventDefault();
            const f = new FormData(e.currentTarget);
            const sheetId = Number(f.get("fiche"));
            const body = { email: f.get("email"), mot_de_passe: f.get("mot_de_passe"), role,
              id_livreur: role === "LIVREUR" ? sheetId : null, id_client_expediteur: role === "CLIENT" ? sheetId : null };
            if (await run(() => api("utilisateurs", "POST", body), "Compte créé")) { setOpen(false); reload(); }
          }}>
            <Field label="Rôle"><select value={role} onChange={(e) => setRole(e.target.value as Role)}><option value="LIVREUR">Livreur</option><option value="CLIENT">Client</option><option value="GESTIONNAIRE">Gestionnaire</option></select></Field>
            {role !== "GESTIONNAIRE" && (
              <Field label="Fiche liée" hint="Créez d'abord la fiche si elle n'existe pas.">
                <select name="fiche" key={role} defaultValue="" required>
                  <option value="" disabled>Choisir…</option>
                  {(role === "LIVREUR" ? livreurs : clients).map((p) => <option key={p.id} value={p.id}>{p.prenom} {p.nom}</option>)}
                </select>
              </Field>
            )}
            <Field label="Email"><input name="email" type="email" required autoComplete="off" /></Field>
            <Field label="Mot de passe" hint="8 caractères minimum"><input name="mot_de_passe" type="password" minLength={8} required autoComplete="new-password" /></Field>
            <button className="btn" disabled={busy}>Créer le compte</button>
          </form>
        </Modal>
      )}
    </>
  );
}
