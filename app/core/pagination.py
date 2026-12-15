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
