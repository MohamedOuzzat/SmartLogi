from sqlalchemy.orm import Session

from app.core.database import transaction
from app.core.logging import logger
from app.core.pagination import PageParams, paginate
from app.modules.clients.service import ClientExpediteurService
from app.modules.colis import storage
from app.modules.colis.enums import ASSIGNABLE_STATUTS, NEXT_STATUT, StatutColis
from app.modules.colis.exceptions import (
    ColisNotFound,
    ColisNotModifiable,
    InvalidTransition,
    LivreurNotAssigned,
    LivreurOutOfZone,
    LivreurRequired,
    ProofMissing,
    ProofNotAllowed,
)
from app.modules.colis.models import Colis
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import ColisCreate, ColisUpdate
from app.modules.colis.service import ColisService, ColisUsageService
from app.modules.colis.tracking import generate_numero_suivi
from app.modules.destinataires.service import DestinataireService
from app.modules.livreurs.service import LivreurService
from app.modules.zones.service import ZoneService

FIELDS_ONLY_WHEN_CREE = {"description", "poids", "ville_destination", "destinataire_id", "zone_id"}


class ColisServiceImpl(ColisService):
    def __init__(self, db: Session, repo: ColisRepository,
                 zone_service: ZoneService, livreur_service: LivreurService,
                 client_service: ClientExpediteurService,
                 destinataire_service: DestinataireService):
        self.db = db
        self.repo = repo
        # Other modules are reached through their SERVICES (abstract types), never their repos.
        self.zones = zone_service
        self.livreurs = livreur_service
        self.clients = client_service
        self.destinataires = destinataire_service

    # ---------- read ----------
    def get(self, colis_id: int) -> Colis:
        colis = self.repo.get(colis_id)
        if colis is None:
            raise ColisNotFound(colis_id)
        return colis

    def _get_locked(self, colis_id: int) -> Colis:
        colis = self.repo.get_for_update(colis_id)
        if colis is None:
            raise ColisNotFound(colis_id)
        return colis

    def get_by_numero(self, numero_suivi: str) -> Colis:
        colis = self.repo.get_by_numero(numero_suivi)
        if colis is None:
            raise ColisNotFound(numero_suivi)
        return colis

    def search(self, params: PageParams, **filters):
        stmt = self.repo.search_query(**filters)
        return paginate(self.db, stmt, params, {
            "date_creation": Colis.date_creation,
            "priorite": Colis.priorite,
            "statut": Colis.statut,
            "poids": Colis.poids,
            "ville": Colis.ville_destination,
        })

    # ---------- create ----------
    def create(self, client_id: int, data: ColisCreate) -> Colis:
        self.clients.get(client_id)               # 404 if missing
        self.destinataires.get(data.destinataire_id)
        self.zones.get(data.zone_id)
        with transaction(self.db):
            colis = self.repo.add(Colis(**data.model_dump(), client_expediteur_id=client_id,
                                        statut=StatutColis.CREE, livreur_id=None))
            colis.numero_suivi = generate_numero_suivi(colis.id)   # id exists after flush
            self.repo.add_historique(colis.id, StatutColis.CREE, "Parcel created")
        logger.info("Parcel %s created (client=%s, zone=%s)", colis.numero_suivi, client_id,
                    data.zone_id)
        return colis

    # ---------- update / delete ----------
    def update(self, colis_id: int, data: ColisUpdate) -> Colis:
        changes = data.model_dump(exclude_unset=True)
        with transaction(self.db):
            colis = self._get_locked(colis_id)
            if colis.statut == StatutColis.LIVRE:
                raise ColisNotModifiable("A delivered parcel cannot be modified")
            if FIELDS_ONLY_WHEN_CREE & changes.keys() and colis.statut != StatutColis.CREE:
                raise ColisNotModifiable(
                    "description, poids, ville, destinataire and zone can only change at CREE")
            if "destinataire_id" in changes:
                self.destinataires.get(changes["destinataire_id"])
            zone_changed = "zone_id" in changes and changes["zone_id"] != colis.zone_id
            if zone_changed:
                self.zones.get(changes["zone_id"])
            for field, value in changes.items():
                setattr(colis, field, value)
            if zone_changed and colis.livreur_id is not None:
                self._unassign(colis, reason="zone changed")
        return colis

    def delete(self, colis_id: int) -> None:
        with transaction(self.db):
            colis = self._get_locked(colis_id)
            if colis.statut != StatutColis.CREE:
                raise ColisNotModifiable("Only a parcel at CREE can be deleted")
            path = colis.chemin_preuve_livraison
            self.repo.delete(colis)   # history is deleted by cascade
        logger.info("Parcel %s deleted", colis_id)
        storage.delete_file(path)

    # ---------- assignment ----------
    def assign(self, colis_id: int, livreur_id: int) -> Colis:
        with transaction(self.db):
            colis = self._get_locked(colis_id)
            if colis.statut not in ASSIGNABLE_STATUTS:
                raise ColisNotModifiable(f"Cannot assign a parcel at status {colis.statut.value}")
            livreur = self.livreurs.get(livreur_id)
            if livreur.zone_id != colis.zone_id:
                raise LivreurOutOfZone(livreur_id, colis.zone_id)
            colis.livreur_id = livreur_id
            self.repo.add_historique(colis.id, colis.statut, f"Assigned to driver {livreur_id}")
        logger.info("Parcel %s assigned to driver %s", colis.id, livreur_id)
        return colis

    def unassign(self, colis_id: int) -> Colis:
        with transaction(self.db):
            colis = self._get_locked(colis_id)
            if colis.statut not in ASSIGNABLE_STATUTS:
                raise ColisNotModifiable(f"Cannot unassign a parcel at status {colis.statut.value}")
            if colis.livreur_id is None:
                raise ColisNotModifiable("This parcel has no driver")
            self._unassign(colis, reason="manual")
        logger.info("Parcel %s unassigned", colis.id)
        return colis

    def _unassign(self, colis: Colis, reason: str) -> None:
        old = colis.livreur_id
        colis.livreur_id = None
        self.repo.add_historique(colis.id, colis.statut,
                                 f"Assignment of driver {old} cancelled ({reason})")

    # ---------- lifecycle ----------
    def advance_status(self, colis_id: int, livreur_id: int, commentaire: str | None) -> Colis:
        with transaction(self.db):
            colis = self._get_locked(colis_id)
            next_statut = NEXT_STATUT.get(colis.statut)
            if next_statut is None:                       # already LIVRE
                raise InvalidTransition(colis.statut)
            if colis.livreur_id is None:
                raise LivreurRequired()
            if colis.livreur_id != livreur_id:
                raise LivreurNotAssigned(livreur_id, colis.id)
            if next_statut == StatutColis.LIVRE and not colis.chemin_preuve_livraison:
                raise ProofMissing()
            previous = colis.statut
            colis.statut = next_statut
            self.repo.add_historique(colis.id, next_statut, commentaire)
        logger.info("Parcel %s status %s -> %s (driver %s)", colis.id, previous.value,
                    next_statut.value, livreur_id)
        return colis

    def upload_proof(self, colis_id: int, livreur_id: int, content: bytes) -> Colis:
        colis = self.get(colis_id)
        if colis.livreur_id != livreur_id:
            raise LivreurNotAssigned(livreur_id, colis.id)
        if colis.statut != StatutColis.EN_TRANSIT:
            raise ProofNotAllowed()
        new_path = storage.save_proof(colis.id, content)   # validates type + size
        old_path = colis.chemin_preuve_livraison
        try:
            with transaction(self.db):
                colis.chemin_preuve_livraison = new_path
        except Exception:
            storage.delete_file(new_path)   # DB failed: do not leave an orphan file
            raise
        storage.delete_file(old_path)       # new proof replaces the old one
        return colis


class ColisUsageServiceImpl(ColisUsageService):
    def __init__(self, repo: ColisRepository):
        self.repo = repo

    def exists_for_zone(self, zone_id: int) -> bool:
        return self.repo.exists_where(Colis.zone_id == zone_id)

    def exists_for_livreur(self, livreur_id: int) -> bool:
        return self.repo.exists_where(Colis.livreur_id == livreur_id)

    def exists_for_client(self, client_id: int) -> bool:
        return self.repo.exists_where(Colis.client_expediteur_id == client_id)

    def exists_for_destinataire(self, destinataire_id: int) -> bool:
        return self.repo.exists_where(Colis.destinataire_id == destinataire_id)

    def has_undelivered_for_livreur(self, livreur_id: int) -> bool:
        return self.repo.exists_where(Colis.livreur_id == livreur_id,
                                      Colis.statut != StatutColis.LIVRE)
