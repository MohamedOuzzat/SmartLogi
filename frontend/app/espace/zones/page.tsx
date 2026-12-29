"use client";
import { Crud } from "@/components/crud";

export default function Zones() {
  return <Crud title="Zones" noun="Nouvelle zone" path="zones"
    inputs={[{ name: "nom", label: "Nom", minLength: 2 }, { name: "code_postal", label: "Code postal", pattern: "[0-9]{5}", hint: "5 chiffres" }]}
    columns={[["Zone", (z) => <b>{z.nom}</b>], ["Code postal", (z) => <span className="mono">{z.code_postal}</span>]]} />;
}
