import jwt
from fastapi import Depends, Path
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import AuthenticationException, ForbiddenException
from app.core.security import decode_token
from app.modules.utilisateur.models import RoleUtilisateur, Utilisateur

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


def current_user(token: str | None = Depends(oauth2_scheme),
                 db: Session = Depends(get_db)) -> Utilisateur:
    if not token:
        raise AuthenticationException("Authentification requise")
    try:
        user_id = int(decode_token(token)["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise AuthenticationException("Jeton invalide ou expiré")
    user = db.get(Utilisateur, user_id)      # relu en base à chaque requête
    if user is None:
        raise AuthenticationException("Compte introuvable")
    return user


def require_roles(*roles: RoleUtilisateur | str):
    wanted = {RoleUtilisateur(r) for r in roles}
    def checker(user: Utilisateur = Depends(current_user)) -> Utilisateur:
        if user.role not in wanted:
            raise ForbiddenException("Rôle non autorisé")
        return user
    return checker


get_gestionnaire = require_roles("GESTIONNAIRE")
get_gestionnaire_ou_client = require_roles("GESTIONNAIRE", "CLIENT")


def get_livreur_proprietaire(livreur_id: int = Path(...),
                             user: Utilisateur = Depends(current_user)) -> Utilisateur:
    if user.role != RoleUtilisateur.LIVREUR:
        raise ForbiddenException("Réservé aux livreurs")
    if user.id_livreur != livreur_id:
        raise ForbiddenException("Ce n'est pas votre fiche")
    return user


def get_client_proprietaire(client_id: int = Path(...),
                            user: Utilisateur = Depends(current_user)) -> Utilisateur:
    if user.role != RoleUtilisateur.CLIENT:
        raise ForbiddenException("Réservé aux clients")
    if user.id_client_expediteur != client_id:
        raise ForbiddenException("Ce n'est pas votre fiche")
    return user

def own_client_or_manager(client_id: int = Path(...),
                          user: Utilisateur = Depends(current_user)) -> Utilisateur:
    if user.role == RoleUtilisateur.GESTIONNAIRE:
        return user
    if user.role == RoleUtilisateur.CLIENT and user.id_client_expediteur == client_id:
        return user
    raise ForbiddenException("Ce n'est pas votre fiche")


def own_livreur_or_manager(livreur_id: int = Path(...),
                           user: Utilisateur = Depends(current_user)) -> Utilisateur:
    if user.role == RoleUtilisateur.GESTIONNAIRE:
        return user
    if user.role == RoleUtilisateur.LIVREUR and user.id_livreur == livreur_id:
        return user
    raise ForbiddenException("Ce n'est pas votre fiche")
