from app.modules.clients.models import ClientExpediteur
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate


class ClientMapper:
    @staticmethod
    def to_entity(data: ClientCreate) -> ClientExpediteur:
        return ClientExpediteur(**data.model_dump())

    @staticmethod
    def update_entity(entity: ClientExpediteur, data: ClientUpdate) -> ClientExpediteur:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(entity, field, value)
        return entity

    @staticmethod
    def to_response(entity: ClientExpediteur) -> ClientResponse:
        return ClientResponse.model_validate(entity)
