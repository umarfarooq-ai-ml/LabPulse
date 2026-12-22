import os
from argon2 import PasswordHasher
from getpass import getpass
from database import Base, SessionLocal, engine
from models import Student, Lab, Computer, Admin


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

Base.metadata.create_all(bind=engine)

db = SessionLocal()


try:

    # ==========================================
    # 1. STUDENTS
    # ==========================================

    students_data = [(f"Student {i}", str(1000 + i)) for i in range(1, 41)]


    # Add students only once
    if db.query(Student).count() == 0:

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
        db.commit()
        db.refresh(lab)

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

    admin = db.query(Admin).first()

    if admin is None:

        password = os.environ.get("ADMIN_PASSWORD") or getpass("Choose a new local demo admin password: ")
        if not password.strip():
            raise ValueError("A password is required.")
        admin = Admin(
            email="admin@labpulse.com",
            password=PasswordHasher().hash(password)
        )

        db.add(admin)

        print("Admin account created.")

    else:

        print("Admin already exists.")


    # ==========================================
    # SAVE EVERYTHING
    # ==========================================

    db.commit()

finally:

    db.close()


print("")
print("======================================")
print("       LABPULSE DATABASE READY")
print("======================================")
print("Students : 40")
print("Lab      : Computer Lab 1")
print("Computers: 30")
print("--------------------------------------")
print("Admin Email    : admin@labpulse.com")
print("======================================")
