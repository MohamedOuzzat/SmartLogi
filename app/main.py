from fastapi import FastAPI

import app.models  # noqa: F401  (registers all tables)
from app.core.exception_handlers import register_exception_handlers
from app.core.logging import setup_logging
from app.modules.clients.router import router as clients_crud_router
from app.modules.colis.router import clients_router, livreurs_router, suivi_router
from app.modules.colis.router import router as colis_router
from app.modules.destinataires.router import router as destinataires_router
from app.modules.livreurs.router import router as livreurs_crud_router
from app.modules.zones.router import router as zones_router
from app.modules.auth.router import router as auth_router
from app.modules.chatbot.router import router as chatbot_router
from app.modules.utilisateur.router import router as utilisateurs_router

setup_logging()

app = FastAPI(
    title="SmartLogi - Smart Delivery Management System",
    version="1.0.0",
    description="REST API to manage parcels, drivers and zones for SmartLogi.",
)

register_exception_handlers(app)
app.include_router(auth_router)
app.include_router(chatbot_router)
app.include_router(utilisateurs_router)


for r in (
    zones_router,
    livreurs_crud_router,
    clients_crud_router,
    destinataires_router,
    colis_router,
    clients_router,
    livreurs_router,
    suivi_router,
):
    app.include_router(r)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
