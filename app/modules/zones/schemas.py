from pydantic import BaseModel, ConfigDict, Field

from app.core.schemas import PatchModel


class ZoneCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    code_postal: str = Field(pattern=r"^\d{5}$")


class ZoneUpdate(PatchModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    code_postal: str | None = Field(default=None, pattern=r"^\d{5}$")


class ZoneResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    code_postal: str
