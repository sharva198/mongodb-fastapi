# from fastapi import FastAPI
# from pymongo import MongoClient
# from pymongo.errors import PyMongoError

# app = FastAPI()

# client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)

# @app.get("/health")
# def health_check():
#     try:
#         client.admin.command("ping")
#         return {"status": "ok", "venv": True, "mongodb": "connected"}
#     except PyMongoError as exc:
#         return {"status": "degraded", "venv": True, "mongodb": str(exc)}


from fastapi import FastAPI
from pymongo import MongoClient

app = FastAPI()

#mongodb connection
client = MongoClient("mongodb://localhost:27017/")

#select db
db = client["student_db"]

#slect collection
students_collection = db["students"]


@app.get("/")
def home():
    return {
        "message": "FastAPI with MongoDB is running"
    }
    
#test mongodb connection
app.get("/db.check")
def database_check():
    
    try:
        client.admin.command("ping")
        
        return{
            "message": "Mongodb connected successfully"
        }
    except Exception as e:
        return {
            "message": "MongoDB connection faled",
            "error": str(e)
        }
        
from pydantic import BaseModel


class Student(BaseModel):
    name: str
    email: str
    course: str


class StudentUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    course: str | None = None
    
def format_student(student):
    return{
        "id": str(student["_id"]),
        "name": student["name"],
        "email": student["email"],
        "course": student["course"]
    }
    
#post method to create/insert a new student
@app.post("/students")
def create_student(student: Student):

    student_data = student.model_dump()

    result = students_collection.insert_one(student_data)

    return {
        "message": "Student created successfully",
        "student_id": str(result.inserted_id)
    }
    
#READ method fetches all students (get)
@app.get("/students")
def get_students():

    students = students_collection.find()

    result = []
    
    for student in students:
        result.append(format_student(student))
        
    return result 

from bson import ObjectId
