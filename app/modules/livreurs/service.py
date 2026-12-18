from abc import ABC, abstractmethod

from app.core.pagination import PageParams
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import LivreurCreate, LivreurUpdate


class LivreurService(ABC):
    @abstractmethod
    def create(self, data: LivreurCreate) -> Livreur: ...

    @abstractmethod
    def get(self, entity_id: int) -> Livreur: ...

    @abstractmethod
    def list(self, params: PageParams, search: str | None) -> tuple[list[Livreur], int]: ...

    @abstractmethod
    def update(self, entity_id: int, data: LivreurUpdate) -> Livreur: ...

    @abstractmethod
    def delete(self, entity_id: int) -> None: ...
