from sqlalchemy import exists, or_, select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis
from app.modules.historique.models import HistoriqueLivraison


class ColisRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, colis_id: int) -> Colis | None:
        return self.db.get(Colis, colis_id)

    def get_for_update(self, colis_id: int) -> Colis | None:
        # Row lock: two requests cannot change the same parcel at the same time.
        return self.db.scalar(select(Colis).where(Colis.id == colis_id).with_for_update())

    def get_by_numero(self, numero_suivi: str) -> Colis | None:
        return self.db.scalar(select(Colis).where(Colis.numero_suivi == numero_suivi))

    def add(self, colis: Colis) -> Colis:
        self.db.add(colis)
        self.db.flush()
        return colis

    def add_historique(self, colis_id: int, statut, commentaire: str | None) -> None:
        self.db.add(HistoriqueLivraison(colis_id=colis_id, statut=statut, commentaire=commentaire))

    def delete(self, colis: Colis) -> None:
        self.db.delete(colis)  # cascade removes its historique

    def search_query(self, *, statut=None, zone_id=None, ville=None, priorite=None,
                     livreur_id=None, client_id=None, keyword=None):
        stmt = select(Colis)
        if statut:
            stmt = stmt.where(Colis.statut == statut)
        if zone_id is not None:
            stmt = stmt.where(Colis.zone_id == zone_id)
        if ville:
            stmt = stmt.where(Colis.ville_destination.ilike(f"%{ville}%"))
        if priorite:
            stmt = stmt.where(Colis.priorite == priorite)
        if livreur_id is not None:
            stmt = stmt.where(Colis.livreur_id == livreur_id)
        if client_id is not None:
            stmt = stmt.where(Colis.client_expediteur_id == client_id)
        if keyword:
            like = f"%{keyword}%"
            stmt = stmt.where(or_(Colis.numero_suivi.ilike(like),
                                  Colis.description.ilike(like),
                                  Colis.ville_destination.ilike(like)))
        return stmt

    def exists_where(self, *conditions) -> bool:
        return bool(self.db.scalar(select(exists().where(*conditions))))
