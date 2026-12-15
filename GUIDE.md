# SmartLogi SDMS: step-by-step guide

**Smart Delivery Management System**: a REST API (FastAPI + SQLAlchemy + Alembic + PostgreSQL) to manage parcels (colis), drivers (livreurs), zones, senders (clients expéditeurs) and receivers (destinataires).

Follow the steps in order. Each step ends with a **✅ Done when** check. Do not move on until the check passes.

> All the code in this guide was run and tested before it was written here (Python 3.13, FastAPI 0.168, SQLAlchemy 2.1, Alembic 1.20, Pydantic 2.14, PostgreSQL 16). The full parcel lifecycle, the assignment, proof and history rules and the rollback were tested end to end.

---

## Table of contents

**Part A: Environment and configuration**
1. Install the tools
2. Create the project folder and the virtual environment
3. Install the libraries (`requirements.txt`)
4. Install PostgreSQL and create the databases
5. Create `.env` and the settings class
6. Create the folder structure
7. Database connection (`core/database.py`)
8. Core: logs, exceptions, global handlers, pagination
9. `main.py` and first run with uvicorn

**Part B: Data model and Alembic**

10. Understand the data model (ER diagram, enums, life cycle)
11. Write the SQLAlchemy models
12. Alembic: init, configure, first migration

**Part C: Build the features (in this order)**

13. Zones module, the template for every module
14. Livreurs, clients, destinataires (CRUD + reference data rules)
15. Colis: creation and tracking number
16. Colis: life cycle (status transitions) and assignment
17. Colis: delivery proof upload
18. History and atomicity (transactions)
19. Search, filters, sort and pagination
20. Colis routers and the full endpoint list
21. Tests

**Part D: Business rules checklist (with HTTP codes)**

**Part E: Jira and GitHub workflow**

**Part F: Presentation (30 min) and likely questions**

**Part G: Self-check against the evaluation criteria**

---

# Part A: Environment and configuration

## Step 1: Install the tools

| Tool | Why | Check |
|---|---|---|
| Python **3.12 or 3.13** | run the API | `python --version` |
| Git | version control | `git --version` |
| PostgreSQL 16 (with pgAdmin, from postgresql.org) | database | `psql --version` |
| VS Code + extensions "Python", "Pylance" | editor | |
| Postman or the Swagger page `/docs` | test the API | |
| A Jira account (free) | project board | |

✅ **Done when** `python --version` shows 3.12+ and `git --version` works.

---

## Step 2: Create the project folder and the virtual environment

Your folder `C:\Users\Youcode\Desktop\second_year\SmartLogi` is already a Git repository linked to `https://github.com/MohamedOuzzat/SmartLogi.git` (empty for now).

Open **PowerShell** in that folder:

```powershell
cd C:\Users\Youcode\Desktop\second_year\SmartLogi

python -m venv .venv
.\.venv\Scripts\Activate.ps1
# If PowerShell blocks the script, run this once, then activate again:
# Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned

python -m pip install --upgrade pip
```

Create a `.gitignore` file at the root:

```gitignore
.venv/
__pycache__/
*.pyc
.env
uploads/
.pytest_cache/
.ruff_cache/
.idea/
.vscode/
```

✅ **Done when** your prompt starts with `(.venv)`.

---

## Step 3: Install the libraries

Create `requirements.txt`:

```text
fastapi==0.168.0
uvicorn[standard]==0.56.0
SQLAlchemy==2.1.10
alembic==1.20.1
psycopg[binary]==3.3.10
pydantic==2.14.4
pydantic-settings==2.16.4
email-validator==2.4.0
python-multipart==0.0.34

# tests
pytest==9.2.0
httpx2==2.18.1
```

What each one does:
- **fastapi**: the web framework (it also generates Swagger at `/docs`).
- **uvicorn**: the server that runs FastAPI.
- **SQLAlchemy**: the ORM (Python classes ↔ SQL tables).
- **alembic**: database migrations (versions of your schema).
- **psycopg**: the PostgreSQL driver.
- **pydantic / pydantic-settings**: validation of request data and reading `.env`.
- **email-validator**: needed by Pydantic `EmailStr`.
- **python-multipart**: needed to upload files (the delivery proof).
- **pytest + httpx2**: tests (`TestClient`).

```powershell
pip install -r requirements.txt
```

✅ **Done when** `python -c "import fastapi, sqlalchemy, alembic; print('ok')"` prints `ok`.

---

## Step 4: Install PostgreSQL and create the databases

1. Download PostgreSQL 16 for Windows from https://www.postgresql.org/download/windows/ and install it. Keep port **5432** and write down the password you choose for the `postgres` user.
2. Open **SQL Shell (psql)** from the Start menu, log in as `postgres`, and run:

```sql
CREATE USER sdms WITH PASSWORD 'sdms';
CREATE DATABASE sdms OWNER sdms;
CREATE DATABASE sdms_test OWNER sdms;   -- for the tests (Step 21)
```

You can also do this in pgAdmin (right click **Login/Group Roles** → Create, then **Databases** → Create).

✅ **Done when** `psql -U sdms -d sdms -h localhost` connects (password `sdms`), or pgAdmin shows the `sdms` and `sdms_test` databases.

---

## Step 5: `.env` and the settings class

Create `.env` (never commit it):

```env
DATABASE_URL=postgresql+psycopg://sdms:sdms@localhost:5432/sdms
UPLOAD_DIR=uploads/preuves
MAX_PROOF_SIZE_MB=5
LOG_LEVEL=INFO
```

Also create `.env.example`, a copy **without real passwords**, and commit it so others know which variables exist.

`app/core/config.py`:

```python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    DATABASE_URL: str
    UPLOAD_DIR: str = "uploads/preuves"
    MAX_PROOF_SIZE_MB: int = 5
    LOG_LEVEL: str = "INFO"


settings = Settings()
```

`pydantic-settings` reads `.env` automatically. If `DATABASE_URL` is missing, the app refuses to start, which is what you want.

✅ **Done when** `python -c "from app.core.config import settings; print(settings.DATABASE_URL)"` prints your URL (after Step 6 creates the folders).

---

## Step 6: Folder structure

The brief asks for a **modular monolith organised by feature**, with light Clean Architecture: **Router → Service → Repository → Database**.

```text
SmartLogi/
├── .env                  (not committed)
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── alembic.ini
├── alembic/
│   ├── env.py
│   └── versions/
├── uploads/              (proof files, not committed)
├── tests/
│   ├── conftest.py
│   └── test_*.py
└── app/
    ├── __init__.py
    ├── main.py
    ├── models.py         (imports all models, used by Alembic)
    ├── core/
    │   ├── __init__.py
    │   ├── config.py
    │   ├── database.py
    │   ├── exceptions.py
    │   ├── exception_handlers.py
    │   ├── logging.py
    │   └── pagination.py
    └── modules/
        ├── __init__.py
        ├── zones/
        ├── livreurs/
        ├── clients/          (ClientExpediteur)
        ├── destinataires/
        ├── colis/
        └── historique/       (HistoriqueLivraison model; history is written and read through the colis service)
```

**Every module** has these files:

| File | Role | May contain business logic? |
|---|---|---|
| `models.py` | SQLAlchemy table classes | no |
| `schemas.py` | Pydantic input/output (DTO) | validation only |
| `mapper.py` | convert model ↔ schema | no |
| `repository.py` | SQL queries only | **no** |
| `service.py` | **abstract class** (the contract) | no (just signatures) |
| `service_impl.py` | the real implementation | **yes, all of it here** |
| `exceptions.py` | business exceptions of the module | no |
| `dependencies.py` | `Depends()` factories | no |
| `router.py` | HTTP endpoints | **no**, it only calls the service |

The `colis` module also has 4 small helpers: `enums.py`, `tracking.py` (tracking number), `storage.py` (proof files) and `usage_dependencies.py` (explained in Step 14). If your trainer wants exactly the 9 files, put the enums at the top of `models.py` and move `tracking.py` / `storage.py` into `app/core/`.

Create everything at once (PowerShell):

```powershell
$modules = "zones","livreurs","clients","destinataires","colis","historique"
$files   = "__init__.py","models.py","schemas.py","mapper.py","repository.py","service.py","service_impl.py","exceptions.py","dependencies.py","router.py"
New-Item -ItemType Directory -Force app\core, app\modules, tests | Out-Null
"app\__init__.py","app\main.py","app\models.py","app\modules\__init__.py","app\core\__init__.py","app\core\config.py","app\core\database.py","app\core\exceptions.py","app\core\exception_handlers.py","app\core\logging.py","app\core\pagination.py","tests\__init__.py","tests\conftest.py" | ForEach-Object { New-Item -ItemType File -Force $_ | Out-Null }
foreach ($m in $modules) {
  New-Item -ItemType Directory -Force "app\modules\$m" | Out-Null
  foreach ($f in $files) { New-Item -ItemType File -Force "app\modules\$m\$f" | Out-Null }
}
"enums.py","tracking.py","storage.py","usage_dependencies.py" | ForEach-Object { New-Item -ItemType File -Force "app\modules\colis\$_" | Out-Null }
```

✅ **Done when** `tree /F app` shows the structure above.

---

## Step 7: Database connection

`app/core/database.py`:

```python
from collections.abc import Generator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

engine = create_engine(settings.DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    """One session per HTTP request. Closed automatically at the end."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def transaction(db: Session):
    """Unit of work: everything inside is committed together, or rolled back together."""
    try:
        yield
        db.commit()
    except Exception:
        db.rollback()
        raise
```

Three things to understand (you will be asked):
- **`get_db`** gives **one session per HTTP request** and always closes it (`finally`).
- **`Base`** is the parent class of all models.
- **`transaction(db)`** is the **unit of work**. Everything inside the `with` block is committed together. If any line raises, **everything is rolled back**. This is how you get atomicity for "operation + history line".

✅ **Done when** `python -c "from app.core.database import engine; engine.connect(); print('connected')"` prints `connected`.

---

## Step 8: Core: logs, exceptions, global handlers, pagination

### 8.1 Logs: `app/core/logging.py`

```python
import logging

from app.core.config import settings


def setup_logging() -> None:
    logging.basicConfig(
        level=settings.LOG_LEVEL,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


logger = logging.getLogger("sdms")
```

### 8.2 Base exception: `app/core/exceptions.py`

Every business error inherits from `SDMSException`. Each subclass carries its HTTP code, so routers never pick codes themselves.

```python
class SDMSException(Exception):
    """Base class of every business error in the project."""

    status_code: int = 400
    error_code: str = "SDMS_ERROR"

    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class NotFoundException(SDMSException):
    status_code = 404
    error_code = "NOT_FOUND"


class ConflictException(SDMSException):
    status_code = 409
    error_code = "CONFLICT"


class ForbiddenException(SDMSException):
    status_code = 403
    error_code = "FORBIDDEN"


class BusinessValidationException(SDMSException):
    status_code = 422
    error_code = "BUSINESS_VALIDATION"
```

Exception tree:

```text
SDMSException
├── NotFoundException (404) ──── ZoneNotFound, ColisNotFound, LivreurNotFound ...
├── ConflictException (409) ──── CodePostalAlreadyUsed, InvalidTransition, ProofNotAllowed, ZoneInUse ...
├── ForbiddenException (403) ─── LivreurNotAssigned
└── BusinessValidationException (422) ─ LivreurOutOfZone, ProofMissing, InvalidProofFile
```

### 8.3 Global handlers: `app/core/exception_handlers.py`

One **single error format** for the whole API. Technical errors (500) are **logged with the stack trace** but the client only sees a generic message.

```python
from datetime import datetime, timezone

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exceptions import SDMSException
from app.core.logging import logger


def error_body(status_code: int, error_code: str, message: str,
               path: str, details=None) -> dict:
    """The ONE error format used by the whole API."""
    return {
        "status": status_code,
        "error": error_code,
        "message": message,
        "details": details or {},
        "path": path,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


async def sdms_exception_handler(request: Request, exc: SDMSException):
    return JSONResponse(
        status_code=exc.status_code,
        content=error_body(exc.status_code, exc.error_code, exc.message,
                           request.url.path, exc.details),
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    details = [
        {"field": ".".join(str(p) for p in err["loc"]), "message": err["msg"]}
        for err in exc.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=error_body(422, "VALIDATION_ERROR", "Invalid request data",
                           request.url.path, {"errors": details}),
    )


async def unhandled_exception_handler(request: Request, exc: Exception):
    # Log the full stack trace, but never send it to the client.
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content=error_body(500, "INTERNAL_ERROR", "An unexpected error occurred",
                           request.url.path),
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(SDMSException, sdms_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
```

Example of an error response:

```json
{
  "status": 404,
  "error": "NOT_FOUND",
  "message": "Parcel 999 not found",
  "details": {},
  "path": "/colis/999",
  "timestamp": "2026-12-14T11:15:07.621365+00:00"
}
```

### 8.4 Pagination: `app/core/pagination.py`

One **single pagination format** (`items, total, page, size, pages`) for every list. Sorting is only allowed on a **whitelist** of columns.

```python
import math
from typing import Generic, Literal, TypeVar

from fastapi import Query
from pydantic import BaseModel
from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

T = TypeVar("T")


class PageParams(BaseModel):
    page: int = 1
    size: int = 10
    sort_by: str | None = None
    order: Literal["asc", "desc"] = "asc"


def page_params(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    sort_by: str | None = Query(None),
    order: Literal["asc", "desc"] = Query("asc"),
) -> PageParams:
    return PageParams(page=page, size=size, sort_by=sort_by, order=order)


class Page(BaseModel, Generic[T]):
    """The ONE pagination format used by every list endpoint."""

    items: list[T]
    total: int
    page: int
    size: int
    pages: int


def paginate(db: Session, stmt: Select, params: PageParams,
             sortable: dict) -> tuple[list, int]:
    """Apply sort + offset/limit to a SELECT and count the total rows.

    `sortable` maps allowed sort keys to columns, e.g. {"date": Colis.date_creation}.
    Unknown keys are ignored, so users cannot sort on arbitrary columns.
    """
    total = db.scalar(select(func.count()).select_from(stmt.order_by(None).subquery()))
    column = sortable.get(params.sort_by) if params.sort_by else None
    if column is not None:
        stmt = stmt.order_by(column.desc() if params.order == "desc" else column.asc())
    rows = db.scalars(stmt.offset((params.page - 1) * params.size).limit(params.size)).all()
    return list(rows), total or 0


def build_page(items: list, total: int, params: PageParams) -> dict:
    return {
        "items": items,
        "total": total,
        "page": params.page,
        "size": params.size,
        "pages": math.ceil(total / params.size) if total else 0,
    }
```

✅ **Done when** the files import without error: `python -c "import app.core.exception_handlers, app.core.pagination"`.

---

## Step 9: `main.py` and first run

`app/main.py` (final version; comment out the routers you have not written yet):

```python
from fastapi import FastAPI

import app.models  # noqa: F401  (registers all tables)
from app.core.exception_handlers import register_exception_handlers
from app.core.logging import setup_logging
from app.modules.colis.router import clients_router, livreurs_router, suivi_router
from app.modules.colis.router import router as colis_router
from app.modules.zones.router import router as zones_router

setup_logging()

app = FastAPI(
    title="SmartLogi - Smart Delivery Management System",
    version="1.0.0",
    description="REST API to manage parcels, drivers and zones for SmartLogi.",
)

register_exception_handlers(app)

for r in (zones_router, colis_router, clients_router, livreurs_router, suivi_router):
    app.include_router(r)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
```

Run:

```powershell
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs (Swagger) and http://127.0.0.1:8000/health.

✅ **Done when** `/health` returns `{"status": "ok"}` and `/docs` opens.

**Commit now:** `git add . && git commit -m "chore: project setup, core config, database and error handling"`

---

# Part B: Data model and Alembic

## Step 10: Understand the data model

```mermaid
erDiagram
    ZONE ||--o{ LIVREUR : "has"
    ZONE ||--o{ COLIS : "delivers to"
    CLIENT_EXPEDITEUR ||--o{ COLIS : "sends"
    DESTINATAIRE ||--o{ COLIS : "receives"
    LIVREUR |o--o{ COLIS : "is assigned (0..1)"
    COLIS ||--|{ HISTORIQUE_LIVRAISON : "has"

    ZONE { int id PK
           string nom
           string code_postal UK }
    LIVREUR { int id PK
              string nom
              string prenom
              string telephone
              string vehicule
              int zone_id FK }
    CLIENT_EXPEDITEUR { int id PK
                        string nom
                        string prenom
                        string email UK
                        string telephone
                        string adresse }
    DESTINATAIRE { int id PK
                   string nom
                   string prenom
                   string email
                   string telephone
                   string adresse }
    COLIS { int id PK
            string numero_suivi UK
            string description
            decimal poids
            enum statut
            enum priorite
            string ville_destination
            datetime date_creation
            string chemin_preuve_livraison "nullable"
            int client_expediteur_id FK
            int destinataire_id FK
            int zone_id FK
            int livreur_id FK "nullable" }
    HISTORIQUE_LIVRAISON { int id PK
                           int colis_id FK
                           enum statut
                           datetime date_changement
                           string commentaire "nullable" }
```

(GitHub and VS Code render this diagram. Put it in your README too.)

**Naming:** the brief writes `numerosuivi`, `idzone`... In code use **snake_case** (`numero_suivi`, `zone_id`), which is the Python convention. Say so in the presentation.

**Enums**
- `StatutColis`: `CREE → COLLECTE → EN_STOCK → EN_TRANSIT → LIVRE` (the brief writes both `ENSTOCK` and `EN_STOCK`; pick `EN_STOCK` / `EN_TRANSIT` and keep it everywhere).
- `PrioriteColis`: `BASSE`, `NORMALE`, `HAUTE`.

**Life cycle (only one way, one step at a time):**

```mermaid
stateDiagram-v2
    [*] --> CREE : client creates (no driver)
    CREE --> COLLECTE : assigned driver (driver required)
    COLLECTE --> EN_STOCK : assigned driver
    EN_STOCK --> EN_TRANSIT : assigned driver
    EN_TRANSIT --> LIVRE : assigned driver (proof required)
    LIVRE --> [*]
```

| Status | Assign / reassign | Edit description, poids, ville, destinataire, zone | Edit priority | Delete | Upload proof |
|---|---|---|---|---|---|
| CREE | ✅ | ✅ | ✅ | ✅ | ❌ |
| COLLECTE | ✅ | ❌ | ✅ | ❌ | ❌ |
| EN_STOCK | ✅ | ❌ | ✅ | ❌ | ❌ |
| EN_TRANSIT | ❌ | ❌ | ✅ | ❌ | ✅ |
| LIVRE | ❌ | ❌ | ❌ | ❌ | ❌ |

✅ **Done when** you can explain this table without looking at it.

---

## Step 11: Write the SQLAlchemy models

`app/modules/zones/models.py`:

```python
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Zone(Base):
    __tablename__ = "zones"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    code_postal: Mapped[str] = mapped_column(String(10), unique=True, index=True)

    livreurs: Mapped[list["Livreur"]] = relationship(back_populates="zone")  # noqa: F821
```

`app/modules/livreurs/models.py`:

```python
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Livreur(Base):
    __tablename__ = "livreurs"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    telephone: Mapped[str] = mapped_column(String(20))
    vehicule: Mapped[str] = mapped_column(String(50))
    zone_id: Mapped[int] = mapped_column(ForeignKey("zones.id", ondelete="RESTRICT"))

    zone: Mapped["Zone"] = relationship(back_populates="livreurs")  # noqa: F821
```

`app/modules/clients/models.py`:

```python
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ClientExpediteur(Base):
    __tablename__ = "clients_expediteurs"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    telephone: Mapped[str] = mapped_column(String(20))
    adresse: Mapped[str] = mapped_column(String(255))
```

`app/modules/destinataires/models.py`:

```python
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Destinataire(Base):
    __tablename__ = "destinataires"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255))
    telephone: Mapped[str] = mapped_column(String(20))
    adresse: Mapped[str] = mapped_column(String(255))
```

`app/modules/colis/enums.py`:

```python
from enum import Enum


class StatutColis(str, Enum):
    CREE = "CREE"
    COLLECTE = "COLLECTE"
    EN_STOCK = "EN_STOCK"
    EN_TRANSIT = "EN_TRANSIT"
    LIVRE = "LIVRE"


class PrioriteColis(str, Enum):
    BASSE = "BASSE"
    NORMALE = "NORMALE"
    HAUTE = "HAUTE"


# The ONLY allowed transitions: one step forward, no going back, no jumps.
NEXT_STATUT: dict[StatutColis, StatutColis] = {
    StatutColis.CREE: StatutColis.COLLECTE,
    StatutColis.COLLECTE: StatutColis.EN_STOCK,
    StatutColis.EN_STOCK: StatutColis.EN_TRANSIT,
    StatutColis.EN_TRANSIT: StatutColis.LIVRE,
}

ASSIGNABLE_STATUTS = {StatutColis.CREE, StatutColis.COLLECTE, StatutColis.EN_STOCK}
```

`app/modules/colis/models.py`:

```python
from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.colis.enums import PrioriteColis, StatutColis


class Colis(Base):
    __tablename__ = "colis"
    __table_args__ = (CheckConstraint("poids > 0", name="ck_colis_poids_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    numero_suivi: Mapped[str | None] = mapped_column(String(20), unique=True, index=True)
    description: Mapped[str] = mapped_column(String(500))
    poids: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    statut: Mapped[StatutColis] = mapped_column(
        Enum(StatutColis, name="statut_colis"), default=StatutColis.CREE, index=True)
    priorite: Mapped[PrioriteColis] = mapped_column(
        Enum(PrioriteColis, name="priorite_colis"), default=PrioriteColis.NORMALE, index=True)
    ville_destination: Mapped[str] = mapped_column(String(100), index=True)
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())
    chemin_preuve_livraison: Mapped[str | None] = mapped_column(String(500))

    client_expediteur_id: Mapped[int] = mapped_column(
        ForeignKey("clients_expediteurs.id", ondelete="RESTRICT"), index=True)
    destinataire_id: Mapped[int] = mapped_column(
        ForeignKey("destinataires.id", ondelete="RESTRICT"))
    zone_id: Mapped[int] = mapped_column(ForeignKey("zones.id", ondelete="RESTRICT"), index=True)
    livreur_id: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id", ondelete="RESTRICT"), index=True)

    historique: Mapped[list["HistoriqueLivraison"]] = relationship(  # noqa: F821
        back_populates="colis", cascade="all, delete-orphan",
        order_by="HistoriqueLivraison.date_changement")
```

Why `numero_suivi` is nullable in the table: the number is built from the `id`, and the `id` only exists after the INSERT. We insert, `flush()` to get the id, then set the number, **all in the same transaction**. So nobody ever sees a parcel without a number. (Another option is a PostgreSQL sequence.)

Why `ondelete="RESTRICT"`: the database itself refuses to delete a zone, driver, client or recipient used by a parcel. This is a second safety net behind the service checks.

`app/modules/historique/models.py`:

```python
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.colis.enums import StatutColis


class HistoriqueLivraison(Base):
    __tablename__ = "historique_livraisons"

    id: Mapped[int] = mapped_column(primary_key=True)
    colis_id: Mapped[int] = mapped_column(ForeignKey("colis.id", ondelete="CASCADE"), index=True)
    statut: Mapped[StatutColis] = mapped_column(Enum(StatutColis, name="statut_colis"))
    date_changement: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())
    commentaire: Mapped[str | None] = mapped_column(String(500))

    colis: Mapped["Colis"] = relationship(back_populates="historique")  # noqa: F821
```

`cascade="all, delete-orphan"` on `Colis.historique` plus `ondelete="CASCADE"` means deleting a parcel deletes its history, and that is the **only** way history is ever deleted.

`app/models.py` lists all models so Alembic sees every table:

```python
"""Import every model so Base.metadata knows all tables (used by Alembic)."""
from app.core.database import Base  # noqa: F401
from app.modules.clients.models import ClientExpediteur  # noqa: F401
from app.modules.colis.models import Colis  # noqa: F401
from app.modules.destinataires.models import Destinataire  # noqa: F401
from app.modules.historique.models import HistoriqueLivraison  # noqa: F401
from app.modules.livreurs.models import Livreur  # noqa: F401
from app.modules.zones.models import Zone  # noqa: F401
```

✅ **Done when** `python -c "import app.models; from app.core.database import Base; print(sorted(Base.metadata.tables))"` prints the 6 tables.

---

## Step 12: Alembic: init, configure, first migration

```powershell
alembic init alembic
```

Edit `alembic/env.py`. Add these lines near the top (after `from alembic import context`), and replace `target_metadata = None`:

```python
from app.core.config import settings
from app.models import Base

config = context.config
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)  # URL comes from .env

target_metadata = Base.metadata
```

Leave `sqlalchemy.url` in `alembic.ini` as it is: it is overwritten by `.env`, so no password ends up in Git.

Generate and apply the first migration:

```powershell
alembic revision --autogenerate -m "initial schema"
alembic upgrade head
```

**Important fix (PostgreSQL enums):** autogenerate does not drop the enum types in `downgrade()`. Open the new file in `alembic/versions/` and add at the **end** of `downgrade()`:

```python
    sa.Enum(name="statut_colis").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="priorite_colis").drop(op.get_bind(), checkfirst=True)
```

Without this, `downgrade base` followed by `upgrade head` fails with "type statut_colis already exists".

Useful commands:

```powershell
alembic current            # which version is the DB at
alembic history            # list of migrations
alembic downgrade -1       # undo the last one
```

Rule: **never edit the database by hand.** Every schema change is a new migration (`alembic revision --autogenerate -m "..."`), and you always read the generated file before applying it.

✅ **Done when** `alembic downgrade base` then `alembic upgrade head` both work, and `\dt` in psql shows the 6 tables + `alembic_version`.

**Commit:** `feat(db): models and initial Alembic migration`

---

# Part C: Build the features

## Step 13: Zones module, the template for every module

Build this module completely first. Every other module copies its shape.

`app/modules/zones/schemas.py`: input/output validation:

```python
from pydantic import BaseModel, ConfigDict, Field


class ZoneCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    code_postal: str = Field(pattern=r"^\d{5}$")


class ZoneUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    code_postal: str | None = Field(default=None, pattern=r"^\d{5}$")


class ZoneResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    code_postal: str
```

`app/modules/zones/mapper.py`:

```python
from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate


class ZoneMapper:
    @staticmethod
    def to_entity(data: ZoneCreate) -> Zone:
        return Zone(**data.model_dump())

    @staticmethod
    def update_entity(zone: Zone, data: ZoneUpdate) -> Zone:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(zone, field, value)
        return zone

    @staticmethod
    def to_response(zone: Zone) -> ZoneResponse:
        return ZoneResponse.model_validate(zone)
```

`app/modules/zones/exceptions.py`:

```python
from app.core.exceptions import ConflictException, NotFoundException


class ZoneNotFound(NotFoundException):
    def __init__(self, zone_id: int):
        super().__init__(f"Zone {zone_id} not found", {"zone_id": zone_id})


class CodePostalAlreadyUsed(ConflictException):
    def __init__(self, code_postal: str):
        super().__init__(f"Postal code {code_postal} is already used")


class ZoneInUse(ConflictException):
    def __init__(self, zone_id: int):
        super().__init__(f"Zone {zone_id} has delivery drivers or parcels and cannot be deleted")
```

`app/modules/zones/repository.py`: **SQL only, no rules**:

```python
from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.modules.zones.models import Zone


class ZoneRepository:
    """Only database access. No business rules here."""

    def __init__(self, db: Session):
        self.db = db

    def get(self, zone_id: int) -> Zone | None:
        return self.db.get(Zone, zone_id)

    def get_by_code_postal(self, code_postal: str) -> Zone | None:
        return self.db.scalar(select(Zone).where(Zone.code_postal == code_postal))

    def list_query(self):
        return select(Zone)

    def add(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.flush()  # gets the id, but does NOT commit
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)

    def has_livreurs(self, zone_id: int) -> bool:
        from app.modules.livreurs.models import Livreur
        return bool(self.db.scalar(select(exists().where(Livreur.zone_id == zone_id))))
```

`app/modules/zones/service.py`: **the abstract contract**:

```python
from abc import ABC, abstractmethod

from app.core.pagination import PageParams
from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate


class ZoneService(ABC):
    """Contract. Routers and other modules depend on THIS, not on the implementation."""

    @abstractmethod
    def create(self, data: ZoneCreate) -> Zone: ...

    @abstractmethod
    def get(self, zone_id: int) -> Zone: ...

    @abstractmethod
    def list(self, params: PageParams, search: str | None) -> tuple[list[Zone], int]: ...

    @abstractmethod
    def update(self, zone_id: int, data: ZoneUpdate) -> Zone: ...

    @abstractmethod
    def delete(self, zone_id: int) -> None: ...
```

`app/modules/zones/service_impl.py`: **all business rules live here**:

```python
from sqlalchemy.orm import Session

from app.core.database import transaction
from app.core.pagination import PageParams, paginate
from app.modules.colis.service import ColisUsageService
from app.modules.zones.exceptions import CodePostalAlreadyUsed, ZoneInUse, ZoneNotFound
from app.modules.zones.mapper import ZoneMapper
from app.modules.zones.models import Zone
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate
from app.modules.zones.service import ZoneService


class ZoneServiceImpl(ZoneService):
    def __init__(self, db: Session, repo: ZoneRepository, colis_usage: ColisUsageService):
        self.db = db
        self.repo = repo
        self.colis_usage = colis_usage  # another module, reached through its service

    def create(self, data: ZoneCreate) -> Zone:
        if self.repo.get_by_code_postal(data.code_postal):
            raise CodePostalAlreadyUsed(data.code_postal)
        with transaction(self.db):
            zone = self.repo.add(ZoneMapper.to_entity(data))
        return zone

    def get(self, zone_id: int) -> Zone:
        zone = self.repo.get(zone_id)
        if zone is None:
            raise ZoneNotFound(zone_id)
        return zone

    def list(self, params: PageParams, search: str | None):
        stmt = self.repo.list_query()
        if search:
            stmt = stmt.where(Zone.nom.ilike(f"%{search}%") | Zone.code_postal.ilike(f"%{search}%"))
        return paginate(self.db, stmt, params, {"nom": Zone.nom, "code_postal": Zone.code_postal})

    def update(self, zone_id: int, data: ZoneUpdate) -> Zone:
        zone = self.get(zone_id)
        if data.code_postal and data.code_postal != zone.code_postal:
            if self.repo.get_by_code_postal(data.code_postal):
                raise CodePostalAlreadyUsed(data.code_postal)
        with transaction(self.db):
            ZoneMapper.update_entity(zone, data)
        return zone

    def delete(self, zone_id: int) -> None:
        zone = self.get(zone_id)
        if self.repo.has_livreurs(zone_id) or self.colis_usage.exists_for_zone(zone_id):
            raise ZoneInUse(zone_id)
        with transaction(self.db):
            self.repo.delete(zone)
```

`app/modules/zones/dependencies.py`: **dependency injection**:

```python
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.service import ColisUsageService
from app.modules.colis.usage_dependencies import get_colis_usage_service
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.service import ZoneService
from app.modules.zones.service_impl import ZoneServiceImpl


def get_zone_repository(db: Annotated[Session, Depends(get_db)]) -> ZoneRepository:
    return ZoneRepository(db)


def get_zone_service(
    db: Annotated[Session, Depends(get_db)],
    repo: Annotated[ZoneRepository, Depends(get_zone_repository)],
    colis_usage: Annotated[ColisUsageService, Depends(get_colis_usage_service)],
) -> ZoneService:  # return type is the ABSTRACT class
    return ZoneServiceImpl(db, repo, colis_usage)


ZoneServiceDep = Annotated[ZoneService, Depends(get_zone_service)]
```

`app/modules/zones/router.py`: **thin: receive, call the service, map, return**:

```python
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import Page, PageParams, build_page, page_params
from app.modules.zones.dependencies import ZoneServiceDep
from app.modules.zones.mapper import ZoneMapper
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate

router = APIRouter(prefix="/zones", tags=["Zones"])


@router.post("", response_model=ZoneResponse, status_code=status.HTTP_201_CREATED)
def create_zone(data: ZoneCreate, service: ZoneServiceDep):
    return ZoneMapper.to_response(service.create(data))


@router.get("", response_model=Page[ZoneResponse])
def list_zones(
    service: ZoneServiceDep,
    params: Annotated[PageParams, Depends(page_params)],
    search: str | None = Query(None),
):
    items, total = service.list(params, search)
    return build_page([ZoneMapper.to_response(z) for z in items], total, params)


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(zone_id: int, service: ZoneServiceDep):
    return ZoneMapper.to_response(service.get(zone_id))


@router.patch("/{zone_id}", response_model=ZoneResponse)
def update_zone(zone_id: int, data: ZoneUpdate, service: ZoneServiceDep):
    return ZoneMapper.to_response(service.update(zone_id, data))


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zone(zone_id: int, service: ZoneServiceDep):
    service.delete(zone_id)
```

### How the request flows (say this in the presentation)

```text
HTTP POST /zones
  → router.create_zone(data: ZoneCreate)            # Pydantic validated the body (422 if bad)
    → Depends(get_zone_service)                      # FastAPI builds: Session → Repository → ServiceImpl
      → ZoneServiceImpl.create()                     # business rule: postal code unique → 409
        → ZoneRepository.add()                       # SQL INSERT (flush)
      ← transaction() commits                        # or rolls back on error
  ← ZoneMapper.to_response() → 201 JSON
```

**SOLID in one sentence each:**
- **S**: router = HTTP, service = rules, repository = SQL, mapper = conversion.
- **O**: add a new exception or module without touching the global handlers.
- **L**: any `ZoneService` implementation can replace `ZoneServiceImpl` (for example a fake in tests).
- **I**: small contracts (`ColisUsageService` only has 5 read methods, not the whole parcel service).
- **D**: routers and other modules depend on the **abstract** `ZoneService`, not on `ZoneServiceImpl`. `Depends()` injects the real one.

✅ **Done when** in Swagger you can create, list (with `page`, `size`, `sort_by=nom`, `search`), read, update and delete a zone, and a duplicate `code_postal` returns **409** in the standard error format.

**Commit:** `feat(zones): CRUD with unique postal code`

---

## Step 14: Livreurs, clients, destinataires

Copy the zones module three times and adapt fields. Specific rules:

| Module | Rule | Exception → code |
|---|---|---|
| clients | `email` unique (create **and** update) | `EmailAlreadyUsed` → **409** |
| clients | email format | `EmailStr` in schema → **422** |
| livreurs | `zone_id` must exist (create/update) | `ZoneNotFound` → **404** (call `ZoneService.get`) |
| livreurs | zone change only if **no undelivered parcel** | `LivreurHasActiveParcels` → **409** |
| all 4 + zones | cannot delete if linked to a parcel | `...InUse` → **409** |
| zones | cannot delete if it has drivers | `ZoneInUse` → **409** |
| all | keyword search (`?search=`) on name / first name / email / phone | |

### The problem: modules must talk through services, without circular dependencies

`ColisService` needs `LivreurService` (to check the driver's zone). If `LivreurService` also needed the whole `ColisService`, you would have a cycle. Solution: a **small read-only contract** in the colis module.

Add to `app/modules/colis/service.py`:

```python
class ColisUsageService(ABC):
    """Small read-only contract used by zones, livreurs, clients and destinataires
    to check their business rules. It depends on nothing else, so there is no
    circular dependency (ColisService -> LivreurService -> ColisUsageService)."""

    @abstractmethod
    def exists_for_zone(self, zone_id: int) -> bool: ...

    @abstractmethod
    def exists_for_livreur(self, livreur_id: int) -> bool: ...

    @abstractmethod
    def exists_for_client(self, client_id: int) -> bool: ...

    @abstractmethod
    def exists_for_destinataire(self, destinataire_id: int) -> bool: ...

    @abstractmethod
    def has_undelivered_for_livreur(self, livreur_id: int) -> bool: ...
```

Add to `app/modules/colis/service_impl.py`:

```python
class ColisUsageServiceImpl(ColisUsageService):
    def __init__(self, repo: ColisRepository):
        self.repo = repo

    def exists_for_zone(self, zone_id: int) -> bool:
        return self.repo.exists_where(Colis.zone_id == zone_id)

    def exists_for_livreur(self, livreur_id: int) -> bool:
        return self.repo.exists_where(Colis.livreur_id == livreur_id)

    def exists_for_client(self, client_id: int) -> bool:
        return self.repo.exists_where(Colis.client_expediteur_id == client_id)

    def exists_for_destinataire(self, destinataire_id: int) -> bool:
        return self.repo.exists_where(Colis.destinataire_id == destinataire_id)

    def has_undelivered_for_livreur(self, livreur_id: int) -> bool:
        return self.repo.exists_where(Colis.livreur_id == livreur_id,
                                      Colis.statut != StatutColis.LIVRE)
```

and to `app/modules/colis/repository.py`:

```python
    def exists_where(self, *conditions) -> bool:
        return bool(self.db.scalar(select(exists().where(*conditions))))
```

Put its factory in **its own file**, `app/modules/colis/usage_dependencies.py`, to avoid a circular import:

```python
"""Kept apart from dependencies.py on purpose: zones/livreurs/clients/destinataires
import this file, and colis/dependencies.py imports theirs. One file would create
a circular import."""
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.repository import ColisRepository
from app.modules.colis.service import ColisUsageService
from app.modules.colis.service_impl import ColisUsageServiceImpl


def get_colis_usage_service(db: Annotated[Session, Depends(get_db)]) -> ColisUsageService:
    return ColisUsageServiceImpl(ColisRepository(db))
```

The zones service above already uses it (`self.colis_usage.exists_for_zone`). In the livreurs service, the rules look like this (put the exceptions in `livreurs/exceptions.py` and the checks inside `LivreurServiceImpl.update` / `delete`):

```python
from app.core.exceptions import ConflictException
from app.modules.colis.service import ColisUsageService
from app.modules.livreurs.models import Livreur


class LivreurHasActiveParcels(ConflictException):
    def __init__(self, livreur_id: int):
        super().__init__(f"Driver {livreur_id} still has undelivered parcels: zone cannot change")


class LivreurInUse(ConflictException):
    def __init__(self, livreur_id: int):
        super().__init__(f"Driver {livreur_id} is linked to parcels and cannot be deleted")


def check_zone_change(livreur: Livreur, new_zone_id: int | None,
                      colis_usage: ColisUsageService) -> None:
    if new_zone_id is not None and new_zone_id != livreur.zone_id:
        if colis_usage.has_undelivered_for_livreur(livreur.id):
            raise LivreurHasActiveParcels(livreur.id)


def check_delete(livreur: Livreur, colis_usage: ColisUsageService) -> None:
    if colis_usage.exists_for_livreur(livreur.id):
        raise LivreurInUse(livreur.id)
```

Client schema example with a unique, validated email:

```python
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ClientCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    email: EmailStr
    telephone: str = Field(pattern=r"^(\+212|0)[5-7]\d{8}$")
    adresse: str = Field(min_length=3, max_length=255)


class ClientResponse(ClientCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
```

Each of these modules also needs a `get(id)` in its abstract service, raising a 404. The colis module uses it:

```python
from abc import ABC, abstractmethod

from app.modules.livreurs.models import Livreur


class LivreurService(ABC):
    @abstractmethod
    def get(self, entity_id: int) -> Livreur: ...
```

✅ **Done when** full CRUD works for the 3 modules in Swagger, duplicate client email → 409, driver with unknown zone → 404.

**Commits:** `feat(livreurs): CRUD and zone rules`, `feat(clients): CRUD with unique email`, `feat(destinataires): CRUD`

---

## Step 15: Colis: creation and tracking number

`app/modules/colis/schemas.py`:

```python
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.colis.enums import PrioriteColis, StatutColis


class ColisCreate(BaseModel):
    description: str = Field(min_length=3, max_length=500)
    poids: Decimal = Field(gt=0, max_digits=10, decimal_places=2)  # kg, 2 decimals
    priorite: PrioriteColis = PrioriteColis.NORMALE
    ville_destination: str = Field(min_length=2, max_length=100)
    destinataire_id: int
    zone_id: int


class ColisUpdate(BaseModel):
    """No statut, numero_suivi, client or date_creation here: they cannot be updated."""
    model_config = ConfigDict(extra="forbid")

    description: str | None = Field(default=None, min_length=3, max_length=500)
    poids: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    ville_destination: str | None = Field(default=None, min_length=2, max_length=100)
    destinataire_id: int | None = None
    zone_id: int | None = None
    priorite: PrioriteColis | None = None


class StatutUpdate(BaseModel):
    commentaire: str | None = Field(default=None, max_length=500)


class AffectationRequest(BaseModel):
    livreur_id: int


class HistoriqueResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    statut: StatutColis
    date_changement: datetime
    commentaire: str | None


class ColisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    numero_suivi: str
    description: str
    poids: Decimal
    statut: StatutColis
    priorite: PrioriteColis
    ville_destination: str
    date_creation: datetime
    chemin_preuve_livraison: str | None
    client_expediteur_id: int
    destinataire_id: int
    zone_id: int
    livreur_id: int | None
```

Notes:
- `poids: Decimal = Field(gt=0, decimal_places=2)`: strictly positive, max 2 decimals (`1.234` → 422). **Never use `float` for weights or money.**
- `ColisUpdate` has **no** `statut`, `numero_suivi`, `client_expediteur_id`, `date_creation`, and `extra="forbid"` makes sending them return **422**. The status only changes through the dedicated endpoint.

`app/modules/colis/exceptions.py`:

```python
from app.core.exceptions import (
    BusinessValidationException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
)
from app.modules.colis.enums import StatutColis


class ColisNotFound(NotFoundException):
    def __init__(self, ref):
        super().__init__(f"Parcel {ref} not found")


class InvalidTransition(ConflictException):
    def __init__(self, current: StatutColis):
        super().__init__(f"No transition allowed from status {current.value}")


class ColisNotModifiable(ConflictException):
    def __init__(self, reason: str):
        super().__init__(reason)


class LivreurNotAssigned(ForbiddenException):
    def __init__(self, livreur_id: int, colis_id: int):
        super().__init__(f"Driver {livreur_id} is not assigned to parcel {colis_id}")


class LivreurRequired(ConflictException):
    def __init__(self):
        super().__init__("A driver must be assigned before COLLECTE")


class LivreurOutOfZone(BusinessValidationException):
    def __init__(self, livreur_id: int, zone_id: int):
        super().__init__(f"Driver {livreur_id} does not belong to zone {zone_id}")


class ProofNotAllowed(ConflictException):
    def __init__(self):
        super().__init__("A proof can only be uploaded when the parcel is EN_TRANSIT")


class ProofMissing(BusinessValidationException):
    def __init__(self):
        super().__init__("A delivery proof is required before LIVRE")


class InvalidProofFile(BusinessValidationException):
    def __init__(self, reason: str):
        super().__init__(f"Invalid proof file: {reason}")
```

`app/modules/colis/tracking.py`:

```python
from datetime import date


def generate_numero_suivi(colis_id: int, today: date | None = None) -> str:
    """SL-<year>-<id on 6 digits>, e.g. SL-2026-000123.

    Built from the primary key, so it is unique by construction
    (the UNIQUE index on the column is the safety net).
    """
    year = (today or date.today()).year
    return f"SL-{year}-{colis_id:06d}"
```

`app/modules/colis/repository.py`:

```python
from sqlalchemy import exists, or_, select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis
from app.modules.historique.models import HistoriqueLivraison


class ColisRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, colis_id: int) -> Colis | None:
        return self.db.get(Colis, colis_id)

    def get_for_update(self, colis_id: int) -> Colis | None:
        # Row lock: two requests cannot change the same parcel at the same time.
        return self.db.scalar(select(Colis).where(Colis.id == colis_id).with_for_update())

    def get_by_numero(self, numero_suivi: str) -> Colis | None:
        return self.db.scalar(select(Colis).where(Colis.numero_suivi == numero_suivi))

    def add(self, colis: Colis) -> Colis:
        self.db.add(colis)
        self.db.flush()
        return colis

    def add_historique(self, colis_id: int, statut, commentaire: str | None) -> None:
        self.db.add(HistoriqueLivraison(colis_id=colis_id, statut=statut, commentaire=commentaire))

    def delete(self, colis: Colis) -> None:
        self.db.delete(colis)  # cascade removes its historique

    def search_query(self, *, statut=None, zone_id=None, ville=None, priorite=None,
                     livreur_id=None, client_id=None, keyword=None):
        stmt = select(Colis)
        if statut:
            stmt = stmt.where(Colis.statut == statut)
        if zone_id:
            stmt = stmt.where(Colis.zone_id == zone_id)
        if ville:
            stmt = stmt.where(Colis.ville_destination.ilike(f"%{ville}%"))
        if priorite:
            stmt = stmt.where(Colis.priorite == priorite)
        if livreur_id:
            stmt = stmt.where(Colis.livreur_id == livreur_id)
        if client_id:
            stmt = stmt.where(Colis.client_expediteur_id == client_id)
        if keyword:
            like = f"%{keyword}%"
            stmt = stmt.where(or_(Colis.numero_suivi.ilike(like),
                                  Colis.description.ilike(like),
                                  Colis.ville_destination.ilike(like)))
        return stmt

    def exists_where(self, *conditions) -> bool:
        return bool(self.db.scalar(select(exists().where(*conditions))))
```

`with_for_update()` locks the row until the transaction ends. If two requests try to advance the same parcel at the same time, the second waits, then sees the new status. (A good answer for "what about concurrency?")

`app/modules/colis/service.py` (the main contract):

```python
from abc import ABC, abstractmethod

from app.core.pagination import PageParams
from app.modules.colis.models import Colis
from app.modules.colis.schemas import ColisCreate, ColisUpdate


class ColisService(ABC):
    @abstractmethod
    def create(self, client_id: int, data: ColisCreate) -> Colis: ...

    @abstractmethod
    def get(self, colis_id: int) -> Colis: ...

    @abstractmethod
    def get_by_numero(self, numero_suivi: str) -> Colis: ...

    @abstractmethod
    def search(self, params: PageParams, **filters) -> tuple[list[Colis], int]: ...

    @abstractmethod
    def update(self, colis_id: int, data: ColisUpdate) -> Colis: ...

    @abstractmethod
    def delete(self, colis_id: int) -> None: ...

    @abstractmethod
    def assign(self, colis_id: int, livreur_id: int) -> Colis: ...

    @abstractmethod
    def unassign(self, colis_id: int) -> Colis: ...

    @abstractmethod
    def advance_status(self, colis_id: int, livreur_id: int, commentaire: str | None) -> Colis: ...

    @abstractmethod
    def upload_proof(self, colis_id: int, livreur_id: int, content: bytes) -> Colis: ...
```

The creation method (in `service_impl.py`, full file in Step 16):

```python
    def create(self, client_id: int, data: ColisCreate) -> Colis:
        self.clients.get(client_id)               # 404 if missing
        self.destinataires.get(data.destinataire_id)
        self.zones.get(data.zone_id)
        with transaction(self.db):
            colis = self.repo.add(Colis(**data.model_dump(), client_expediteur_id=client_id,
                                        statut=StatutColis.CREE, livreur_id=None))
            colis.numero_suivi = generate_numero_suivi(colis.id)   # id exists after flush
            self.repo.add_historique(colis.id, StatutColis.CREE, "Parcel created")
        return colis
```

✅ **Done when** `POST /clients/1/colis` returns 201 with `numero_suivi = "SL-2026-000001"`, `statut = CREE`, `livreur_id = null`, and `GET /colis/1/historique` shows one `CREE` line.

**Commit:** `feat(colis): parcel creation with tracking number and history`

---

## Step 16: Colis: life cycle and assignment

The full `app/modules/colis/service_impl.py`:

```python
from sqlalchemy.orm import Session

from app.core.database import transaction
from app.core.pagination import PageParams, paginate
from app.modules.clients.service import ClientExpediteurService
from app.modules.colis import storage
from app.modules.colis.enums import ASSIGNABLE_STATUTS, NEXT_STATUT, StatutColis
from app.modules.colis.exceptions import (
    ColisNotFound,
    ColisNotModifiable,
    InvalidTransition,
    LivreurNotAssigned,
    LivreurOutOfZone,
    LivreurRequired,
    ProofMissing,
    ProofNotAllowed,
)
from app.modules.colis.models import Colis
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import ColisCreate, ColisUpdate
from app.modules.colis.service import ColisService, ColisUsageService
from app.modules.colis.tracking import generate_numero_suivi
from app.modules.destinataires.service import DestinataireService
from app.modules.livreurs.service import LivreurService
from app.modules.zones.service import ZoneService

FIELDS_ONLY_WHEN_CREE = {"description", "poids", "ville_destination", "destinataire_id", "zone_id"}


class ColisServiceImpl(ColisService):
    def __init__(self, db: Session, repo: ColisRepository,
                 zone_service: ZoneService, livreur_service: LivreurService,
                 client_service: ClientExpediteurService,
                 destinataire_service: DestinataireService):
        self.db = db
        self.repo = repo
        # Other modules are reached through their SERVICES (abstract types), never their repos.
        self.zones = zone_service
        self.livreurs = livreur_service
        self.clients = client_service
        self.destinataires = destinataire_service

    # ---------- read ----------
    def get(self, colis_id: int) -> Colis:
        colis = self.repo.get(colis_id)
        if colis is None:
            raise ColisNotFound(colis_id)
        return colis

    def _get_locked(self, colis_id: int) -> Colis:
        colis = self.repo.get_for_update(colis_id)
        if colis is None:
            raise ColisNotFound(colis_id)
        return colis

    def get_by_numero(self, numero_suivi: str) -> Colis:
        colis = self.repo.get_by_numero(numero_suivi)
        if colis is None:
            raise ColisNotFound(numero_suivi)
        return colis

    def search(self, params: PageParams, **filters):
        stmt = self.repo.search_query(**filters)
        return paginate(self.db, stmt, params, {
            "date_creation": Colis.date_creation,
            "priorite": Colis.priorite,
            "statut": Colis.statut,
            "poids": Colis.poids,
            "ville": Colis.ville_destination,
        })

    # ---------- create ----------
    def create(self, client_id: int, data: ColisCreate) -> Colis:
        self.clients.get(client_id)               # 404 if missing
        self.destinataires.get(data.destinataire_id)
        self.zones.get(data.zone_id)
        with transaction(self.db):
            colis = self.repo.add(Colis(**data.model_dump(), client_expediteur_id=client_id,
                                        statut=StatutColis.CREE, livreur_id=None))
            colis.numero_suivi = generate_numero_suivi(colis.id)   # id exists after flush
            self.repo.add_historique(colis.id, StatutColis.CREE, "Parcel created")
        return colis

    # ---------- update / delete ----------
    def update(self, colis_id: int, data: ColisUpdate) -> Colis:
        changes = data.model_dump(exclude_unset=True)
        with transaction(self.db):
            colis = self._get_locked(colis_id)
            if colis.statut == StatutColis.LIVRE:
                raise ColisNotModifiable("A delivered parcel cannot be modified")
            if FIELDS_ONLY_WHEN_CREE & changes.keys() and colis.statut != StatutColis.CREE:
                raise ColisNotModifiable(
                    "description, poids, ville, destinataire and zone can only change at CREE")
            if "destinataire_id" in changes:
                self.destinataires.get(changes["destinataire_id"])
            zone_changed = "zone_id" in changes and changes["zone_id"] != colis.zone_id
            if zone_changed:
                self.zones.get(changes["zone_id"])
            for field, value in changes.items():
                setattr(colis, field, value)
            if zone_changed and colis.livreur_id is not None:
                self._unassign(colis, reason="zone changed")
        return colis

    def delete(self, colis_id: int) -> None:
        with transaction(self.db):
            colis = self._get_locked(colis_id)
            if colis.statut != StatutColis.CREE:
                raise ColisNotModifiable("Only a parcel at CREE can be deleted")
            path = colis.chemin_preuve_livraison
            self.repo.delete(colis)   # history is deleted by cascade
        storage.delete_file(path)

    # ---------- assignment ----------
    def assign(self, colis_id: int, livreur_id: int) -> Colis:
        with transaction(self.db):
            colis = self._get_locked(colis_id)
            if colis.statut not in ASSIGNABLE_STATUTS:
                raise ColisNotModifiable(f"Cannot assign a parcel at status {colis.statut.value}")
            livreur = self.livreurs.get(livreur_id)
            if livreur.zone_id != colis.zone_id:
                raise LivreurOutOfZone(livreur_id, colis.zone_id)
            colis.livreur_id = livreur_id
            self.repo.add_historique(colis.id, colis.statut, f"Assigned to driver {livreur_id}")
        return colis

    def unassign(self, colis_id: int) -> Colis:
        with transaction(self.db):
            colis = self._get_locked(colis_id)
            if colis.statut not in ASSIGNABLE_STATUTS:
                raise ColisNotModifiable(f"Cannot unassign a parcel at status {colis.statut.value}")
            if colis.livreur_id is None:
                raise ColisNotModifiable("This parcel has no driver")
            self._unassign(colis, reason="manual")
        return colis

    def _unassign(self, colis: Colis, reason: str) -> None:
        old = colis.livreur_id
        colis.livreur_id = None
        self.repo.add_historique(colis.id, colis.statut,
                                 f"Assignment of driver {old} cancelled ({reason})")

    # ---------- lifecycle ----------
    def advance_status(self, colis_id: int, livreur_id: int, commentaire: str | None) -> Colis:
        with transaction(self.db):
            colis = self._get_locked(colis_id)
            next_statut = NEXT_STATUT.get(colis.statut)
            if next_statut is None:                       # already LIVRE
                raise InvalidTransition(colis.statut)
            if colis.livreur_id is None:
                raise LivreurRequired()
            if colis.livreur_id != livreur_id:
                raise LivreurNotAssigned(livreur_id, colis.id)
            if next_statut == StatutColis.LIVRE and not colis.chemin_preuve_livraison:
                raise ProofMissing()
            colis.statut = next_statut
            self.repo.add_historique(colis.id, next_statut, commentaire)
        return colis

    def upload_proof(self, colis_id: int, livreur_id: int, content: bytes) -> Colis:
        colis = self.get(colis_id)
        if colis.livreur_id != livreur_id:
            raise LivreurNotAssigned(livreur_id, colis.id)
        if colis.statut != StatutColis.EN_TRANSIT:
            raise ProofNotAllowed()
        new_path = storage.save_proof(colis.id, content)   # validates type + size
        old_path = colis.chemin_preuve_livraison
        try:
            with transaction(self.db):
                colis.chemin_preuve_livraison = new_path
        except Exception:
            storage.delete_file(new_path)   # DB failed: do not leave an orphan file
            raise
        storage.delete_file(old_path)       # new proof replaces the old one
        return colis
```

How the life cycle works: **a transition map, not a chain of if/else**:

```python
NEXT_STATUT = {CREE: COLLECTE, COLLECTE: EN_STOCK, EN_STOCK: EN_TRANSIT, EN_TRANSIT: LIVRE}
```

The driver does not choose the next status: they only say "advance". The map decides. So **skipping or going back is impossible by design**. The checks run in this order:

1. parcel exists → else **404**
2. a next status exists (not LIVRE) → else **409** `InvalidTransition`
3. a driver is assigned → else **409** `LivreurRequired` (this covers "COLLECTE requires a driver")
4. the caller is that driver → else **403** `LivreurNotAssigned`
5. if next is LIVRE, a proof exists → else **422** `ProofMissing`
6. change the status + add a history line **in the same transaction**

Assignment rules: status in `{CREE, COLLECTE, EN_STOCK}` (else 409), driver exists (404), driver zone == parcel zone (else **422** `LivreurOutOfZone`). Reassignment is the same call with another driver. Changing the parcel's zone while it is assigned **cancels the assignment** (`_unassign`) and writes a history line.

✅ **Done when** this scenario works in Swagger: create → advance without driver (409) → assign driver of another zone (422) → assign right driver → advance as another driver (403) → advance ×3 → `EN_TRANSIT`.

**Commit:** `feat(colis): status life cycle and zone-based assignment`

---

## Step 17: Colis: delivery proof upload

`app/modules/colis/storage.py`:

```python
from pathlib import Path
from uuid import uuid4

from app.core.config import settings
from app.modules.colis.exceptions import InvalidProofFile

# Check the real file bytes ("magic numbers"), not only the name or the Content-Type.
SIGNATURES = {
    b"\xff\xd8\xff": ".jpg",
    b"\x89PNG\r\n\x1a\n": ".png",
    b"%PDF-": ".pdf",
}


def detect_extension(content: bytes) -> str:
    for magic, ext in SIGNATURES.items():
        if content.startswith(magic):
            return ext
    raise InvalidProofFile("only JPEG, PNG or PDF files are accepted")


def validate_proof(content: bytes) -> str:
    if not content:
        raise InvalidProofFile("the file is empty")
    max_bytes = settings.MAX_PROOF_SIZE_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise InvalidProofFile(f"the file is larger than {settings.MAX_PROOF_SIZE_MB} MB")
    return detect_extension(content)


def save_proof(colis_id: int, content: bytes) -> str:
    ext = validate_proof(content)
    folder = Path(settings.UPLOAD_DIR) / str(colis_id)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{uuid4().hex}{ext}"
    path.write_bytes(content)
    return path.as_posix()


def delete_file(path: str | None) -> None:
    if path:
        Path(path).unlink(missing_ok=True)
```

- Type check uses the **file's first bytes** (magic numbers): a `.exe` renamed to `.png` is refused.
- Max 5 MB (from `.env`) → **422**.
- Only at `EN_TRANSIT` (→ **409**), only by the assigned driver (→ **403**).
- A new upload **replaces** the old one: the old file is deleted **after** the DB commit. If the DB fails, the new file is deleted, so no orphan files are left.
- The `uploads/` folder is in `.gitignore`.

The endpoint uses `UploadFile` (needs `python-multipart`):

```python
@livreurs_router.put("/{colis_id}/preuve", response_model=ColisResponse)
async def upload_proof(livreur_id: int, colis_id: int, service: ColisServiceDep,
                       file: UploadFile = File(...)):
    content = await file.read()
    return ColisMapper.to_response(service.upload_proof(colis_id, livreur_id, content))
```

✅ **Done when** a `.txt` → 422, a 6 MB PDF → 422, a PNG at COLLECTE → 409, a PNG at EN_TRANSIT → 200, then `LIVRE` works, and `LIVRE` without proof → 422.

**Commit:** `feat(colis): delivery proof upload and validation`

---

## Step 18: History and atomicity

What writes a history line:

| Operation | `statut` in the line | `commentaire` |
|---|---|---|
| creation | CREE | "Parcel created" |
| status change | the new status | driver's optional comment |
| assignment | current status | "Assigned to driver X" |
| assignment cancelled | current status | "Assignment of driver X cancelled (reason)" |

Rules and how the code enforces them:
- **Same transaction**: every write + its history line is inside one `with transaction(self.db):` → one `COMMIT`, or a `ROLLBACK` of everything.
- **Not modifiable / not deletable**: there is **no** update or delete endpoint for history, and no such method in any repository. The only delete is the cascade when a `CREE` parcel is deleted.
- **Read**: `GET /colis/{id}/historique` (manager) and `GET /suivi/{numero_suivi}` (recipient).

Prove the rollback with a test: make `add_historique` raise, call "advance", then check the status did **not** change:

```python
def test_status_change_is_rolled_back_if_history_fails(client, monkeypatch):
    # ... create a parcel and assign driver 1 first ...
    from app.modules.colis.repository import ColisRepository

    def boom(*args, **kwargs):
        raise RuntimeError("db down")

    monkeypatch.setattr(ColisRepository, "add_historique", boom)
    r = client.post(f"/livreurs/1/colis/{colis_id}/statut")
    assert r.status_code == 500 and "db down" not in r.text   # no technical detail leaked
    monkeypatch.undo()
    assert client.get(f"/colis/{colis_id}").json()["statut"] == "CREE"
```

(Create the `TestClient` with `raise_server_exceptions=False` for this test so you get the 500 response instead of the exception.)

✅ **Done when** the history of a delivered parcel shows: CREE, CREE (assigned), COLLECTE, EN_STOCK, EN_TRANSIT, LIVRE, and the rollback test passes.

---

## Step 19: Search, filters, sort and pagination

All lists use `PageParams` (`page`, `size`, `sort_by`, `order`) and return `Page[...]`. Filters are **query parameters**:

```text
GET /colis?statut=EN_TRANSIT&zone_id=1&ville=casa&priorite=HAUTE&livreur_id=3&q=SL-2026&sort_by=date_creation&order=desc&page=1&size=10
```

The repository builds the query step by step (`search_query` in Step 15). The service applies sort and pagination with `paginate()` and a **whitelist** of sortable columns (`date_creation, priorite, statut, poids, ville`).

Response:

```json
{ "items": [ ... ], "total": 42, "page": 1, "size": 10, "pages": 5 }
```

Do the same for zones, drivers, clients, recipients (`?search=` keyword).

✅ **Done when** `size=1` returns `pages = total`, `sort_by=poids&order=desc` puts the heaviest first, and every filter changes `total`.

**Commit:** `feat(colis): search, filters, sort and pagination`

---

## Step 20: Colis routers and the endpoint list

`app/modules/colis/mapper.py`:

```python
from app.modules.colis.models import Colis
from app.modules.colis.schemas import ColisResponse, HistoriqueResponse


class ColisMapper:
    @staticmethod
    def to_response(colis: Colis) -> ColisResponse:
        return ColisResponse.model_validate(colis)

    @staticmethod
    def to_historique(colis: Colis) -> list[HistoriqueResponse]:
        return [HistoriqueResponse.model_validate(h) for h in colis.historique]
```

`app/modules/colis/dependencies.py`:

```python
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.clients.dependencies import get_clients_service
from app.modules.clients.service import ClientExpediteurService
from app.modules.colis.repository import ColisRepository
from app.modules.colis.service import ColisService
from app.modules.colis.service_impl import ColisServiceImpl
from app.modules.destinataires.dependencies import get_destinataires_service
from app.modules.destinataires.service import DestinataireService
from app.modules.livreurs.dependencies import get_livreurs_service
from app.modules.livreurs.service import LivreurService
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.service import ZoneService


def get_colis_service(
    db: Annotated[Session, Depends(get_db)],
    zone_service: Annotated[ZoneService, Depends(get_zone_service)],
    livreur_service: Annotated[LivreurService, Depends(get_livreurs_service)],
    client_service: Annotated[ClientExpediteurService, Depends(get_clients_service)],
    destinataire_service: Annotated[DestinataireService, Depends(get_destinataires_service)],
) -> ColisService:
    # FastAPI caches get_db per request, so every service shares the SAME session.
    return ColisServiceImpl(db, ColisRepository(db), zone_service, livreur_service,
                            client_service, destinataire_service)


ColisServiceDep = Annotated[ColisService, Depends(get_colis_service)]
```

`app/modules/colis/router.py`: one router per actor (the actor id is in the URL, no authentication in this part):

```python
from typing import Annotated

from fastapi import APIRouter, Depends, File, Query, UploadFile, status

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
)

PageDep = Annotated[PageParams, Depends(page_params)]

# ----- client expediteur -----
clients_router = APIRouter(prefix="/clients/{client_id}/colis", tags=["Client expediteur"])


@clients_router.post("", response_model=ColisResponse, status_code=status.HTTP_201_CREATED)
def create_colis(client_id: int, data: ColisCreate, service: ColisServiceDep):
    return ColisMapper.to_response(service.create(client_id, data))


@clients_router.get("", response_model=Page[ColisResponse])
def list_client_colis(client_id: int, service: ColisServiceDep, params: PageDep,
                      statut: StatutColis | None = None):
    items, total = service.search(params, client_id=client_id, statut=statut)
    return build_page([ColisMapper.to_response(c) for c in items], total, params)


# ----- destinataire (public tracking) -----
suivi_router = APIRouter(prefix="/suivi", tags=["Destinataire"])


@suivi_router.get("/{numero_suivi}", response_model=list[HistoriqueResponse])
def track(numero_suivi: str, service: ColisServiceDep):
    return ColisMapper.to_historique(service.get_by_numero(numero_suivi))


# ----- livreur -----
livreurs_router = APIRouter(prefix="/livreurs/{livreur_id}/colis", tags=["Livreur"])


@livreurs_router.get("", response_model=Page[ColisResponse])
def list_livreur_colis(livreur_id: int, service: ColisServiceDep, params: PageDep,
                       priorite: PrioriteColis | None = None, zone_id: int | None = None,
                       ville: str | None = None):
    items, total = service.search(params, livreur_id=livreur_id, priorite=priorite,
                                  zone_id=zone_id, ville=ville)
    return build_page([ColisMapper.to_response(c) for c in items], total, params)


@livreurs_router.post("/{colis_id}/statut", response_model=ColisResponse)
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
router = APIRouter(prefix="/colis", tags=["Gestionnaire - colis"])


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
```

### Endpoint list

| Actor | Method | URL | Code |
|---|---|---|---|
| Manager | POST/GET/GET/PATCH/DELETE | `/zones`, `/zones/{id}` | 201/200/200/200/204 |
| Manager | same CRUD | `/livreurs`, `/clients`, `/destinataires` | |
| Client | POST | `/clients/{client_id}/colis` | 201 |
| Client | GET | `/clients/{client_id}/colis?statut=` | 200 |
| Recipient | GET | `/suivi/{numero_suivi}` | 200 |
| Driver | GET | `/livreurs/{livreur_id}/colis?priorite=&zone_id=&ville=` | 200 |
| Driver | POST | `/livreurs/{livreur_id}/colis/{colis_id}/statut` | 200 |
| Driver | PUT | `/livreurs/{livreur_id}/colis/{colis_id}/preuve` (multipart) | 200 |
| Manager | GET | `/colis?statut=&zone_id=&ville=&priorite=&livreur_id=&q=` | 200 |
| Manager | GET | `/colis/{id}`, `/colis/{id}/historique` | 200 |
| Manager | PATCH / DELETE | `/colis/{id}` | 200 / 204 |
| Manager | PUT / DELETE | `/colis/{id}/affectation` | 200 |

Careful: `/livreurs/{livreur_id}/colis` (driver's parcels) and the livreurs CRUD `/livreurs/{id}` live in different routers. That is fine because the paths are different.

✅ **Done when** `/docs` shows all endpoints grouped by tags (Zones, Livreur, Client expediteur, Destinataire, Gestionnaire - colis).

---

## Step 21: Tests

`tests/conftest.py`: a separate test database, fresh tables for each test, `get_db` overridden:

```python
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import get_db
from app.main import app
from app.models import Base

TEST_DB_URL = "postgresql+psycopg://sdms:sdms@localhost:5432/sdms_test"
engine = create_engine(TEST_DB_URL)
TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
```

`tests/test_zones.py`:

```python
def test_create_zone(client):
    r = client.post("/zones", json={"nom": "Casa Nord", "code_postal": "20000"})
    assert r.status_code == 201
    assert r.json()["code_postal"] == "20000"


def test_duplicate_code_postal_returns_409(client):
    client.post("/zones", json={"nom": "Casa Nord", "code_postal": "20000"})
    r = client.post("/zones", json={"nom": "Casa Sud", "code_postal": "20000"})
    assert r.status_code == 409
    assert r.json()["error"] == "CONFLICT"


def test_unknown_parcel_returns_404(client):
    r = client.get("/colis/999")
    assert r.status_code == 404
```

```powershell
pytest -q
```

Minimum tests to write (one per rule is ideal): duplicate postal code/email (409), weight ≤ 0 or 3 decimals (422), each forbidden transition (409), wrong driver (403), driver out of zone (422), proof outside EN_TRANSIT (409), bad file (422), LIVRE without proof (422), zone change cancels assignment, delete only at CREE, rollback test, pagination totals.

✅ **Done when** `pytest -q` is all green.

**Commit:** `test: business rules and error codes`

---

# Part D: Business rules checklist (with HTTP codes)

Tick each line when it is coded **and** tested.

### Reference data
- [ ] Zone `code_postal` already used → **409**
- [ ] Client `email` already used → **409**
- [ ] Zone, driver, client or recipient linked to a parcel cannot be deleted → **409**
- [ ] Zone that has drivers cannot be deleted → **409**
- [ ] Driver zone change only if the driver has no undelivered parcel → **409**
- [ ] Any unknown id → **404**

### Parcel creation
- [ ] Client, recipient, zone must exist → **404**
- [ ] Weight is Decimal > 0, max 2 decimals → **422**
- [ ] Tracking number auto, unique, never modifiable (`SL-2026-000123`)
- [ ] Created at `CREE`, without driver, with a history line

### Life cycle
- [ ] Only `CREE → COLLECTE → EN_STOCK → EN_TRANSIT → LIVRE`, no skip, no going back → **409**
- [ ] Advancing from `LIVRE` → **409**
- [ ] `COLLECTE` needs an assigned driver → **409**
- [ ] Only the assigned driver advances the status → **403**
- [ ] Optional comment saved in the history
- [ ] `LIVRE` needs a proof → **422**

### Proof
- [ ] Only at `EN_TRANSIT` → **409**
- [ ] Only by the assigned driver → **403**
- [ ] JPEG / PNG / PDF only, max 5 MB, not empty → **422**
- [ ] A new upload replaces the old one (old file deleted)

### Assignment
- [ ] Only to a driver of the parcel's zone → **422**
- [ ] Only at `CREE`, `COLLECTE`, `EN_STOCK` → **409**
- [ ] Reassignment and cancellation write a history line (current status + driver in the comment)

### Update and delete
- [ ] Description, weight, city, recipient, zone: only at `CREE` → **409**
- [ ] Priority: until delivery; `LIVRE` parcel not modifiable → **409**
- [ ] Status, tracking number, client, creation date cannot be sent in an update → **422**
- [ ] Changing the zone of an assigned parcel cancels the assignment (+ history)
- [ ] Delete only at `CREE`, together with its history → **409** otherwise

### History and atomicity
- [ ] Creation, status change, assignment, cancellation → one history line each
- [ ] Operation + history line in the same transaction (rollback test passes)
- [ ] No endpoint to edit or delete history

### Errors
- [ ] One error format everywhere (`status, error, message, details, path, timestamp`)
- [ ] Pydantic validation errors use the same format (422)
- [ ] Unexpected errors: 500, generic message, full stack trace in the logs only

---

# Part E: Jira and GitHub workflow

### Jira

Create a **Scrum** project `SDMS` with a sprint "14/12 → 18/12".

**Epics → user stories (examples, write them as "As a ... I want ... so that ...")**

| Epic | User stories |
|---|---|
| SDMS-E1 Setup & architecture | Project setup, venv, requirements · PostgreSQL install + .env · Core (DB, logs, exceptions, handlers, pagination) · Alembic initial migration |
| SDMS-E2 Reference data (Manager) | CRUD zones · CRUD drivers · CRUD clients · CRUD recipients · Keyword search |
| SDMS-E3 Parcel creation (Client) | Create a delivery request · List my parcels (in progress / delivered, filters, pagination) |
| SDMS-E4 Life cycle (Driver) | List my assigned parcels · Advance status with comment · Upload delivery proof |
| SDMS-E5 Parcel management (Manager) | Assign / reassign · Edit / delete parcel · Change priority · Filter, sort, paginate · View full history |
| SDMS-E6 Tracking (Recipient) | Track a parcel by tracking number |
| SDMS-E7 Quality & delivery | Tests · README + ER diagram · Swagger docs · Presentation |

For each story, add **acceptance criteria** (copy the matching lines from Part D) and split it into sub-tasks (model, schema, repository, service, router, test).

Columns: **To Do → In Progress → Code Review → Done**. Move cards every day: the jury looks at the board history.

### GitHub

- Branches: `main` (stable) ← `develop` ← `feature/SDMS-12-colis-lifecycle`.
- Put the **Jira key in the branch name and the commit message**, so Jira links them automatically.
- Commit messages (Conventional Commits):
  ```text
  feat(colis): SDMS-12 add status transition map
  fix(colis): SDMS-14 reject proof outside EN_TRANSIT
  test(colis): SDMS-15 rollback when history insert fails
  chore: SDMS-2 add .env.example and settings
  docs: SDMS-30 README with ER diagram
  ```
- One **pull request per feature** into `develop`, with a short description and the Jira link. Merge, then delete the branch. At the end, merge `develop` → `main` and tag `v1.0.0`.
- Small commits often. The jury checks that the history is not "one big commit on the last day".

```powershell
git checkout -b develop
git push -u origin develop
git checkout -b feature/SDMS-5-zones-crud
# ... work ...
git add .
git commit -m "feat(zones): SDMS-5 CRUD with unique postal code"
git push -u origin feature/SDMS-5-zones-crud
# open the PR on GitHub → develop
```

**README.md** must have: description, stack, how to install and run (Steps 2–9 in short), `.env.example`, ER diagram, life cycle diagram, endpoint table, error format, how to run tests.

---

# Part F: Presentation (30 min)

### 1. Demo (10 min): prepare the data before, follow a script

Before: `alembic downgrade base && alembic upgrade head`, then create with Swagger (or a seed script): 2 zones, 2 drivers (one per zone), 1 client, 1 recipient. Keep a small PNG and a `.txt` file ready.

Script (show both the happy path **and** errors):
1. Client creates a parcel → 201, show `SL-2026-000001`, `CREE`.
2. Weight `-1` → 422 (standard error format).
3. Driver tries to advance → 409 (no driver).
4. Manager assigns driver from the other zone → 422; right driver → 200.
5. Another driver advances → 403; right driver advances with comment → `COLLECTE`.
6. Manager edits the description → 409; edits priority → 200.
7. Advance to `EN_TRANSIT`; try `LIVRE` → 422 (no proof).
8. Upload `.txt` → 422; upload PNG → 200; `LIVRE` → 200.
9. Recipient tracks by number → full history.
10. Manager list: filters + sort + pagination.
11. Delete a zone used by drivers → 409.

### 2. Code (10 min)

Show in this order: folder tree → `core/exceptions.py` + `exception_handlers.py` → zones module top to bottom (router → dependencies → service (abstract) → service_impl → repository) → `NEXT_STATUT` + `advance_status` → `transaction()` → models + ER diagram + Alembic migration file.

### 3. Role play (5 min)

You may be asked to add a small change live, for example a new status, a new filter, or a new rule. Practise these:
- **Add a status `RETOURNE` after EN_TRANSIT**: add it to the enum, `NEXT_STATUT` (or a second allowed map), make a new Alembic migration (`ALTER TYPE statut_colis ADD VALUE 'RETOURNE'`), add a test.
- **New filter by recipient**: one parameter in the router, one `where` in `search_query`.
- **Max weight 30 kg**: `Field(gt=0, le=30)` in `ColisCreate` and `ColisUpdate`.

### 4. Likely questions and short answers

| Question | Answer |
|---|---|
| Why an abstract service class? | Routers depend on the contract, not the implementation (Dependency Inversion). I can swap the implementation, for example a fake in tests, without touching routers. |
| What does `Depends()` do? | FastAPI builds the objects for each request: session → repository → service. `get_db` is cached per request, so all services share the same session and the same transaction. |
| Why no business logic in the router or the repository? | Single Responsibility. The router does HTTP, the repository does SQL. Rules in one place are easier to test and change. |
| How do modules talk to each other? | Through their abstract services (`ColisServiceImpl` receives `ZoneService`, `LivreurService`...). To avoid a cycle I added a small `ColisUsageService` (Interface Segregation). |
| How do you guarantee atomicity? | `with transaction(db):` → the operation and the history line are in one transaction; any exception → `rollback`. I have a test that proves it. |
| What if two drivers advance the same parcel at once? | `SELECT ... FOR UPDATE` locks the row; the second request waits, then sees the new status. |
| `flush()` vs `commit()`? | `flush` sends SQL and gives me the id, still inside the transaction; `commit` makes it permanent. |
| Why Decimal and not float? | Float cannot represent 0.1 exactly; Decimal is exact. Two decimals are enforced by Pydantic and `NUMERIC(10,2)`. |
| How is the tracking number unique? | It is built from the primary key, and there is a UNIQUE index as a safety net. |
| Why Alembic? Why not `create_all`? | Versioned, reversible schema changes, the same on every machine. `create_all` cannot change an existing table. |
| How do you check the file type? | By the first bytes (magic numbers), not the name, plus a 5 MB limit. |
| 409 vs 422 vs 403? | 409 = conflicts with the current state of the resource; 422 = the data is understood but breaks a rule; 403 = you are not allowed (not the assigned driver). |
| Why does a 500 not show the error? | Security: no stack traces or SQL to the client. It is logged on the server. |
| `PATCH` vs `PUT`? | PATCH = partial update (`exclude_unset=True`); PUT = replace (used for the proof and the assignment). |
| What is a mapper for? | Converts between ORM objects and Pydantic DTOs, so the API never exposes the table directly. |
| What would you add next? | Authentication (JWT + roles), a seed script, CI with GitHub Actions. |

---

# Part G: Self-check against the evaluation criteria

| Criterion | What the jury looks for | Where in this guide | ☐ |
|---|---|---|---|
| Code quality and modular structure | 9 files per module, core module, no logic in router/repository | Steps 6, 13 | ☐ |
| OOP and SOLID | classes for services/repos/mappers/exceptions, SOLID explained | Step 13 (SOLID list) | ☐ |
| Abstract classes and dependency injection | `ABC` services, `Depends()` returns the abstract type | Steps 13, 14, 20 | ☐ |
| DB model and Alembic | correct FKs, unique, enums, check constraint; migration up/down works | Steps 10–12 | ☐ |
| Zones, drivers, clients, recipients | full CRUD + rules | Steps 13–14 | ☐ |
| Parcel life cycle | transition map, driver checks | Step 16 | ☐ |
| Assignment by zone | 422 out of zone, allowed statuses only | Step 16 | ☐ |
| Delivery proof | EN_TRANSIT only, type/size, replace, required for LIVRE | Step 17 | ☐ |
| History and atomicity | one line per event, same transaction, rollback test | Step 18 | ☐ |
| Custom business exceptions | `SDMSException` tree, per-module exceptions | Steps 8.2, 13, 15 | ☐ |
| Global handlers, consistent errors and codes | one error format, 500 hidden, correct codes | Step 8.3, Part D | ☐ |
| Pagination, search, filters, sort | one page format, whitelist sort | Steps 8.4, 19 | ☐ |
| GitHub and Jira | branches, PRs, Jira keys, regular commits, board up to date | Part E | ☐ |

Final checks before the presentation:
- [ ] `git clone` into a new folder → follow the README → the app runs. (Proves the README is right.)
- [ ] `alembic downgrade base && alembic upgrade head` works.
- [ ] `pytest -q` is green.
- [ ] `.env` is **not** on GitHub; `.env.example` is.
- [ ] Jira: all stories in Done, sprint closed.
- [ ] Demo data and files ready, Swagger open, PostgreSQL service running.
