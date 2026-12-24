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
    compte: Mapped["Utilisateur | None"] = relationship(  # noqa: F821
        back_populates="livreur", uselist=False, passive_deletes="all")
