"use client";
import { Truck } from "@/components/vehicles";
import { ThemeToggle } from "@/components/theme";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { ErrorBox, Field, Logo } from "@/components/ui";

export default function Login() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [show, setShow] = useState(false);

  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    setBusy(true); setError("");
    const r = await fetch("/api/auth/login", { method: "POST", body: JSON.stringify({ email: f.get("email"), password: f.get("password") }) });
    if (r.ok) return router.replace("/espace");
    setError((await r.json().catch(() => ({}))).message ?? "Connexion impossible.");
    setBusy(false);
  }

  return (
    <div className="login">
      <aside><Logo /><div className="aside-art"><Truck /></div><h1>Le bon colis,<br />au bon livreur,<br />dans la bonne zone.</h1></aside>
      <main>
        <ThemeToggle />
        <form onSubmit={submit} className="stack">
          <h2>Connexion</h2>
          <p className="muted">Pas encore de compte ? <Link href="/signup">Créer un compte client</Link></p>
          {error && <ErrorBox message={error} />}
          <Field label="Email"><input name="email" type="email" autoComplete="username" required autoFocus /></Field>
          <Field label="Mot de passe">
            <span className="with-btn">
              <input name="password" type={show ? "text" : "password"} autoComplete="current-password" required />
              <button type="button" className="btn ghost sm" onClick={() => setShow(!show)}>{show ? "Masquer" : "Voir"}</button>
            </span>
          </Field>
          <button className="btn lg" disabled={busy}>{busy ? "Connexion…" : "Se connecter"}</button>
        </form>
      </main>
    </div>
  );
}
