from fastapi import FastAPI

import app.models  # noqa: F401  (registers all tables)
from app.core.exception_handlers import register_exception_handlers
from app.core.logging import setup_logging

# TODO: uncomment each router (here and in the loop below) once it is written
# from app.modules.colis.router import clients_router, livreurs_router, suivi_router
# from app.modules.colis.router import router as colis_router
# from app.modules.zones.router import router as zones_router

setup_logging()

app = FastAPI(
    title="SmartLogi - Smart Delivery Management System",
    version="1.0.0",
    description="REST API to manage parcels, drivers and zones for SmartLogi.",
)

register_exception_handlers(app)

# for r in (zones_router, colis_router, clients_router, livreurs_router, suivi_router):
#     app.include_router(r)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
