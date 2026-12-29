from __future__ import annotations

import os
from typing import Any

from pymongo import ASCENDING, MongoClient
from pymongo.collection import Collection

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("MONGO_DB", "college_db")
COLLECTION_NAME = os.getenv("MONGO_COLLECTION", "students")


def get_students_collection(uri: str = MONGO_URI) -> Collection[dict[str, Any]]:
    client = MongoClient(uri, serverSelectionTimeoutMS=2000)
    return client[DB_NAME][COLLECTION_NAME]


def ensure_student_indexes(collection: Collection[dict[str, Any]]) -> list[str]:
    return [
        collection.create_index([("StudRollNo", ASCENDING)], unique=True),
        collection.create_index([("Grade", ASCENDING)]),
    ]


def fees_summary_by_grade(collection: Collection[dict[str, Any]]) -> list[dict[str, Any]]:
    pipeline = [
        {
            "$group": {
                "_id": "$Grade",
                "student_count": {"$sum": 1},
                "total_fees": {"$sum": {"$ifNull": ["$Fees", 0]}},
                "avg_fees": {"$avg": {"$ifNull": ["$Fees", 0]}},
            }
        },
        {"$sort": {"_id": 1}},
    ]
    return list(collection.aggregate(pipeline))


def top_hobbies(collection: Collection[dict[str, Any]], limit: int = 5) -> list[dict[str, Any]]:
    pipeline = [
        {"$unwind": {"path": "$Hobbies", "preserveNullAndEmptyArrays": False}},
        {"$group": {"_id": "$Hobbies", "count": {"$sum": 1}}},
        {"$sort": {"count": -1, "_id": 1}},
        {"$limit": limit},
    ]
    return list(collection.aggregate(pipeline))
