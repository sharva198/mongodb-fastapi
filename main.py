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

from fastapi import HTTPException


@app.get("/students/{student_id}")
def get_student(student_id: str):
    
    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )
    student = students_collection.find_one({
        "_id": ObjectId(student_id)
    })
    
    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
        
    return format_student(student)

#UPDATE – Update Complete Student Details (PUT)
@app.put("/students/{student_id}")
def update_student(student_id: str, student: Student):
    
    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail"Invalid student id"
        )
    
    student_data = student.model_dump()
    
    result = students_collection.update_one(
        {"_id": ObjectId(student_id)},
        {"$set": student_data}
    )
    
    if result.matches_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    
    return {
        "message": "student details updated successfully"
    }
    
#UPDATE Specific Student Details (PATCH)
# The PATCH method is used when we want to update only specific fields of a student.

@app.patch("/students/{student_id}")
def patch_student(student_id: str, student: StudentUpdate):
    
    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    # chk whether student exists
    existing_student = students_collection.find_one({
        "_id": ObjectId(student_id)
    })
    
    if existing_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
#update only provided field
    if student.name is not None:
        students_collection.update_one(
            {"_id:" ObjectId(student_id)},
            {"$set": {"name": student.name}}
        )
    
    if student.email is not None:
        students_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"email": student.email}}
            )
        
    if student.course is not None:
        students_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"course": student.course}}
        )
        
    return {
        "message": "Student details updated successfully"
    }
    
#Delete used to delete a student from mongodb
@app.delete("/students/{student_id}")
def delete_student(student_id: str):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )
    
    result = students_collection.delete_one({
        "_id": ObjectId(student_id)
    })
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
        
    return {
        "message": "student deleted successfully"
    } 