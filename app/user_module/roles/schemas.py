# python
from typing import Optional
from pydantic import BaseModel, constr

class RoleCreate(BaseModel):
    name: constr(min_length=1, max_length=50)
    description: Optional[str] = None
    status : bool

    model_config = {
        "extra": "forbid"
    }

class RoleRead(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    status : bool

    model_config = {
        "from_attributes": True
    }