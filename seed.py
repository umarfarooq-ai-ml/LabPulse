import os
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from getpass import getpass
from database import Base, SessionLocal, engine
from models import Student, Lab, Computer, Admin


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

db = SessionLocal()


try:
    if engine.dialect.name == "postgresql":
        from sqlalchemy import text
        db.execute(text("SELECT pg_advisory_xact_lock(41907612)"))
    Base.metadata.create_all(bind=db.connection())
    starting_lab = db.query(Lab).first() is None

    # ==========================================
    # 1. STUDENTS
    # ==========================================

    students_data = [(f"Student {i}", str(1000 + i)) for i in range(1, 41)]


    # Add students only once
    if starting_lab and db.query(Student).count() == 0:

        for name, roll_number in students_data:

            student = Student(
                name=name,
                roll_number=roll_number
            )

            db.add(student)

        print("40 students added successfully.")

    else:

        print("Students already exist.")


    # ==========================================
    # 2. COMPUTER LAB 1
    # ==========================================

    lab = db.query(Lab).first()

    if lab is None:

        lab = Lab(
            name="Computer Lab 1",
            total_computers=30
        )

        db.add(lab)
        db.flush()

        print("Computer Lab 1 created.")

    else:

        print("Computer Lab 1 already exists.")


    # ==========================================
    # 3. 30 COMPUTERS
    # ==========================================

    computer_count = db.query(Computer).count()

    if computer_count == 0:

        for number in range(1, 31):

            computer = Computer(
                lab_id=lab.id,
                computer_number=f"PC-{number:02d}",
                status="Free",
                student_id=None,
                occupied_at=None
            )

            db.add(computer)

        print("30 computers added successfully.")

    else:

        print("Computers already exist.")


    # ==========================================
    # 4. ADMIN
    # ==========================================

    admin = db.query(Admin).filter_by(email="admin@labpulse.com").first()
    password = os.getenv("ADMIN_PASSWORD")
    if admin is None and password is None:
        password = getpass("Choose a new local admin password: ")
    if password is not None:
        if not password.strip():
            raise ValueError("A password is required.")
        hasher = PasswordHasher()
        if admin is None:
            admin = Admin(email="admin@labpulse.com", password=hasher.hash(password))
            db.add(admin)
        else:
            try:
                hasher.verify(admin.password, password)
            except (InvalidHashError, VerificationError):
                admin.password = hasher.hash(password)

    # SAVE EVERYTHING
    # ==========================================

    db.commit()

finally:

    db.close()


print("")
print("======================================")
print("       LABPULSE DATABASE READY")
print("======================================")
