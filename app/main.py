from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from .config import settings
from .database import engine
from .routers import auth, post, user, vote

@asynccontextmanager
async def lifespan(_: FastAPI):
    # Use Alembic for schema changes; do not create tables at application startup.
    yield
    engine.dispose()

app = FastAPI(title=settings.app_name, description="Versioned REST API for users, posts, JWT authentication and voting.", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
api = "/api/v1"
app.include_router(auth.router, prefix=api)
app.include_router(user.router, prefix=api)
app.include_router(post.router, prefix=api)
app.include_router(vote.router, prefix=api)

@app.get("/", tags=["Health"])
def root():
    return {"message": "Welcome to the FastAPI Posts API", "docs": "/docs"}

@app.get("/health", tags=["Health"])
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except SQLAlchemyError:
        return {"status": "unhealthy", "database": "unavailable"}
