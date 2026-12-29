from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.core.schemas import PatchModel

from app.modules.colis.enums import PrioriteColis, StatutColis


class ColisCreate(BaseModel):
    description: str = Field(min_length=3, max_length=500)
    poids: Decimal = Field(gt=0, max_digits=10, decimal_places=2)  # kg, 2 decimals
    priorite: PrioriteColis = PrioriteColis.NORMALE
    ville_destination: str = Field(min_length=2, max_length=100)
    destinataire_id: int
    zone_id: int


class ColisUpdate(PatchModel):
    """No statut, numero_suivi, client or date_creation here: they cannot be updated."""
    model_config = ConfigDict(extra="forbid")

    description: str | None = Field(default=None, min_length=3, max_length=500)
    poids: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    ville_destination: str | None = Field(default=None, min_length=2, max_length=100)
    destinataire_id: int | None = None
    zone_id: int | None = None
    priorite: PrioriteColis | None = None


class StatutUpdate(BaseModel):
    commentaire: str | None = Field(default=None, max_length=500)


class AffectationRequest(BaseModel):
    livreur_id: int


class HistoriqueResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    statut: StatutColis
    date_changement: datetime
    commentaire: str | None


class SuiviEtape(BaseModel):
    """Public tracking: only the status and its date, no internal comment."""
    model_config = ConfigDict(from_attributes=True)

    statut: StatutColis
    date_changement: datetime


class ColisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    numero_suivi: str
    description: str
    poids: Decimal
    statut: StatutColis
    priorite: PrioriteColis
    ville_destination: str
    date_creation: datetime
    chemin_preuve_livraison: str | None
    client_expediteur_id: int
    destinataire_id: int
    zone_id: int
    livreur_id: int | None
