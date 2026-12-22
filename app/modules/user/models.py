from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    email: Mapped[str] = mapped_column(String,unique=True,nullable=False)

    password_hash: Mapped[str] = mapped_column(String,nullable=False)

    role: Mapped[str] = mapped_column(String,nullable=False)

    livreur_id: Mapped[int | None] = mapped_column(ForeignKey("livreurs.id"),nullable=True)

    client_id: Mapped[int | None] = mapped_column(ForeignKey("clients_expediteurs.id"), nullable=True)