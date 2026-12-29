"use client";
import { ThemeToggle } from "@/components/theme";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";
import { HOME, MeCtx } from "@/components/me";
import { ErrorBox, Logo, Skeleton } from "@/components/ui";
import { useApi } from "@/lib/api";
import type { Me, Role } from "@/lib/types";

const NAV: Record<Role, [string, string][]> = {
  GESTIONNAIRE: [["tableau", "Tableau de bord"], ["colis", "Colis"], ["zones", "Zones"], ["livreurs", "Livreurs"], ["clients", "Clients"], ["destinataires", "Destinataires"], ["comptes", "Comptes"]],
  LIVREUR: [["tournee", "Ma tournée"]],
  CLIENT: [["mes-colis", "Mes colis"], ["nouveau", "Nouvel envoi"]],
};

export default function Espace({ children }: { children: React.ReactNode }) {
  const { data: me, error, reload } = useApi<Me>("auth/me");
  const path = usePathname();
  const router = useRouter();
  const section = path.split("/")[2];
  const allowed = !!me && NAV[me.role].some(([s]) => s === section);
  useEffect(() => { if (me && !allowed) router.replace(HOME[me.role]); }, [me, allowed, router]);

  async function logout() {
    await fetch("/api/auth/logout", { method: "POST" });
    location.assign("/login");
  }

  if (error) return <main className="content"><ErrorBox message={error} retry={reload} /></main>;
  if (!me || !allowed) return <main className="content"><Skeleton /></main>;
  return (
    <MeCtx.Provider value={me}>
      <div className="shell">
        <aside className="side">
          <Logo href={HOME[me.role]} />
          <nav>{NAV[me.role].map(([s, label]) => <Link key={s} href={`/espace/${s}`} aria-current={s === section ? "page" : undefined}>{label}</Link>)}</nav>
          <div className="who">
            <strong>{me.email}</strong><small>{me.role.toLowerCase()}</small>
            <div><ThemeToggle /><button className="btn ghost sm" onClick={logout}>Sortir</button></div>
          </div>
        </aside>
        <main className="content">{children}</main>
      </div>
    </MeCtx.Provider>
  );
}
