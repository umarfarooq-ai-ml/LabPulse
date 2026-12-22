from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String

from database import Base


# =========================
# STUDENT
# =========================

class Student(Base):
    __tablename__ = "students"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(100),
        nullable=False
    )

    roll_number = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )


# =========================
# LAB
# =========================

class Lab(Base):
    __tablename__ = "labs"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(100),
        nullable=False
    )

    total_computers = Column(
        Integer,
        nullable=False,
        default=30
    )


# =========================
# COMPUTER
# =========================

class Computer(Base):
    __tablename__ = "computers"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    lab_id = Column(
        Integer,
        ForeignKey("labs.id"),
        nullable=False
    )

    computer_number = Column(
        String(50),
        nullable=False
    )

    status = Column(
        String(20),
        nullable=False,
        default="Free"
    )

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=True
    )

    occupied_at = Column(
        DateTime,
        nullable=True
    )


# =========================
# ADMIN
# =========================

class Admin(Base):
    __tablename__ = "admins"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    email = Column(
        String(150),
        unique=True,
        nullable=False
    )

    password = Column(
        String(255),
        nullable=False
    )
