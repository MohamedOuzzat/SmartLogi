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
