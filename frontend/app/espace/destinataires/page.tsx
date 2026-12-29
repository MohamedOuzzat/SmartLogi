"use client";
import { Crud, PERSON } from "@/components/crud";

export default function Page() {
  return <Crud title="Destinataires" noun="Nouveau destinataire" path="destinataires" inputs={PERSON}
    columns={[["Nom", (p) => <b>{p.prenom} {p.nom}</b>], ["Contact", (p) => <>{p.email}<small>{p.telephone}</small></>], ["Adresse", (p) => p.adresse]]} />;
}
