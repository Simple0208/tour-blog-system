from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from core.database import get_db
from crud.post_crud import create_post, get_post_list, get_post_by_id, like_post, collect_post, add_comment, get_user_posts, get_user_collects, get_post_comments, delete_post
from schemas.schemas import PostCreate, PostResponse, CommentCreate, CommentResponse

router = APIRouter()

# 发布攻略
@router.post("/", response_model=PostResponse)
def create_travel_post(post: PostCreate, user_id: int, db: Session = Depends(get_db)):
    return create_post(db=db, post=post, user_id=user_id)

# 获取攻略列表
@router.get("/list", response_model=list[PostResponse])
def read_posts(category: Optional[str] = None, sort: str = "newest", keyword: str = "", db: Session = Depends(get_db)):
    return get_post_list(db, category=category, sort=sort, keyword=keyword)

# 获取单篇攻略详情
@router.get("/{post_id}", response_model=PostResponse)
def read_post(post_id: int, db: Session = Depends(get_db)):
    post = get_post_by_id(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="攻略不存在")
    return post

# 点赞接口
@router.post("/{post_id}/like")
def toggle_like(post_id: int, user_id: int, db: Session = Depends(get_db)):
    result = like_post(db, post_id, user_id)
    if not result:
        raise HTTPException(status_code=404, detail="攻略不存在")
    return {"msg": "点赞成功", "likes_count": result.likes_count}

# 收藏接口
@router.post("/{post_id}/collect")
def toggle_collect(post_id: int, user_id: int, db: Session = Depends(get_db)):
    result = collect_post(db, post_id, user_id)
    if not result:
        raise HTTPException(status_code=404, detail="攻略不存在")
    return {"msg": "收藏成功", "collect_count": result.collect_count}

# 提交评论接口
@router.post("/comment")
def create_comment(comment: CommentCreate, user_id: int, db: Session = Depends(get_db)):
    res = add_comment(db, comment.post_id, user_id, comment.content)
    if not res:
        raise HTTPException(status_code=404, detail="攻略不存在")
    return {"msg": "评论成功", "comment_id": res.id, "content": res.content}

# 获取全部评论接口
@router.get("/{post_id}/comments", response_model=list[CommentResponse])
def get_post_all_comments(post_id: int, db: Session = Depends(get_db)):
    try:
        return get_post_comments(db, post_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"评论查询异常: {str(e)}")

# 删除攻略接口
@router.delete("/{post_id}")
def remove_post(post_id: int, user_id: int, db: Session = Depends(get_db)):
    try:
        success = delete_post(db, post_id, user_id)
        if not success:
            raise HTTPException(status_code=403, detail="无权限删除或攻略不存在/已删除")
        return {"msg": "删除成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除异常: {str(e)}")

# 我的发布
@router.get("/my/posts", response_model=list[PostResponse])
def my_posts(user_id: int, db: Session = Depends(get_db)):
    return get_user_posts(db, user_id)

# 我的收藏
@router.get("/my/collects", response_model=list[PostResponse])
def my_collects(user_id: int, db: Session = Depends(get_db)):
    return get_user_collects(db, user_id)
