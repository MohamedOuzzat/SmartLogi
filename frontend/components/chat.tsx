"use client";
import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";

type Msg = { from: "me" | "bot"; text: string; bad?: boolean };
const SUGGESTIONS = ["Que veut dire EN_STOCK ?", "Comment suivre mon colis ?", "Mon colis est en retard"];

/** Renders **bold** without ever injecting HTML. */
const rich = (t: string) => t.split(/\*\*(.+?)\*\*/g).map((s, i) => (i % 2 ? <b key={i}>{s}</b> : s));

export function Chat() {
  const [open, setOpen] = useState(false);
  const [msgs, setMsgs] = useState<Msg[]>([{ from: "bot", text: "Bonjour ! Je peux vous expliquer un statut ou vous dire où en est un colis." }]);
  const [q, setQ] = useState("");
  const [numero, setNumero] = useState("");
  const [busy, setBusy] = useState(false);
  const end = useRef<HTMLDivElement>(null);
  useEffect(() => { end.current?.scrollIntoView({ block: "nearest" }); }, [msgs, busy, open]);
  useEffect(() => {
    const onAsk = (e: Event) => { setNumero((e as CustomEvent<string>).detail ?? ""); setOpen(true); };
    window.addEventListener("sdms:ask", onAsk);
    return () => window.removeEventListener("sdms:ask", onAsk);
  }, []);

  async function send(text: string) {
    const question = text.trim();
    if (!question || busy) return;
    setMsgs((m) => [...m, { from: "me", text: question }]);
    setQ(""); setBusy(true);
    try {
      const r = await api<{ reponse: string }>("chatbot/messages", "POST", { question, numero_suivi: numero.trim() || null });
      setMsgs((m) => [...m, { from: "bot", text: r.reponse }]);
    } catch (e) {
      setMsgs((m) => [...m, { from: "bot", text: (e as Error).message, bad: true }]);
    } finally { setBusy(false); }
  }

  return (
    <>
      {open && (
        <section className="chat" aria-label="Assistant SmartLogi" onKeyDown={(e) => e.key === "Escape" && setOpen(false)}>
          <header>
            <div><strong>Assistant SmartLogi</strong><small>Aucune donnée personnelle n&apos;est transmise</small></div>
            <button className="icon-btn" onClick={() => setOpen(false)} aria-label="Fermer">✕</button>
          </header>
          <div className="chat-log" aria-live="polite">
            {msgs.map((m, i) => <p key={i} className={`bubble ${m.from}${m.bad ? " bad" : ""}`}>{rich(m.text)}</p>)}
            {busy && <p className="bubble bot typing"><i /><i /><i /></p>}
            {msgs.length === 1 && <div className="chips">{SUGGESTIONS.map((s) => <button key={s} onClick={() => send(s)}>{s}</button>)}</div>}
            <div ref={end} />
          </div>
          <form onSubmit={(e) => { e.preventDefault(); send(q); }}>
            <input className="mono" value={numero} onChange={(e) => setNumero(e.target.value)} placeholder="N° de suivi (facultatif)" aria-label="Numéro de suivi" />
            <div>
              <input autoFocus value={q} onChange={(e) => setQ(e.target.value)} maxLength={500} placeholder="Votre question…" aria-label="Votre question" />
              <button className="btn" disabled={busy || !q.trim()}>Envoyer</button>
            </div>
          </form>
        </section>
      )}
      <button className="chat-fab" onClick={() => setOpen(!open)} aria-expanded={open}>{open ? "Fermer" : "Besoin d'aide ?"}</button>
    </>
  );
}
