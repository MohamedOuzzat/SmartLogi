"use client";
import { Crud, PERSON } from "@/components/crud";

export default function Page() {
  return <Crud title="Clients expéditeurs" noun="Nouveau client" path="clients" inputs={PERSON}
    columns={[["Nom", (p) => <b>{p.prenom} {p.nom}</b>], ["Contact", (p) => <>{p.email}<small>{p.telephone}</small></>], ["Adresse", (p) => p.adresse]]} />;
}
