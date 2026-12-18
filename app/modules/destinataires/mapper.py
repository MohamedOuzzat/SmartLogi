from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireResponse, DestinataireUpdate


class DestinataireMapper:
    @staticmethod
    def to_entity(data: DestinataireCreate) -> Destinataire:
        return Destinataire(**data.model_dump())

    @staticmethod
    def update_entity(entity: Destinataire, data: DestinataireUpdate) -> Destinataire:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(entity, field, value)
        return entity

    @staticmethod
    def to_response(entity: Destinataire) -> DestinataireResponse:
        return DestinataireResponse.model_validate(entity)
