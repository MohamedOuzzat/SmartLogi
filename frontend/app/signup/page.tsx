"use client";
import { Van } from "@/components/vehicles";
import { ThemeToggle } from "@/components/theme";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { PERSON } from "@/components/crud";
import { ErrorBox, Field, Logo } from "@/components/ui";

export default function Signup() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const { confirmation, ...body } = Object.fromEntries(new FormData(e.currentTarget)) as Record<string, string>;
    if (confirmation !== body.mot_de_passe) return setError("Les deux mots de passe sont différents.");
    setBusy(true); setError("");
    const r = await fetch("/api/auth/register", { method: "POST", body: JSON.stringify(body) });
    if (r.ok) return router.replace("/espace");
    const data = await r.json().catch(() => ({}));
    const details: { field: string; message: string }[] = data.details?.errors ?? [];
    setError(details.length ? details.map((d) => `${d.field.replace("body.", "")} : ${d.message}`).join(" · ") : data.message ?? "Inscription impossible.");
    setBusy(false);
  }

  return (
    <div className="login">
      <aside><Logo /><div className="aside-art"><Van /></div><h1>Envoyez,<br />puis suivez<br />chaque étape.</h1></aside>
      <main>
        <ThemeToggle />
        <form onSubmit={submit} className="stack">
          <h2>Créer un compte client</h2>
          <p className="muted">Déjà inscrit ? <Link href="/login">Se connecter</Link></p>
          {error && <ErrorBox message={error} />}
          <div className="form-grid">
            {PERSON.map((i) => (
              <Field key={i.name} label={i.label} hint={i.hint}>
                <input name={i.name} type={i.type ?? "text"} pattern={i.pattern} minLength={i.minLength} required />
              </Field>
            ))}
          </div>
          <Field label="Mot de passe" hint="8 caractères minimum"><input name="mot_de_passe" type="password" minLength={8} autoComplete="new-password" required /></Field>
          <Field label="Confirmer le mot de passe"><input name="confirmation" type="password" minLength={8} autoComplete="new-password" required /></Field>
          <button className="btn lg" disabled={busy}>{busy ? "Création…" : "Créer mon compte"}</button>
        </form>
      </main>
    </div>
  );
}
