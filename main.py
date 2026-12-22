from fastapi import FastAPI
from pymongo import MongoClient
from pymongo.errors import PyMongoError

app = FastAPI()

client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)

@app.get("/health")
def health_check():
    try:
        client.admin.command("ping")
        return {"status": "ok", "venv": True, "mongodb": "connected"}
    except PyMongoError as exc:
        return {"status": "degraded", "venv": True, "mongodb": str(exc)}
