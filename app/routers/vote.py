from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import models, oauth2, schemas
from ..database import get_db

router = APIRouter(prefix="/votes", tags=["Votes"])

@router.post("/", response_model=schemas.Message)
def cast_vote(vote_data: schemas.VoteCreate, db: Session = Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    post = db.query(models.Post).filter(models.Post.id == vote_data.post_id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")
    existing_vote = db.query(models.Vote).filter(
        models.Vote.post_id == vote_data.post_id, models.Vote.user_id == current_user.id
    ).first()
    if vote_data.direction == 1:
        if existing_vote:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="You have already voted for this post.")
        db.add(models.Vote(post_id=vote_data.post_id, user_id=current_user.id))
        message = "Vote added."
    else:
        if existing_vote is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vote not found.")
        db.delete(existing_vote)
        message = "Vote removed."
    db.commit()
    return {"message": message}
