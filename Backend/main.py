from fastapi import FastAPI
from database import check_database

app = FastAPI(
    title="AdaptiveTrust API",
    description="Zero-Trust Security Gateway",
    version="1.0.0"
)

@app.get("/")
def home():
    return {"message": "Welcome to AdaptiveTrust"}

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "AdaptiveTrust"
    }

@app.get("/db-health")
def database_health():
    if check_database():
        return {
            "status": "connected",
            "database": "adaptivetrust"
        }

    return {
        "status": "disconnected",
        "database": "adaptivetrust"
    }