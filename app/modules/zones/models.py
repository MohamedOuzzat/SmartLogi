from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Zone(Base):
    __tablename__ = "zones"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    code_postal: Mapped[str] = mapped_column(String(10), unique=True, index=True)

    livreurs: Mapped[list["Livreur"]] = relationship(back_populates="zone")  # noqa: F821
