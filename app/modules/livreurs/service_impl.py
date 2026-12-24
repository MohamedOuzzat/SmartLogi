from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.database import transaction
from app.core.pagination import PageParams, paginate
from app.modules.colis.service import ColisUsageService
from app.modules.livreurs.exceptions import (
    LivreurHasAccount, LivreurHasActiveParcels, LivreurInUse, LivreurNotFound)
from app.modules.livreurs.mapper import LivreurMapper
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import LivreurCreate, LivreurUpdate
from app.modules.livreurs.service import LivreurService
from app.modules.zones.service import ZoneService


class LivreurServiceImpl(LivreurService):
    def __init__(self, db: Session, repo: LivreurRepository,
                 zone_service: ZoneService, colis_usage: ColisUsageService):
        self.db = db
        self.repo = repo
        self.zones = zone_service
        self.colis_usage = colis_usage

    def create(self, data: LivreurCreate) -> Livreur:
        self.zones.get(data.zone_id)  # 404 if the zone does not exist
        with transaction(self.db):
            livreur = self.repo.add(LivreurMapper.to_entity(data))
        return livreur

    def get(self, entity_id: int) -> Livreur:
        livreur = self.repo.get(entity_id)
        if livreur is None:
            raise LivreurNotFound(entity_id)
        return livreur

    def list(self, params: PageParams, search: str | None):
        stmt = self.repo.list_query()
        if search:
            like = f"%{search}%"
            stmt = stmt.where(or_(Livreur.nom.ilike(like), Livreur.prenom.ilike(like),
                                  Livreur.telephone.ilike(like), Livreur.vehicule.ilike(like)))
        return paginate(self.db, stmt, params, {"nom": Livreur.nom, "prenom": Livreur.prenom,
                                                "zone_id": Livreur.zone_id})

    def update(self, entity_id: int, data: LivreurUpdate) -> Livreur:
        livreur = self.get(entity_id)
        if data.zone_id is not None and data.zone_id != livreur.zone_id:
            self.zones.get(data.zone_id)
            if self.colis_usage.has_undelivered_for_livreur(livreur.id):
                raise LivreurHasActiveParcels(livreur.id)
        with transaction(self.db):
            LivreurMapper.update_entity(livreur, data)
        return livreur

    def delete(self, entity_id: int) -> None:
        livreur = self.get(entity_id)
        if livreur.compte is not None:
            raise LivreurHasAccount(livreur.id)
        if self.colis_usage.exists_for_livreur(livreur.id):
            raise LivreurInUse(livreur.id)
        with transaction(self.db):
            self.repo.delete(livreur)
