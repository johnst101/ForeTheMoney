from pydantic import BaseModel, EmailStr, Field

PASSWORD_MIN_LENGTH = 10
PASSWORD_MAX_LENGTH = 64

# UserCreate
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=PASSWORD_MIN_LENGTH,
        max_length=PASSWORD_MAX_LENGTH
    )
    first_name: str
    last_name: str
    
# UserUpdate
class UserUpdate(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str

# UserLogin
class UserLogin(BaseModel):
    email: EmailStr
    password: str # purposefully not adding min/max length constraints to throw 401 instead of 422 on failure

# UserResponse
class UserResponse(BaseModel):
    id: int
    email: EmailStr
    first_name: str
    last_name: str

    class Config:
        from_attributes = True

class UserLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
    class Config:
        from_attributes = True