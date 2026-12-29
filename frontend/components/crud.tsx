"use client";
import { useEffect, useState } from "react";
import { Empty, ErrorBox, Field, Modal, Pager, Skeleton, useAction } from "@/components/ui";
import { api, useApi } from "@/lib/api";
import type { Page } from "@/lib/types";

export interface Input {
  name: string; label: string; type?: string; pattern?: string; hint?: string; minLength?: number;
  options?: [string, string][]; numeric?: boolean;
}
type Row = { id: number } & Record<string, unknown>;

export const PHONE: Input = { name: "telephone", label: "Téléphone", type: "tel", pattern: "(\\+212|0)[5-7][0-9]{8}", hint: "0612345678 ou +212612345678" };
export const PERSON: Input[] = [
  { name: "prenom", label: "Prénom", minLength: 2 }, { name: "nom", label: "Nom", minLength: 2 },
  { name: "email", label: "Email", type: "email" }, PHONE, { name: "adresse", label: "Adresse", minLength: 3 },
];

/** One screen for the four reference lists: search, create, edit, delete. */
export function Crud({ title, noun, path, inputs, columns }: {
  title: string; noun: string; path: string; inputs: Input[]; columns: [string, (row: any) => React.ReactNode][];
}) {
  const [search, setSearch] = useState("");
  const [term, setTerm] = useState("");
  const [page, setPage] = useState(1);
  const [edit, setEdit] = useState<Row | "new" | null>(null);
  const { busy, run } = useAction();
  useEffect(() => { const t = setTimeout(() => { setTerm(search); setPage(1); }, 300); return () => clearTimeout(t); }, [search]);
  const { data, error, loading, reload } = useApi<Page<Row>>(`${path}?page=${page}&size=10${term ? `&search=${encodeURIComponent(term)}` : ""}`);
  const row = edit && edit !== "new" ? edit : null;

  async function save(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const body = Object.fromEntries(inputs.map((i) => [i.name, i.numeric ? Number(f.get(i.name)) : String(f.get(i.name)).trim()]));
    if (await run(() => api(row ? `${path}/${row.id}` : path, row ? "PATCH" : "POST", body), row ? "Modifications enregistrées" : "Ajouté")) { setEdit(null); reload(); }
  }

  return (
    <>
      <header className="page-head"><h1>{title}</h1><button className="btn" onClick={() => setEdit("new")}>+ {noun}</button></header>
      <div className="filters"><input type="search" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Rechercher…" aria-label="Rechercher" /></div>
      {error && <ErrorBox message={error} retry={reload} />}
      {loading && !data ? <Skeleton /> : data && (data.items.length === 0 ? <Empty title="Rien à afficher"><button className="btn" onClick={() => setEdit("new")}>+ {noun}</button></Empty> : (
        <div className="table-wrap card">
          <table>
            <thead><tr>{columns.map(([h]) => <th key={h}>{h}</th>)}<th><span className="sr">Actions</span></th></tr></thead>
            <tbody>{data.items.map((r) => (
              <tr key={r.id} className="static">
                {columns.map(([h, render]) => <td key={h}>{render(r)}</td>)}
                <td className="actions">
                  <button className="btn ghost sm" onClick={() => setEdit(r)}>Modifier</button>
                  <button className="btn ghost sm danger" disabled={busy} onClick={async () => {
                    if (confirm("Supprimer définitivement cet élément ?") && await run(() => api(`${path}/${r.id}`, "DELETE"), "Supprimé")) reload();
                  }}>Supprimer</button>
                </td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      ))}
      {data && <Pager page={data.page} pages={data.pages} total={data.total} onPage={setPage} />}
      {edit && (
        <Modal title={row ? "Modifier" : noun} onClose={() => setEdit(null)}>
          <form className="stack" onSubmit={save}>
            {inputs.map((i) => (
              <Field key={i.name} label={i.label} hint={i.hint}>
                {i.options ? (
                  <select name={i.name} defaultValue={String(row?.[i.name] ?? "")} required>
                    <option value="" disabled>Choisir…</option>
                    {i.options.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
                  </select>
                ) : <input name={i.name} type={i.type ?? "text"} pattern={i.pattern} minLength={i.minLength} defaultValue={String(row?.[i.name] ?? "")} required />}
              </Field>
            ))}
            <button className="btn" disabled={busy}>Enregistrer</button>
          </form>
        </Modal>
      )}
    </>
  );
}
