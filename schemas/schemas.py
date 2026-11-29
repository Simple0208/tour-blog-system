from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

# 用户模型
class UserCreate(BaseModel):
    username: str
    password: str
    email: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    username: str
    password_hash: str
    email: Optional[str]
    avatar: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime] = None
    class Config:
        orm_mode = True

# 攻略模型
class PostCreate(BaseModel):
    title: str
    content: str
    category: str
    cover_img: Optional[str] = None
    video_url: Optional[str] = None

class PostResponse(BaseModel):
    id: int
    title: str
    content: str
    category: str
    cover_img: Optional[str]
    video_url: Optional[str]
    likes_count: int
    collect_count: int
    comment_count: int
    user_id: int
    is_deleted: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    class Config:
        orm_mode = True

# 评论模型
class CommentCreate(BaseModel):
    post_id: int
    content: str

class CommentResponse(BaseModel):
    id: int
    post_id: int
    user_id: int
    content: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    class Config:
        orm_mode = True

# AI问答模型
class AiChatRequest(BaseModel):
    query: str
    conversation_id: Optional[str] = None
