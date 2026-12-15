from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.modules.zones.models import Zone


class ZoneRepository:
    """Only database access. No business rules here."""

    def __init__(self, db: Session):
        self.db = db

    def get(self, zone_id: int) -> Zone | None:
        return self.db.get(Zone, zone_id)

    def get_by_code_postal(self, code_postal: str) -> Zone | None:
        return self.db.scalar(select(Zone).where(Zone.code_postal == code_postal))

    def list_query(self):
        return select(Zone)

    def add(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.flush()  # gets the id, but does NOT commit
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)

    def has_livreurs(self, zone_id: int) -> bool:
        from app.modules.livreurs.models import Livreur
        return bool(self.db.scalar(select(exists().where(Livreur.zone_id == zone_id))))
