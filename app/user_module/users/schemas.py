# python
from typing import Optional
from pydantic import BaseModel, constr, EmailStr


class UserCreate(BaseModel):
    username: constr(min_length=3, max_length=50)
    password: str
    email: constr(min_length=8)
    pincode: constr(min_length=8)
    roles: Optional[list[int]] = []

    model_config = {
        "extra": "forbid"
    }

class UserRead(BaseModel):
    id: int
    username: str

    model_config = {
        "from_attributes": True
    }

class UserInDB(UserRead):
    hashed_password: str

    model_config = {
        "from_attributes": True
    }


class UserUpdate(BaseModel):
    username: Optional[constr(min_length=3, max_length=50)]
    password: Optional[constr(min_length=8)]
    email: Optional[EmailStr]
    pincode: Optional[constr(min_length=8)]

    model_config = {"extra": "forbid"}  # forbid extra fields