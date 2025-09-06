import os, asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .auth import router as auth_router
from .tasks import router as tasks_router
from .db import init_indexes

app = FastAPI(title="Smart Task API")

origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins != ["*"] else ["*"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"]
)

app.include_router(auth_router)
app.include_router(tasks_router)

@app.on_event("startup")
async def startup():
    await init_indexes()

@app.get("/health")
def health():
    return {"status": "ok"}
