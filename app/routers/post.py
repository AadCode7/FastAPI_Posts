from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from .. import models, oauth2, schemas
from ..database import get_db

router = APIRouter(prefix="/posts", tags=["Posts"])

@router.get("/", response_model=list[schemas.PostWithVotes])
def list_posts(offset: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100), search: str | None = Query(None, max_length=100), db: Session = Depends(get_db)):
    # Avoid eager-loading the owner into this aggregate query; SQLAlchemy loads
    # the related owner when the response schema accesses it.
    query = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).outerjoin(
        models.Vote, models.Vote.post_id == models.Post.id
    ).group_by(models.Post.id).order_by(models.Post.created_at.desc(), models.Post.id.desc())
    if search:
        query = query.filter(models.Post.title.ilike(f"%{search}%"))
    return [{"post": post, "votes": votes} for post, votes in query.offset(offset).limit(limit).all()]

@router.get("/mine", response_model=list[schemas.PostRead])
def list_my_posts(db: Session = Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    return db.query(models.Post).options(joinedload(models.Post.owner)).filter(
        models.Post.owner_id == current_user.id
    ).order_by(models.Post.created_at.desc()).all()

@router.post("/", response_model=schemas.PostRead, status_code=status.HTTP_201_CREATED)
def create_post(post_data: schemas.PostCreate, db: Session = Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    post = models.Post(**post_data.model_dump(), owner_id=current_user.id)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post

@router.get("/{post_id}", response_model=schemas.PostRead)
def get_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(models.Post).options(joinedload(models.Post.owner)).filter(models.Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")
    return post

@router.patch("/{post_id}", response_model=schemas.PostRead)
def update_post(post_id: int, changes: schemas.PostUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")
    if post.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own posts.")
    for field, value in changes.model_dump(exclude_unset=True).items():
        setattr(post, field, value)
    db.commit()
    db.refresh(post)
    return post

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")
    if post.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only delete your own posts.")
    db.delete(post)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
