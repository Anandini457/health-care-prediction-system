import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = "no_show_prediction"

_client = None

def get_client():
    global _client
    if _client is None:
        _client = MongoClient(MONGO_URI)
    return _client

def get_db():
    return get_client()[DB_NAME]

def get_collection(name: str):
    return get_db()[name]

def seed_if_empty(force=False):
    from seed_db import seed_database
    db = get_db()
    if force or db.patients.count_documents({}) == 0:
        seed_database()
