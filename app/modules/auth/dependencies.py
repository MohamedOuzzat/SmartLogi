import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_token
from app.modules.user.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    try:
        data = decode_token(token)
    except jwt.PyJWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token invalide ou expiré")
    user = db.get(User, int(data["sub"]))
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Utilisateur introuvable")
    return user

def require_roles(*roles: str):
    def checker(user: User = Depends(current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Rôle non autorisé")
        return user
    return checker

def own_client_or_manager(client_id: int, user: User = Depends(current_user)) -> User:
    if user.role == "GESTIONNAIRE" or (user.role == "CLIENT" and user.client_id == client_id):
        return user
    raise HTTPException(status.HTTP_403_FORBIDDEN, "Ce n'est pas votre fiche")

def own_livreur_or_manager(livreur_id: int, user: User = Depends(current_user)) -> User:
    if user.role == "GESTIONNAIRE" or (user.role == "LIVREUR" and user.livreur_id == livreur_id):
        return user
    raise HTTPException(status.HTTP_403_FORBIDDEN, "Ce n'est pas votre fiche")