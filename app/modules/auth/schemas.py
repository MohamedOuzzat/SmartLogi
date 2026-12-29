from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator

from app.modules.clients.schemas import ClientCreate

from app.modules.utilisateur.models import RoleUtilisateur


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UtilisateurResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: RoleUtilisateur
    id_livreur: int | None
    id_client_expediteur: int | None
    date_creation: datetime


class RegisterRequest(ClientCreate):
    """Public sign-up: always a CLIENT account. No role field on purpose."""
    mot_de_passe: str

    @field_validator("email")
    @classmethod
    def _lower(cls, v: str) -> str:
        return v.strip().lower()

    @field_validator("mot_de_passe")
    @classmethod
    def _password(cls, v: str) -> str:
        if len(v) < 8 or len(v.encode("utf-8")) > 72:
            raise ValueError("8 caractères minimum et 72 octets maximum")
        return v
