import { ThemeToggle } from "@/components/theme";
import Link from "next/link";
import { Road, Scooter, Truck, Van } from "@/components/vehicles";
import { TrackForm } from "@/components/track-form";
import { Logo, Trajet } from "@/components/ui";

const ROLES = [
  ["Gestionnaire", "Pilote zones, équipes et colis. Affecte le bon livreur et garde l'historique complet."],
  ["Livreur", "Voit sa tournée par priorité, fait avancer chaque colis et joint la preuve de livraison."],
  ["Client expéditeur", "Crée un envoi en trois étapes et suit chacun de ses colis."],
];

export default function Home() {
  return (
    <div className="public">
      <nav className="topbar"><Logo /><div className="inline"><ThemeToggle /><Link href="/login" className="btn ghost">Se connecter</Link><Link href="/signup" className="btn">Créer un compte</Link></div></nav>
      <main>
        <section className="hero">
          <div>
            <p className="kicker">Livraison au Maroc</p>
            <h1>Chaque colis a son <em>trajet</em>. Suivez-le.</h1>
            <p className="lead">Cinq étapes, toujours dans le même sens, chacune datée. Entrez votre numéro de suivi, sans compte.</p>
            <TrackForm />
          </div>
          <article className="waybill" aria-hidden>
            <header><span>Bordereau</span><span className="mono">SL-2026-000123</span></header>
            <div className="wb-route"><div><small>De</small><strong>Safi</strong></div><span>→</span><div><small>Vers</small><strong>Casablanca</strong></div></div>
            <Trajet statut="EN_TRANSIT" />
            <div className="barcode" />
          </article>
        </section>
        <Road />
        <section className="roles">
          {ROLES.map(([t, d], i) => { const Art = [Van, Scooter, Truck][i]; return <article key={t}><Art /><span className="mono">0{i + 1}</span><h2>{t}</h2><p>{d}</p></article>; })}
        </section>
      </main>
      <footer className="muted">SmartLogi · Smart Delivery Management System</footer>
    </div>
  );
}
