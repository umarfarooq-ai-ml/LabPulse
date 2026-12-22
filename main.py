from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException
import os
import secrets
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import Request
from starlette.middleware.sessions import SessionMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import Base, SessionLocal, engine
from models import Student, Lab, Computer, Admin


# ==========================================
# DATABASE
# ==========================================

Base.metadata.create_all(bind=engine)


# ==========================================
# FASTAPI APP
# ==========================================

app = FastAPI(
    title="LabPulse",
    description="Real-Time Computer Lab Availability System",
    version="1.0.0"
)


# ==========================================
# Signed sessions for the single-worker demo
app.add_middleware(
    SessionMiddleware,
    secret_key=secrets.token_urlsafe(48),
    same_site="strict",
    https_only=bool(os.getenv("RENDER")),
    max_age=3600,
)


def require_admin(request: Request):
    if not request.session.get("admin"):
        raise HTTPException(401, "Admin login required.")


def check_password(stored, supplied):
    try:
        return PasswordHasher().verify(stored, supplied)
    except (VerificationError, InvalidHashError):
        return False


@app.post("/api/admin/logout")
def logout(request: Request):
    request.session.clear()
    return {"ok": True}


@app.get("/style.css", include_in_schema=False)
def stylesheet():
    return FileResponse("frontend/style.css")


# STATIC FRONTEND
# ==========================================

app.mount(
    "/static",
    StaticFiles(directory="frontend"),
    name="static"
)


# ==========================================
# DATABASE DEPENDENCY
# ==========================================

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# ==========================================
# REQUEST MODELS
# ==========================================

class StudentIdentify(BaseModel):
    name: str
    roll_number: str


class AdminLogin(BaseModel):
    email: str
    password: str


class AddStudent(BaseModel):
    name: str
    roll_number: str


# ==========================================
# HOME
# ==========================================

@app.get("/")
@app.get("/app")
def serve_app():
    return FileResponse("frontend/index.html")


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "LabPulse"
    }


# ==========================================
# STUDENT IDENTIFICATION
# ==========================================

@app.post("/api/students/identify")
def identify_student(
    request: Request,
    data: StudentIdentify,
    db: Session = Depends(get_db)
):

    name = data.name.strip()
    roll_number = data.roll_number.strip()

    if not name or not roll_number:
        raise HTTPException(
            status_code=400,
            detail="Name and roll number are required."
        )

    # Check roll number
    student = (
        db.query(Student)
        .filter(Student.roll_number == roll_number)
        .first()
    )

    # Existing student
    if student:

        if student.name.lower() != name.lower():
            raise HTTPException(
                status_code=400,
                detail="Roll number does not match the registered student."
            )

        request.session["student"] = student.id
        return {
            "message": "Student verified successfully.",
            "student": {
                "id": student.id,
                "name": student.name,
                "roll_number": student.roll_number
            }
        }

    if os.getenv("LABPULSE_DEMO") == "1":
        raise HTTPException(400, "Try Student 1 with roll number 1001, or Student 2 with 1002.")

    # New student
    student = Student(
        name=name,
        roll_number=roll_number
    )

    db.add(student)
    db.commit()
    db.refresh(student)
    request.session["student"] = student.id

    return {
        "message": "New student added successfully.",
        "student": {
            "id": student.id,
            "name": student.name,
            "roll_number": student.roll_number
        }
    }


# ==========================================
# GET LAB
# ==========================================

@app.get("/api/lab")
def get_lab(
    db: Session = Depends(get_db)
):

    lab = db.query(Lab).first()

    if not lab:
        raise HTTPException(
            status_code=404,
            detail="Lab not found."
        )

    return {
        "id": lab.id,
        "name": lab.name,
        "total_computers": lab.total_computers
    }


# ==========================================
# GET ALL COMPUTERS
# ==========================================

@app.get("/api/computers")
def get_computers(
    db: Session = Depends(get_db)
):

    computers = (
        db.query(Computer)
        .order_by(Computer.id)
        .all()
    )

    result = []

    for computer in computers:

        student_name = None
        student_roll_number = None

        if computer.student_id:

            student = (
                db.query(Student)
                .filter(Student.id == computer.student_id)
                .first()
            )

            if student:
                student_name = student.name
                student_roll_number = student.roll_number

        result.append({
            "id": computer.id,
            "computer_number": computer.computer_number,
            "status": computer.status,
            "student_id": computer.student_id,
            "student_name": student_name,
            "student_roll_number": student_roll_number,
            "occupied_at": computer.occupied_at
        })

    return result


# ==========================================
# LAB SUMMARY
# ==========================================

@app.get("/api/lab/summary")
def lab_summary(
    db: Session = Depends(get_db)
):

    total = db.query(Computer).count()

    free = (
        db.query(Computer)
        .filter(Computer.status == "Free")
        .count()
    )

    in_use = (
        db.query(Computer)
        .filter(Computer.status == "In Use")
        .count()
    )

    return {
        "total": total,
        "free": free,
        "in_use": in_use
    }


# ==========================================
# USE COMPUTER
# ==========================================

@app.post("/api/computers/{computer_id}/use")
def use_computer(
    computer_id: int,
    student_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    if request.session.get("student") != student_id:
        raise HTTPException(403, "Identify this student first.")

    # Check student
    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    # Check if student already has a computer
    existing_computer = (
        db.query(Computer)
        .filter(
            Computer.student_id == student_id,
            Computer.status == "In Use"
        )
        .first()
    )

    if existing_computer:

        raise HTTPException(
            status_code=400,
            detail=(
                f"You are already using "
                f"{existing_computer.computer_number}."
            )
        )

    # Find selected computer
    computer = (
        db.query(Computer)
        .filter(Computer.id == computer_id)
        .first()
    )

    if not computer:
        raise HTTPException(
            status_code=404,
            detail="Computer not found."
        )

    # Check availability
    if computer.status != "Free":

        raise HTTPException(
            status_code=400,
            detail="This computer is already in use."
        )

    # Occupy computer
    computer.status = "In Use"
    computer.student_id = student_id
    computer.occupied_at = datetime.now()

    db.commit()
    db.refresh(computer)

    return {
        "message": f"{computer.computer_number} is now in use.",
        "computer": {
            "id": computer.id,
            "computer_number": computer.computer_number,
            "status": computer.status,
            "student_id": computer.student_id,
            "occupied_at": computer.occupied_at
        }
    }


# ==========================================
# RELEASE COMPUTER BY STUDENT
# ==========================================

@app.post("/api/computers/{computer_id}/release")
def release_computer(
    computer_id: int,
    student_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    if request.session.get("student") != student_id:
        raise HTTPException(403, "Identify this student first.")

    computer = (
        db.query(Computer)
        .filter(Computer.id == computer_id)
        .first()
    )

    if not computer:
        raise HTTPException(
            status_code=404,
            detail="Computer not found."
        )

    # Student can only release own computer
    if computer.student_id != student_id:

        raise HTTPException(
            status_code=403,
            detail="You cannot release this computer."
        )

    computer.status = "Free"
    computer.student_id = None
    computer.occupied_at = None

    db.commit()
    db.refresh(computer)

    return {
        "message": f"{computer.computer_number} has been released.",
        "computer": {
            "id": computer.id,
            "computer_number": computer.computer_number,
            "status": computer.status
        }
    }


# ==========================================
# ADMIN LOGIN
# ==========================================

@app.post("/api/admin/login")
def admin_login(
    request: Request,
    data: AdminLogin,
    db: Session = Depends(get_db)
):

    admin = (
        db.query(Admin)
        .filter(Admin.email == data.email)
        .first()
    )

    if not admin or not check_password(admin.password, data.password):

        raise HTTPException(
            status_code=401,
            detail="Invalid admin email or password."
        )

    request.session["admin"] = admin.id
    return {
        "message": "Admin login successful.",
        "admin": {
            "id": admin.id,
            "email": admin.email
        }
    }


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@app.get("/api/admin/dashboard", dependencies=[Depends(require_admin)])
def admin_dashboard(
    db: Session = Depends(get_db)
):

    total_students = db.query(Student).count()

    total_computers = db.query(Computer).count()

    free_computers = (
        db.query(Computer)
        .filter(Computer.status == "Free")
        .count()
    )

    computers_in_use = (
        db.query(Computer)
        .filter(Computer.status == "In Use")
        .count()
    )

    return {
        "total_students": total_students,
        "total_computers": total_computers,
        "free_computers": free_computers,
        "computers_in_use": computers_in_use
    }


# ==========================================
# ADMIN GET STUDENTS
# ==========================================

@app.get("/api/admin/students", dependencies=[Depends(require_admin)])
def admin_students(
    db: Session = Depends(get_db)
):

    students = (
        db.query(Student)
        .order_by(Student.roll_number)
        .all()
    )

    return [
        {
            "id": student.id,
            "name": student.name,
            "roll_number": student.roll_number
        }
        for student in students
    ]


# ==========================================
# ADMIN ADD NEW STUDENT
# ==========================================

@app.post("/api/admin/students", dependencies=[Depends(require_admin)])
def admin_add_student(
    data: AddStudent,
    db: Session = Depends(get_db)
):

    name = data.name.strip()
    roll_number = data.roll_number.strip()

    if not name or not roll_number:

        raise HTTPException(
            status_code=400,
            detail="Student name and roll number are required."
        )

    # Check duplicate roll number
    existing_student = (
        db.query(Student)
        .filter(Student.roll_number == roll_number)
        .first()
    )

    if existing_student:

        raise HTTPException(
            status_code=400,
            detail=(
                f"Roll number {roll_number} "
                "is already registered."
            )
        )

    # Create student
    student = Student(
        name=name,
        roll_number=roll_number
    )

    db.add(student)
    db.commit()
    db.refresh(student)

    return {
        "message": "Student added successfully.",
        "student": {
            "id": student.id,
            "name": student.name,
            "roll_number": student.roll_number
        }
    }


# ==========================================
# ADMIN FORCE RELEASE
# ==========================================

@app.post("/api/admin/computers/{computer_id}/release", dependencies=[Depends(require_admin)])
def admin_release_computer(
    computer_id: int,
    db: Session = Depends(get_db)
):

    computer = (
        db.query(Computer)
        .filter(Computer.id == computer_id)
        .first()
    )

    if not computer:
        raise HTTPException(
            status_code=404,
            detail="Computer not found."
        )

    # Remember who was using the computer
    previous_student_id = computer.student_id

    previous_student_name = None
    previous_student_roll = None

    if previous_student_id:

        previous_student = (
            db.query(Student)
            .filter(Student.id == previous_student_id)
            .first()
        )

        if previous_student:

            previous_student_name = previous_student.name
            previous_student_roll = previous_student.roll_number

    # Release computer
    computer.status = "Free"
    computer.student_id = None
    computer.occupied_at = None

    db.commit()
    db.refresh(computer)

    return {
        "message": "Computer released by admin.",

        "previous_student_id": previous_student_id,

        "previous_student": {
            "id": previous_student_id,
            "name": previous_student_name,
            "roll_number": previous_student_roll
        },

        "computer": {
            "id": computer.id,
            "computer_number": computer.computer_number,
            "status": computer.status
        }
    }


# ==========================================
# ADMIN DELETE STUDENT
# ==========================================

@app.delete("/api/admin/students/{student_id}", dependencies=[Depends(require_admin)])
def delete_student(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    # Student cannot be deleted while using PC
    active_computer = (
        db.query(Computer)
        .filter(
            Computer.student_id == student_id,
            Computer.status == "In Use"
        )
        .first()
    )

    if active_computer:

        raise HTTPException(
            status_code=400,
            detail=(
                "Student is currently using "
                f"{active_computer.computer_number}. "
                "Release the computer first."
            )
        )

    db.delete(student)
    db.commit()

    return {
        "message": "Student deleted successfully."
    }
