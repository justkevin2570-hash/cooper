from sqlalchemy import Column, Integer, String, Text, Date, Enum as SAEnum
from database import Base
import enum


class ScheduleCategory(str, enum.Enum):
    academic = "학사일정"
    notice = "공지사항"
    business_trip = "출장"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(200), nullable=False)
    name = Column(String(50), nullable=False)
    role = Column(String(20), default="teacher")


class Schedule(Base):
    __tablename__ = "schedules"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    date = Column(Date, nullable=False, index=True)
    category = Column(String(20), nullable=False, default=ScheduleCategory.academic.value)
    description = Column(Text, default="")
    color = Column(String(7), default="#3788d8")


class TeacherAssignment(Base):
    __tablename__ = "teacher_assignments"
    id = Column(Integer, primary_key=True, index=True)
    year = Column(Integer, nullable=False)
    grade = Column(Integer, nullable=False)
    class_num = Column(Integer, nullable=False)
    homeroom_teacher = Column(String(50), nullable=False)
    deputy_teacher = Column(String(50), default="")


class ApprovalGuide(Base):
    __tablename__ = "approval_guides"
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(50), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)


class InstructorPay(Base):
    __tablename__ = "instructor_pay"
    id = Column(Integer, primary_key=True, index=True)
    instructor_type = Column(String(100), nullable=False)
    base_pay = Column(Integer, default=0)
    hourly_rate = Column(Integer, default=0)
    description = Column(Text, default="")
