from pydantic import BaseModel
from typing import Optional
from datetime import date


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    name: str
    role: str


class ScheduleCreate(BaseModel):
    title: str
    date: date
    category: str = "학사일정"
    description: Optional[str] = ""
    color: Optional[str] = "#3788d8"


class ScheduleUpdate(BaseModel):
    title: Optional[str] = None
    date: Optional[date] = None
    category: Optional[str] = None
    description: Optional[str] = None
    color: Optional[str] = None


class ScheduleResponse(BaseModel):
    id: int
    title: str
    date: date
    category: str
    description: str
    color: str

    class Config:
        from_attributes = True


class TeacherAssignmentResponse(BaseModel):
    grade: int
    class_num: int
    homeroom_teacher: str
    deputy_teacher: str

    class Config:
        from_attributes = True


class ApprovalGuideResponse(BaseModel):
    category: str
    title: str
    content: str

    class Config:
        from_attributes = True


class InstructorPayResponse(BaseModel):
    instructor_type: str
    base_pay: int
    hourly_rate: int
    description: str

    class Config:
        from_attributes = True
