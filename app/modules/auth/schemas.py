from datetime import datetime

from pydantic import BaseModel, ConfigDict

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
