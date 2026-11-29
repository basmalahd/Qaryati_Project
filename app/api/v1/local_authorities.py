from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.user import Role, User
from app.schemas.local_authority import LocalAuthorityCreate, LocalAuthorityRead
from app.services.local_authority_service import LocalAuthorityService

router = APIRouter(prefix="/local-authorities", tags=["local authorities"])


@router.get("", response_model=list[LocalAuthorityRead])
def list_local_authorities(
    db: Session = Depends(get_db), _user: User = Depends(get_current_user)
):
    return LocalAuthorityService(db).list_all()


@router.post("", response_model=LocalAuthorityRead, status_code=status.HTTP_201_CREATED)
def create_local_authority(
    body: LocalAuthorityCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(Role.ADMIN)),
):
    return LocalAuthorityService(db).create(body, admin)
