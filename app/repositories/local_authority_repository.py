from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.local_authority import LocalAuthority


class LocalAuthorityRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, authority_id: int) -> LocalAuthority | None:
        return self.db.get(LocalAuthority, authority_id)

    def get_by_name_ar(self, name_ar: str) -> LocalAuthority | None:
        return self.db.scalar(
            select(LocalAuthority).where(LocalAuthority.name_ar == name_ar)
        )

    def list_all(self) -> list[LocalAuthority]:
        return list(
            self.db.scalars(select(LocalAuthority).order_by(LocalAuthority.name_ar))
        )

    def add(self, authority: LocalAuthority) -> LocalAuthority:
        self.db.add(authority)
        self.db.flush()
        return authority
