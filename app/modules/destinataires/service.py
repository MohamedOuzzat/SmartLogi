from abc import ABC, abstractmethod

from app.core.pagination import PageParams
from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireUpdate


class DestinataireService(ABC):
    @abstractmethod
    def create(self, data: DestinataireCreate) -> Destinataire: ...

    @abstractmethod
    def get(self, entity_id: int) -> Destinataire: ...

    @abstractmethod
    def list(self, params: PageParams, search: str | None) -> tuple[list[Destinataire], int]: ...

    @abstractmethod
    def update(self, entity_id: int, data: DestinataireUpdate) -> Destinataire: ...

    @abstractmethod
    def delete(self, entity_id: int) -> None: ...
