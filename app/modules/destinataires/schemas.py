from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core.schemas import PatchModel

PHONE = r"^(\+212|0)[5-7]\d{8}$"


class DestinataireCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    email: EmailStr
    telephone: str = Field(pattern=PHONE)
    adresse: str = Field(min_length=3, max_length=255)


class DestinataireUpdate(PatchModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    telephone: str | None = Field(default=None, pattern=PHONE)
    adresse: str | None = Field(default=None, min_length=3, max_length=255)


class DestinataireResponse(DestinataireCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
