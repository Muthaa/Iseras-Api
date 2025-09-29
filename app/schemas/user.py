from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# class UserCreate(BaseModel):
#     username: str
#     email: EmailStr
#     password: str

# class UserOut(BaseModel):
#     id: str
#     username: str
#     email: EmailStr

#     class Config:
#         from_attributes = True

# class UserBase(BaseModel):
#     id: str
#     username: str
#     email: EmailStr
#     role: str
    
# class Token(BaseModel):
#     access_token: str
#     token_type: str
#     user: UserBase

# class UserRead(BaseModel):
#     id: str
#     username: str
#     email: str
#     role_id: Optional[str]
#     role: Optional[str]
#     created_at: datetime

#     class Config:
#         from_attributes = True


from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    id: str
    username: str
    email: EmailStr
    role_id: Optional[str] = None
    role: Optional[str] = None  # role name for convenience

    class Config:
        from_attributes = True

    # username: str = Field(..., min_length=3, max_length=60)

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)
    role_name: Optional[str] = None  # default role assignment if not provided

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=60)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=6)
    role_name: Optional[str] = None

class UserOut(BaseModel):
    id: str
    username: str
    email: EmailStr
    role_id: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class UserRead(UserOut):
    role: Optional[str]

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserBase
