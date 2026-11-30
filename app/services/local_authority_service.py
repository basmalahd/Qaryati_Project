from sqlalchemy.orm import Session

from app.core.errors import ConflictError
from app.models.local_authority import LocalAuthority
from app.models.user import User
from app.repositories.local_authority_repository import LocalAuthorityRepository
from app.schemas.local_authority import LocalAuthorityCreate
from app.services.audit_service import AuditService


class LocalAuthorityService:
    """Business rules for local authorities. One public method = one transaction."""

    def __init__(self, db: Session):
        self.db = db
        self.repo = LocalAuthorityRepository(db)
        self.audit = AuditService(db)

    def list_all(self) -> list[LocalAuthority]:
        return self.repo.list_all()

    def create(self, data: LocalAuthorityCreate, actor: User) -> LocalAuthority:
        if self.repo.get_by_name_ar(data.name_ar):
            raise ConflictError(
                "A local authority with this name already exists",
                [{"field": "name_ar", "message": "already in use"}],
            )
        authority = self.repo.add(LocalAuthority(**data.model_dump()))
        self.audit.record(
            actor,
            "create",
            "local_authority",
            authority.id,
            {
                "after": {
                    "name_ar": authority.name_ar,
                    "name_en": authority.name_en,
                    "authority_type": authority.authority_type,
                }
            },
        )
        self.db.commit()
        self.db.refresh(authority)
        return authority
