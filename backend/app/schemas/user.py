from pydantic import BaseModel, EmailStr, Field, StringConstraints
from typing import Annotated

PASSWORD_MIN_LENGTH = 10
PASSWORD_MAX_LENGTH = 64

PasswordStr = Annotated[
    str,
    Field(
        min_length=PASSWORD_MIN_LENGTH,
        max_length=PASSWORD_MAX_LENGTH
    )
]

NonBlankStr = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1)
]

# UserCreate
class UserCreate(BaseModel):
    email: EmailStr
    password: PasswordStr
    first_name: NonBlankStr
    last_name: NonBlankStr
    
# UserUpdate
class UserUpdate(BaseModel):
    email: EmailStr
    first_name: NonBlankStr
    last_name: NonBlankStr

# UserLogin
class UserLogin(BaseModel):
    email: EmailStr
    password: str # purposefully not adding min/max length constraints to throw 401 instead of 422 on failure

# UserResponse
class UserResponse(BaseModel):
    id: int
    email: EmailStr
    first_name: NonBlankStr
    last_name: NonBlankStr

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True

class UserLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
    class Config:
        from_attributes = True
        arbitrary_types_allowed = True