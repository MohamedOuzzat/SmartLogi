from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import Page, PageParams, build_page, page_params
from app.modules.auth.dependencies import get_gestionnaire
from app.modules.utilisateur.dependencies import UtilisateurServiceDep
from app.modules.utilisateur.models import RoleUtilisateur, Utilisateur
from app.modules.utilisateur.schemas import UtilisateurCreate, UtilisateurResponse

router = APIRouter(prefix="/utilisateurs", tags=["Gestionnaire - utilisateurs"],
                   dependencies=[Depends(get_gestionnaire)])


@router.post("", response_model=UtilisateurResponse, status_code=status.HTTP_201_CREATED)
def create_utilisateur(data: UtilisateurCreate, service: UtilisateurServiceDep):
    return service.create(data)


@router.get("", response_model=Page[UtilisateurResponse])
def list_utilisateurs(service: UtilisateurServiceDep,
                      params: Annotated[PageParams, Depends(page_params)],
                      role: RoleUtilisateur | None = Query(None)):
    items, total = service.list(params, role)
    return build_page(items, total, params)


@router.get("/{utilisateur_id}", response_model=UtilisateurResponse)
def get_utilisateur(utilisateur_id: int, service: UtilisateurServiceDep):
    return service.get(utilisateur_id)


@router.delete("/{utilisateur_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_utilisateur(utilisateur_id: int, service: UtilisateurServiceDep,
                       me: Annotated[Utilisateur, Depends(get_gestionnaire)]):
    service.delete(utilisateur_id, me.id)
