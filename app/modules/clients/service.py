from abc import ABC, abstractmethod

from app.core.pagination import PageParams
from app.modules.clients.models import ClientExpediteur
from app.modules.clients.schemas import ClientCreate, ClientUpdate


class ClientExpediteurService(ABC):
    @abstractmethod
    def create(self, data: ClientCreate) -> ClientExpediteur: ...

    @abstractmethod
    def get(self, entity_id: int) -> ClientExpediteur: ...

    @abstractmethod
    def list(self, params: PageParams, search: str | None) -> tuple[list[ClientExpediteur], int]: ...

    @abstractmethod
    def update(self, entity_id: int, data: ClientUpdate) -> ClientExpediteur: ...

    @abstractmethod
    def delete(self, entity_id: int) -> None: ...
