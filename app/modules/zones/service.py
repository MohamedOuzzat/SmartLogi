from abc import ABC, abstractmethod

from app.core.pagination import PageParams
from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate


class ZoneService(ABC):
    """Contract. Routers and other modules depend on THIS, not on the implementation."""

    @abstractmethod
    def create(self, data: ZoneCreate) -> Zone: ...

    @abstractmethod
    def get(self, zone_id: int) -> Zone: ...

    @abstractmethod
    def list(self, params: PageParams, search: str | None) -> tuple[list[Zone], int]: ...

    @abstractmethod
    def update(self, zone_id: int, data: ZoneUpdate) -> Zone: ...

    @abstractmethod
    def delete(self, zone_id: int) -> None: ...
