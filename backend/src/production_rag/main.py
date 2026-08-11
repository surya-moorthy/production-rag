import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from production_rag.routers.auth import router as auth_router
from production_rag.routers.user import router as user_router
from production_rag.routers.documents import router as document_router
from production_rag.db import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(document_router)

def main():

    uvicorn.run("production_rag.main:app", host="127.0.0.1", port=3000, reload=True)
