from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List

# Pydantic Models (Schemas)

################
# POST SCHEMAS #
################

class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True

    class Config:
        orm_mode = True

class PostCreate(PostBase):
    pass

class PostUpdate(PostBase):
    pass

# How post data is sent to the client

class PostResponse(PostBase):
    id: int
    created_at: datetime  # Assuming created_at is a string; adjust type as needed
    owner_id: int
    owner: Optional['UserOut']  # Nested user schema to show post owner details

    class Config:
        orm_mode = True

class PostOut(BaseModel):
    Post: PostResponse
    votes: int

    class Config:
        orm_mode = True

################
# USER SCHEMAS #
################

class UserBase(BaseModel):
    email: EmailStr
    password: str

    class Config:
        orm_mode = True

# How user data is sent to the client

class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        orm_mode = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None

class Vote(BaseModel):
    post_id: int
    dir: int  # 1 for upvote, 0 for remove vote

    class Config:
        orm_mode = True