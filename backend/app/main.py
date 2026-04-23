from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import items
from app.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="研究生实验室管理系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(items.router, prefix="/api", tags=["items"])

@app.get("/")
def read_root():
    return {"message": "欢迎使用研究生实验室管理系统"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}