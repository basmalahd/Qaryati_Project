from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class LocalAuthority(Base):
    """The local body a village belongs to (municipality, village council, ...)."""

    __tablename__ = "local_authorities"
    __table_args__ = (
        CheckConstraint(
            "authority_type IN ('municipality','village_council','joint_services_council','other')",
            name="ck_local_authorities_type",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name_ar: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    name_en: Mapped[str | None] = mapped_column(String(150))
    authority_type: Mapped[str] = mapped_column(String(30), nullable=False)
