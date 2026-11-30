from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints

AuthorityType = Literal[
    "municipality", "village_council", "joint_services_council", "other"
]
Name150 = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)
]


class LocalAuthorityCreate(BaseModel):
    name_ar: Name150
    name_en: Name150 | None = None
    authority_type: AuthorityType = "municipality"


class LocalAuthorityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name_ar: str
    name_en: str | None
    authority_type: str
