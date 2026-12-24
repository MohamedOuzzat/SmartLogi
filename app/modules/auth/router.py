from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import create_token, verify_password
from app.modules.auth.dependencies import current_user
from app.modules.auth.schemas import TokenResponse, UtilisateurResponse
from app.modules.utilisateur.models import Utilisateur

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenResponse)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(Utilisateur).filter(Utilisateur.email == form.username).first()
    if not user or not verify_password(form.password, user.mot_de_passe_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Identifiants incorrects",
                            headers={"WWW-Authenticate": "Bearer"})
    return TokenResponse(access_token=create_token(user.id, user.role.value))

@router.get("/me", response_model=UtilisateurResponse)
def me(user: Utilisateur = Depends(current_user)):
    return user
