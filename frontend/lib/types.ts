export type Statut = "CREE" | "COLLECTE" | "EN_STOCK" | "EN_TRANSIT" | "LIVRE";
export type Priorite = "BASSE" | "NORMALE" | "HAUTE";
export type Role = "GESTIONNAIRE" | "LIVREUR" | "CLIENT";

export const STATUTS: Statut[] = ["CREE", "COLLECTE", "EN_STOCK", "EN_TRANSIT", "LIVRE"];
export const STATUT_LABEL: Record<Statut, string> = {
  CREE: "Créé", COLLECTE: "Collecté", EN_STOCK: "En stock", EN_TRANSIT: "En transit", LIVRE: "Livré",
};
export const STATUT_HINT: Record<Statut, string> = {
  CREE: "Enregistré, en attente de collecte",
  COLLECTE: "Récupéré chez l'expéditeur",
  EN_STOCK: "À l'entrepôt",
  EN_TRANSIT: "En route vers le destinataire",
  LIVRE: "Remis au destinataire",
};
export const PRIORITE_LABEL: Record<Priorite, string> = { BASSE: "Basse", NORMALE: "Normale", HAUTE: "Haute" };

export interface Page<T> { items: T[]; total: number; page: number; size: number; pages: number }
export interface Me { id: number; email: string; role: Role; id_livreur: number | null; id_client_expediteur: number | null; date_creation: string }
export interface Zone { id: number; nom: string; code_postal: string }
export interface Personne { id: number; nom: string; prenom: string; telephone: string; email: string; adresse: string }
export interface Livreur { id: number; nom: string; prenom: string; telephone: string; vehicule: string; zone_id: number }
export interface Colis {
  id: number; numero_suivi: string; description: string; poids: string; statut: Statut; priorite: Priorite;
  ville_destination: string; date_creation: string; chemin_preuve_livraison: string | null;
  client_expediteur_id: number; destinataire_id: number; zone_id: number; livreur_id: number | null;
}
export interface Etape { statut: Statut; date_changement: string; commentaire?: string | null }
