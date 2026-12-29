from pydantic import BaseModel, ConfigDict, Field

from app.core.schemas import PatchModel

PHONE = r"^(\+212|0)[5-7]\d{8}$"


class LivreurCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    telephone: str = Field(pattern=PHONE)
    vehicule: str = Field(min_length=2, max_length=50)
    zone_id: int


class LivreurUpdate(PatchModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    telephone: str | None = Field(default=None, pattern=PHONE)
    vehicule: str | None = Field(default=None, min_length=2, max_length=50)
    zone_id: int | None = None


class LivreurResponse(LivreurCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
