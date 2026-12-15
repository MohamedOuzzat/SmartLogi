from sqlalchemy.orm import Session

from app.core.database import transaction
from app.core.pagination import PageParams, paginate
from app.modules.colis.service import ColisUsageService
from app.modules.zones.exceptions import CodePostalAlreadyUsed, ZoneInUse, ZoneNotFound
from app.modules.zones.mapper import ZoneMapper
from app.modules.zones.models import Zone
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate
from app.modules.zones.service import ZoneService


class ZoneServiceImpl(ZoneService):
    def __init__(self, db: Session, repo: ZoneRepository, colis_usage: ColisUsageService):
        self.db = db
        self.repo = repo
        self.colis_usage = colis_usage  # another module, reached through its service

    def create(self, data: ZoneCreate) -> Zone:
        if self.repo.get_by_code_postal(data.code_postal):
            raise CodePostalAlreadyUsed(data.code_postal)
        with transaction(self.db):
            zone = self.repo.add(ZoneMapper.to_entity(data))
        return zone

    def get(self, zone_id: int) -> Zone:
        zone = self.repo.get(zone_id)
        if zone is None:
            raise ZoneNotFound(zone_id)
        return zone

    def list(self, params: PageParams, search: str | None):
        stmt = self.repo.list_query()
        if search:
            stmt = stmt.where(Zone.nom.ilike(f"%{search}%") | Zone.code_postal.ilike(f"%{search}%"))
        return paginate(self.db, stmt, params, {"nom": Zone.nom, "code_postal": Zone.code_postal})

    def update(self, zone_id: int, data: ZoneUpdate) -> Zone:
        zone = self.get(zone_id)
        if data.code_postal and data.code_postal != zone.code_postal:
            if self.repo.get_by_code_postal(data.code_postal):
                raise CodePostalAlreadyUsed(data.code_postal)
        with transaction(self.db):
            ZoneMapper.update_entity(zone, data)
        return zone

    def delete(self, zone_id: int) -> None:
        zone = self.get(zone_id)
        if self.repo.has_livreurs(zone_id) or self.colis_usage.exists_for_zone(zone_id):
            raise ZoneInUse(zone_id)
        with transaction(self.db):
            self.repo.delete(zone)
