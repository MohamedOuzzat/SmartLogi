from pydantic import BaseModel, Field, field_validator, model_validator

from app.modules.auth.schemas import UtilisateurResponse
from app.modules.utilisateur.models import RoleUtilisateur

__all__ = ["UtilisateurCreate", "UtilisateurResponse"]


class UtilisateurCreate(BaseModel):
    email: str = Field(min_length=5, max_length=255, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    mot_de_passe: str = Field(min_length=8)
    role: RoleUtilisateur
    id_livreur: int | None = None
    id_client_expediteur: int | None = None

    @field_validator("email")
    @classmethod
    def _lower(cls, v: str) -> str:
        return v.strip().lower()

    @field_validator("mot_de_passe")
    @classmethod
    def _max_bytes(cls, v: str) -> str:
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Le mot de passe ne doit pas dépasser 72 octets")
        return v

    @model_validator(mode="after")
    def _check_role(self):
        r = self.role
        if r == RoleUtilisateur.LIVREUR and (self.id_livreur is None or self.id_client_expediteur is not None):
            raise ValueError("Un compte LIVREUR exige id_livreur (et pas id_client_expediteur)")
        if r == RoleUtilisateur.CLIENT and (self.id_client_expediteur is None or self.id_livreur is not None):
            raise ValueError("Un compte CLIENT exige id_client_expediteur (et pas id_livreur)")
        if r == RoleUtilisateur.GESTIONNAIRE and (self.id_livreur is not None
                                                  or self.id_client_expediteur is not None):
            raise ValueError("Un compte GESTIONNAIRE ne doit référencer aucune fiche")
        return self
