from typing import Annotated

from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from app.modules.auth.dependencies import own_client_or_manager, own_livreur_or_manager, require_roles
from app.core.pagination import Page, PageParams, build_page, page_params
from app.modules.colis.dependencies import ColisServiceDep
from app.modules.colis.enums import PrioriteColis, StatutColis
from app.modules.colis.mapper import ColisMapper
from app.modules.colis.schemas import (
    AffectationRequest,
    ColisCreate,
    ColisResponse,
    ColisUpdate,
    HistoriqueResponse,
    StatutUpdate,
    SuiviEtape,
)

PageDep = Annotated[PageParams, Depends(page_params)]

# ----- client expediteur -----
clients_router = APIRouter(prefix="/clients/{client_id}/colis", tags=["Client expediteur"],
                           dependencies=[Depends(own_client_or_manager)])



@clients_router.post("", response_model=ColisResponse, status_code=status.HTTP_201_CREATED)
def create_colis(client_id: int, data: ColisCreate, service: ColisServiceDep):
    return ColisMapper.to_response(service.create(client_id, data))


@clients_router.get("", response_model=Page[ColisResponse])
def list_client_colis(client_id: int, service: ColisServiceDep, params: PageDep,
                      statut: StatutColis | None = None):
    service.clients.get(client_id)
    items, total = service.search(params, client_id=client_id, statut=statut)
    return build_page([ColisMapper.to_response(c) for c in items], total, params)


# ----- destinataire (public tracking) -----
suivi_router = APIRouter(prefix="/suivi", tags=["Destinataire"])


@suivi_router.get("/{numero_suivi}", response_model=list[SuiviEtape])
def track(numero_suivi: str, service: ColisServiceDep):
    return ColisMapper.to_suivi(service.get_by_numero(numero_suivi))


# ----- livreur -----
livreurs_router = APIRouter(prefix="/livreurs/{livreur_id}/colis", tags=["Livreur"],
                            dependencies=[Depends(own_livreur_or_manager)])


@livreurs_router.get("", response_model=Page[ColisResponse])
def list_livreur_colis(livreur_id: int, service: ColisServiceDep, params: PageDep,
                       priorite: PrioriteColis | None = None, zone_id: int | None = None,
                       ville: str | None = None):
    service.livreurs.get(livreur_id)
    items, total = service.search(params, livreur_id=livreur_id, priorite=priorite,
                                  zone_id=zone_id, ville=ville)
    return build_page([ColisMapper.to_response(c) for c in items], total, params)


@livreurs_router.patch("/{colis_id}/statut", response_model=ColisResponse)
def advance_status(livreur_id: int, colis_id: int, service: ColisServiceDep,
                   body: StatutUpdate | None = None):
    commentaire = body.commentaire if body else None
    return ColisMapper.to_response(service.advance_status(colis_id, livreur_id, commentaire))


@livreurs_router.put("/{colis_id}/preuve", response_model=ColisResponse)
async def upload_proof(livreur_id: int, colis_id: int, service: ColisServiceDep,
                       file: UploadFile = File(...)):
    content = await file.read()
    return ColisMapper.to_response(service.upload_proof(colis_id, livreur_id, content))


# ----- gestionnaire -----
router = APIRouter(prefix="/colis", tags=["Gestionnaire - colis"],
                   dependencies=[Depends(require_roles("GESTIONNAIRE"))])


@router.get("", response_model=Page[ColisResponse])
def search_colis(service: ColisServiceDep, params: PageDep,
                 statut: StatutColis | None = None, zone_id: int | None = None,
                 ville: str | None = None, priorite: PrioriteColis | None = None,
                 livreur_id: int | None = None, q: str | None = Query(None, min_length=2)):
    items, total = service.search(params, statut=statut, zone_id=zone_id, ville=ville,
                                  priorite=priorite, livreur_id=livreur_id, keyword=q)
    return build_page([ColisMapper.to_response(c) for c in items], total, params)


@router.get("/{colis_id}", response_model=ColisResponse)
def get_colis(colis_id: int, service: ColisServiceDep):
    return ColisMapper.to_response(service.get(colis_id))


@router.get("/{colis_id}/historique", response_model=list[HistoriqueResponse])
def get_historique(colis_id: int, service: ColisServiceDep):
    return ColisMapper.to_historique(service.get(colis_id))


@router.patch("/{colis_id}", response_model=ColisResponse)
def update_colis(colis_id: int, data: ColisUpdate, service: ColisServiceDep):
    return ColisMapper.to_response(service.update(colis_id, data))


@router.delete("/{colis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_colis(colis_id: int, service: ColisServiceDep):
    service.delete(colis_id)


@router.put("/{colis_id}/affectation", response_model=ColisResponse)
def assign(colis_id: int, body: AffectationRequest, service: ColisServiceDep):
    return ColisMapper.to_response(service.assign(colis_id, body.livreur_id))


@router.delete("/{colis_id}/affectation", response_model=ColisResponse)
def unassign(colis_id: int, service: ColisServiceDep):
    return ColisMapper.to_response(service.unassign(colis_id))
