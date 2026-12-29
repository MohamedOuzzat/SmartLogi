"use client";
import { Crud, PHONE } from "@/components/crud";
import { useAll } from "@/lib/api";
import type { Zone } from "@/lib/types";

export default function Livreurs() {
  const [zones] = useAll<Zone>("zones");
  return <Crud title="Livreurs" noun="Nouveau livreur" path="livreurs"
    inputs={[
      { name: "prenom", label: "Prénom", minLength: 2 }, { name: "nom", label: "Nom", minLength: 2 }, PHONE,
      { name: "vehicule", label: "Véhicule", minLength: 2 },
      { name: "zone_id", label: "Zone", numeric: true, options: zones.map((z) => [String(z.id), z.nom]) },
    ]}
    columns={[["Livreur", (l) => <b>{l.prenom} {l.nom}</b>], ["Téléphone", (l) => l.telephone], ["Véhicule", (l) => l.vehicule], ["Zone", (l) => zones.find((z) => z.id === l.zone_id)?.nom]]} />;
}
