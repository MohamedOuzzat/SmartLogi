"use client";
import Link from "next/link";
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import { fmtDate } from "@/lib/api";
import { PRIORITE_LABEL, STATUTS, STATUT_HINT, STATUT_LABEL, type Etape, type Priorite, type Statut } from "@/lib/types";

export function Logo({ href = "/" }: { href?: string }) {
  return (
    <Link href={href} className="logo">
      <svg viewBox="0 0 32 32" width="28" height="28" aria-hidden>
        <path d="M16 1l4.4 6.6L28 4l-3.6 7.6L31 16l-6.6 4.4L28 28l-7.600-3.6L16 31l-4.400-6.600L4 28l3.600-7.600L1 16l6.600-4.400L4 4l7.6 3.6z" fill="var(--signal)" />
        <circle cx="16" cy="16" r="5" fill="var(--paper)" />
      </svg>
      <span>SmartLogi</span>
    </Link>
  );
}

export const Badge = ({ statut }: { statut: Statut }) => <span className={`badge s-${statut}`}>{STATUT_LABEL[statut]}</span>;
export const Prio = ({ p }: { p: Priorite }) => <span className={`prio p-${p}`}>{PRIORITE_LABEL[p]}</span>;

/** The signature element: the parcel's one-way route through its five stops. */
export function Trajet({ statut, compact }: { statut: Statut; compact?: boolean }) {
  const at = STATUTS.indexOf(statut);
  return (
    <ol className={`trajet${compact ? " compact" : ""}`} style={{ "--p": at / (STATUTS.length - 1) } as React.CSSProperties}
      aria-label={`Étape ${at + 1} sur 5 : ${STATUT_LABEL[statut]}`}>
      {STATUTS.map((s, i) => (
        <li key={s} className={i < at ? "done" : i === at ? "now" : ""} title={STATUT_HINT[s]}>
          <i />{!compact && <span>{STATUT_LABEL[s]}</span>}
        </li>
      ))}
    </ol>
  );
}

export function Timeline({ etapes }: { etapes: Etape[] }) {
  return (
    <ol className="timeline">
      {[...etapes].reverse().map((e, i) => (
        <li key={i} className={i === 0 ? "now" : ""}>
          <strong>{STATUT_LABEL[e.statut]}</strong>
          <time>{fmtDate(e.date_changement, true)}</time>
          <p>{e.commentaire || STATUT_HINT[e.statut]}</p>
        </li>
      ))}
    </ol>
  );
}

export function Modal({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => { if (!ref.current?.open) ref.current?.showModal(); }, []);
  return (
    <dialog ref={ref} onClose={onClose} onClick={(e) => e.target === ref.current && onClose()}>
      <div className="modal-body">
        <header><h2>{title}</h2><button type="button" className="icon-btn" onClick={onClose} aria-label="Fermer">✕</button></header>
        {children}
      </div>
    </dialog>
  );
}

export function Field({ label, hint, children }: { label: string; hint?: string; children: ReactNode }) {
  return <label className="field"><span>{label}</span>{children}{hint && <small>{hint}</small>}</label>;
}

export const Empty = ({ title, children }: { title: string; children?: ReactNode }) => (
  <div className="empty"><svg viewBox="0 0 48 48" width="44" aria-hidden><path d="M6 15l18-9 18 9v18l-18 9-18-9zM6 15l18 9 18-9M24 24v18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinejoin="round" /></svg><h3>{title}</h3>{children}</div>
);
export const Skeleton = ({ rows = 4 }: { rows?: number }) => (
  <div aria-busy="true">{Array.from({ length: rows }, (_, i) => <div key={i} className="skeleton" />)}</div>
);
export const ErrorBox = ({ message, retry }: { message: string; retry?: () => void }) => (
  <div className="alert" role="alert">{message}{retry && <button className="btn ghost sm" onClick={retry}>Réessayer</button>}</div>
);

export function Pager({ page, pages, total, onPage }: { page: number; pages: number; total: number; onPage: (p: number) => void }) {
  if (pages <= 1) return <p className="pager muted">{total} résultat{total > 1 ? "s" : ""}</p>;
  return (
    <div className="pager">
      <span className="muted">{total} résultats · page {page}/{pages}</span>
      <button className="btn ghost sm" disabled={page <= 1} onClick={() => onPage(page - 1)}>← Précédent</button>
      <button className="btn ghost sm" disabled={page >= pages} onClick={() => onPage(page + 1)}>Suivant →</button>
    </div>
  );
}

type Toast = { id: number; text: string; bad?: boolean };
const ToastCtx = createContext<(text: string, bad?: boolean) => void>(() => {});
export const useToast = () => useContext(ToastCtx);

export function Toasts({ children }: { children: ReactNode }) {
  const [list, setList] = useState<Toast[]>([]);
  const push = useCallback((text: string, bad?: boolean) => {
    const id = Date.now() + Math.random();
    setList((l) => [...l, { id, text, bad }]);
    setTimeout(() => setList((l) => l.filter((t) => t.id !== id)), bad ? 7000 : 3500);
  }, []);
  return (
    <ToastCtx.Provider value={push}>
      {children}
      <div className="toasts" role="status" aria-live="polite">
        {list.map((t) => <div key={t.id} className={`toast${t.bad ? " bad" : ""}`}>{t.text}</div>)}
      </div>
    </ToastCtx.Provider>
  );
}

/** Runs a mutation, shows the outcome, returns true on success. */
export function useAction() {
  const toast = useToast();
  const [busy, setBusy] = useState(false);
  const run = async (fn: () => Promise<unknown>, ok: string) => {
    setBusy(true);
    try { await fn(); toast(ok); return true; }
    catch (e) { toast((e as Error).message, true); return false; }
    finally { setBusy(false); }
  };
  return { busy, run };
}
