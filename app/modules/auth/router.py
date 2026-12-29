from fastapi import APIRouter, Depends, status
from sqlalchemy import func, select
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.database import get_db, transaction
from app.core.exceptions import AuthenticationException, ConflictException
from app.core.logging import logger
from app.modules.clients.models import ClientExpediteur
from app.core.security import create_token, hash_password, verify_password
from app.modules.auth.dependencies import current_user
from app.modules.auth.schemas import RegisterRequest, TokenResponse, UtilisateurResponse
from app.modules.utilisateur.models import RoleUtilisateur, Utilisateur

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenResponse)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    email = form.username.strip().lower()
    user = db.query(Utilisateur).filter(Utilisateur.email == email).first()
    if not user or not verify_password(form.password, user.mot_de_passe_hash):
        raise AuthenticationException("Email ou mot de passe incorrect")
    return TokenResponse(access_token=create_token(user.id, user.role.value))

@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    """Creates the client sheet and its CLIENT account together.

    An email that already has a sheet or an account is refused: otherwise anyone
    could claim the parcels of a client created by the manager.
    """
    used = (db.scalar(select(Utilisateur.id).where(Utilisateur.email == data.email))
            or db.scalar(select(ClientExpediteur.id).where(func.lower(ClientExpediteur.email) == data.email)))
    if used:
        raise ConflictException("Cet email est déjà utilisé. Connectez-vous ou contactez le gestionnaire.")
    with transaction(db):
        client = ClientExpediteur(**data.model_dump(exclude={"mot_de_passe"}))
        db.add(client)
        db.flush()
        user = Utilisateur(email=data.email, mot_de_passe_hash=hash_password(data.mot_de_passe),
                           role=RoleUtilisateur.CLIENT, id_client_expediteur=client.id)
        db.add(user)
    logger.info("Client %s signed up", client.id)
    return TokenResponse(access_token=create_token(user.id, user.role.value))


@router.get("/me", response_model=UtilisateurResponse)
def me(user: Utilisateur = Depends(current_user)):
    return user
