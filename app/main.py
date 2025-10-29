from fastapi import FastAPI
from . import models
from .database import engine
from .routers import post, user, auth, vote
from .config import settings

#models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(vote.router)

@app.get("/")
def root():
    return {"message": "Welcome to my API!"}

'''
@app.get("/sqlalchemy")
def test_posts(db: Session = Depends(get_db)):
    posts = db.query(models.Post).all()
    return posts
'''


















# Video Time Stops
# 1: 2:44:00
# 2: 4:15:00
# 3: 5:16:00
# 4: 7:09:00
# 5: 8:09:00
# 6: 9:18:00
# 7: 10:32:00
