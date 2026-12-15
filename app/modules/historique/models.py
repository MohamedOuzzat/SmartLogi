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
