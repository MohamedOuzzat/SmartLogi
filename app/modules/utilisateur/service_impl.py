from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import transaction
from app.core.pagination import PageParams, paginate
from app.core.security import hash_password
from app.modules.colis.service import ColisUsageService
from app.modules.utilisateur.exceptions import (
    EmailDejaUtilise, FicheDejaLiee, FicheNotFound, LivreurAvecColisNonLivres,
    SuppressionDeSoiMeme, UtilisateurNotFound)
from app.modules.utilisateur.models import RoleUtilisateur, Utilisateur
from app.modules.utilisateur.repository import UtilisateurRepository
from app.modules.utilisateur.schemas import UtilisateurCreate


class UtilisateurServiceImpl:
    def __init__(self, db: Session, repo: UtilisateurRepository, colis_usage: ColisUsageService):
        self.db = db
        self.repo = repo
        self.colis_usage = colis_usage

    def create(self, data: UtilisateurCreate) -> Utilisateur:
        if self.repo.get_by_email(data.email) is not None:
            raise EmailDejaUtilise(data.email)
        if data.role == RoleUtilisateur.LIVREUR:
            if self.repo.get_livreur(data.id_livreur) is None:
                raise FicheNotFound("livreur", data.id_livreur)
            if self.repo.exists_for_livreur(data.id_livreur):
                raise FicheDejaLiee("livreur", data.id_livreur)
        elif data.role == RoleUtilisateur.CLIENT:
            if self.repo.get_client(data.id_client_expediteur) is None:
                raise FicheNotFound("client", data.id_client_expediteur)
            if self.repo.exists_for_client(data.id_client_expediteur):
                raise FicheDejaLiee("client", data.id_client_expediteur)
        user = Utilisateur(email=data.email, mot_de_passe_hash=hash_password(data.mot_de_passe),
                           role=data.role, id_livreur=data.id_livreur,
                           id_client_expediteur=data.id_client_expediteur)
        try:
            with transaction(self.db):
                self.repo.add(user)
        except IntegrityError:  # course : même email / même fiche créés en parallèle
            raise EmailDejaUtilise(data.email)
        return user

    def get(self, user_id: int) -> Utilisateur:
        user = self.repo.get(user_id)
        if user is None:
            raise UtilisateurNotFound(user_id)
        return user

    def list(self, params: PageParams, role: RoleUtilisateur | None):
        return paginate(self.db, self.repo.list_query(role), params,
                        {"email": Utilisateur.email, "role": Utilisateur.role,
                         "date_creation": Utilisateur.date_creation})

    def delete(self, user_id: int, current_user_id: int) -> None:
        if user_id == current_user_id:
            raise SuppressionDeSoiMeme()
        user = self.get(user_id)
        if (user.role == RoleUtilisateur.LIVREUR
                and self.colis_usage.has_undelivered_for_livreur(user.id_livreur)):
            raise LivreurAvecColisNonLivres(user.id_livreur)
        with transaction(self.db):
            self.repo.delete(user)
