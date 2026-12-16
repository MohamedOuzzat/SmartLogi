from abc import ABC, abstractmethod

from app.core.pagination import PageParams
from app.modules.colis.models import Colis
from app.modules.colis.schemas import ColisCreate, ColisUpdate


class ColisUsageService(ABC):
    """Small read-only contract used by zones, livreurs, clients and destinataires
    to check their business rules. It depends on nothing else, so there is no
    circular dependency (ColisService -> LivreurService -> ColisUsageService)."""

    @abstractmethod
    def exists_for_zone(self, zone_id: int) -> bool: ...

    @abstractmethod
    def exists_for_livreur(self, livreur_id: int) -> bool: ...

    @abstractmethod
    def exists_for_client(self, client_id: int) -> bool: ...

    @abstractmethod
    def exists_for_destinataire(self, destinataire_id: int) -> bool: ...

    @abstractmethod
    def has_undelivered_for_livreur(self, livreur_id: int) -> bool: ...


class ColisService(ABC):
    @abstractmethod
    def create(self, client_id: int, data: ColisCreate) -> Colis: ...

    @abstractmethod
    def get(self, colis_id: int) -> Colis: ...

    @abstractmethod
    def get_by_numero(self, numero_suivi: str) -> Colis: ...

    @abstractmethod
    def search(self, params: PageParams, **filters) -> tuple[list[Colis], int]: ...

    @abstractmethod
    def update(self, colis_id: int, data: ColisUpdate) -> Colis: ...

    @abstractmethod
    def delete(self, colis_id: int) -> None: ...

    @abstractmethod
    def assign(self, colis_id: int, livreur_id: int) -> Colis: ...

    @abstractmethod
    def unassign(self, colis_id: int) -> Colis: ...

    @abstractmethod
    def advance_status(self, colis_id: int, livreur_id: int, commentaire: str | None) -> Colis: ...

    @abstractmethod
    def upload_proof(self, colis_id: int, livreur_id: int, content: bytes) -> Colis: ...
