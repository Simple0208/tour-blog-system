from sqlalchemy.orm import Session
from sqlalchemy import desc
from models.models import TravelPost, Like, Collect, Comment
from schemas.schemas import PostCreate
from typing import Optional

# 创建攻略
def create_post(db: Session, post: PostCreate, user_id: int):
    db_post = TravelPost(
        user_id=user_id,
        title=post.title,
        content=post.content,
        category=post.category,
        cover_img=post.cover_img,
        video_url=post.video_url
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

# 获取攻略列表
def get_post_list(db: Session, category: str = None, sort: str = "newest", keyword: str = None):
    query = db.query(TravelPost).filter(TravelPost.is_deleted == False)
    if category and category != "全部攻略":
        query = query.filter(TravelPost.category == category)
    if keyword:
        query = query.filter(TravelPost.title.like(f"%{keyword}%"))
    if sort == "newest":
        query = query.order_by(desc(TravelPost.created_at))
    elif sort == "hot":
        query = query.order_by(desc(TravelPost.likes_count))
    elif sort == "comment":
        query = query.order_by(desc(TravelPost.comment_count))
    return query.all()

# 获取单篇攻略
def get_post_by_id(db: Session, post_id: int):
    return db.query(TravelPost).filter(TravelPost.id == post_id, TravelPost.is_deleted == False).first()

# 点赞攻略
def like_post(db: Session, post_id: int, user_id: int):
    existing = db.query(Like).filter(Like.post_id == post_id, Like.user_id == user_id).first()
    post = get_post_by_id(db, post_id)
    if not post:
        return None
    if existing:
        db.delete(existing)
        post.likes_count -= 1
    else:
        new_like = Like(post_id=post_id, user_id=user_id)
        db.add(new_like)
        post.likes_count += 1
    db.commit()
    db.refresh(post)
    return post

# 收藏攻略
def collect_post(db: Session, post_id: int, user_id: int):
    existing = db.query(Collect).filter(Collect.post_id == post_id, Collect.user_id == user_id).first()
    post = get_post_by_id(db, post_id)
    if not post:
        return None
    if existing:
        db.delete(existing)
        post.collect_count -= 1
    else:
        new_collect = Collect(post_id=post_id, user_id=user_id)
        db.add(new_collect)
        post.collect_count += 1
    db.commit()
    db.refresh(post)
    return post

# 新增评论
def add_comment(db: Session, post_id: int, user_id: int, content: str):
    post = get_post_by_id(db, post_id)
    if not post:
        return None
    comment = Comment(post_id=post_id, user_id=user_id, content=content)
    db.add(comment)
    post.comment_count += 1
    db.commit()
    db.refresh(post)
    db.refresh(comment)
    return comment

# 获取用户我的发布
def get_user_posts(db: Session, user_id: int):
    return db.query(TravelPost).filter(TravelPost.user_id == user_id, TravelPost.is_deleted == False).order_by(desc(TravelPost.created_at)).all()

# 获取用户收藏
def get_user_collects(db: Session, user_id: int):
    collects = db.query(Collect).filter(Collect.user_id == user_id).all()
    post_ids = [c.post_id for c in collects]
    return db.query(TravelPost).filter(TravelPost.id.in_(post_ids), TravelPost.is_deleted == False).all()

# 获取单篇攻略所有评论（按创建时间正序）
def get_post_comments(db: Session, post_id: int):
    return db.query(Comment).filter(Comment.post_id == post_id).order_by(Comment.created_at).all()

# 删除攻略函数（同步清理关联数据，防止外键报错）
def delete_post(db: Session, post_id: int, user_id: int):
    post = db.query(TravelPost).filter(
        TravelPost.id == post_id,
        TravelPost.user_id == user_id,
        TravelPost.is_deleted == False
    ).first()
    if not post:
        return False
    # 先删除关联评论、点赞、收藏
    db.query(Comment).filter(Comment.post_id == post_id).delete()
    db.query(Like).filter(Like.post_id == post_id).delete()
    db.query(Collect).filter(Collect.post_id == post_id).delete()
    db.delete(post)
    db.commit()
    return True
