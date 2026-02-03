from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="Database Schema → Graph Map Generator",
    version="1.0.0"
)

app.include_router(router)


@app.get("/")
def root():
    return {"message": "Schema Graph Generator is running"}
