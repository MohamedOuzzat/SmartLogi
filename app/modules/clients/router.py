from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.modules.auth.dependencies import own_client_or_manager, require_roles
from app.core.pagination import Page, PageParams, build_page, page_params
from app.modules.clients.dependencies import ClientServiceDep
from app.modules.clients.mapper import ClientMapper
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate

router = APIRouter(prefix="/clients", tags=["Gestionnaire - clients"])


@router.post("", response_model=ClientResponse, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_roles("GESTIONNAIRE"))])
def create_client(data: ClientCreate, service: ClientServiceDep):
    return ClientMapper.to_response(service.create(data))


@router.get("", response_model=Page[ClientResponse], dependencies=[Depends(require_roles("GESTIONNAIRE"))])
def list_clients(service: ClientServiceDep,
             params: Annotated[PageParams, Depends(page_params)],
             search: str | None = Query(None)):
    items, total = service.list(params, search)
    return build_page([ClientMapper.to_response(x) for x in items], total, params)


@router.get("/{client_id}", response_model=ClientResponse, dependencies=[Depends(own_client_or_manager)])
def get_client(client_id: int, service: ClientServiceDep):
    return ClientMapper.to_response(service.get(client_id))


@router.patch("/{client_id}", response_model=ClientResponse, dependencies=[Depends(own_client_or_manager)])
def update_client(client_id: int, data: ClientUpdate, service: ClientServiceDep):
    return ClientMapper.to_response(service.update(client_id, data))


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_roles("GESTIONNAIRE"))])
def delete_client(client_id: int, service: ClientServiceDep):
    service.delete(client_id)
