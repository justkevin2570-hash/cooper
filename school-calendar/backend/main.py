from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import date
from typing import List, Optional
import os

from database import engine, get_db, Base
from models import User, Schedule, TeacherAssignment, ApprovalGuide, InstructorPay
from schemas import (
    LoginRequest, TokenResponse, ScheduleCreate, ScheduleUpdate,
    ScheduleResponse, TeacherAssignmentResponse, ApprovalGuideResponse,
    InstructorPayResponse,
)
from auth import hash_password, verify_password, create_access_token, get_current_user
from seed import init_db

app = FastAPI(title="학교 일정 공유 시스템")

Base.metadata.create_all(bind=engine)

@app.on_event("startup")
def startup():
    init_db()

frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
app.mount("/static", StaticFiles(directory=frontend_dir), name="frontend")


@app.get("/")
def serve_index():
    return FileResponse(os.path.join(frontend_dir, "login.html"))


@app.post("/api/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == req.username).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="아이디 또는 비밀번호가 올바르지 않습니다.")
    token = create_access_token({"sub": user.username, "role": user.role})
    return TokenResponse(access_token=token, name=user.name, role=user.role)


@app.get("/api/me")
def get_me(user: User = Depends(get_current_user)):
    return {"username": user.username, "name": user.name, "role": user.role}


@app.get("/api/schedules", response_model=List[ScheduleResponse])
def list_schedules(
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = db.query(Schedule)
    if year and month:
        q = q.filter(
            Schedule.date >= date(year, month, 1),
            Schedule.date < date(year + (month // 12), (month % 12) + 1, 1),
        )
    return q.order_by(Schedule.date).all()


@app.post("/api/schedules", response_model=ScheduleResponse)
def create_schedule(
    data: ScheduleCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="관리자만 일정을 추가할 수 있습니다.")
    s = Schedule(**data.model_dump())
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


@app.put("/api/schedules/{schedule_id}", response_model=ScheduleResponse)
def update_schedule(
    schedule_id: int,
    data: ScheduleUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="관리자만 일정을 수정할 수 있습니다.")
    s = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="일정을 찾을 수 없습니다.")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(s, k, v)
    db.commit()
    db.refresh(s)
    return s


@app.delete("/api/schedules/{schedule_id}")
def delete_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="관리자만 일정을 삭제할 수 있습니다.")
    s = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="일정을 찾을 수 없습니다.")
    db.delete(s)
    db.commit()
    return {"ok": True}


@app.get("/api/teacher-assignments", response_model=List[TeacherAssignmentResponse])
def get_assignments(
    year: Optional[int] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = db.query(TeacherAssignment)
    if year:
        q = q.filter(TeacherAssignment.year == year)
    return q.order_by(TeacherAssignment.grade, TeacherAssignment.class_num).all()


@app.get("/api/approval-guides", response_model=List[ApprovalGuideResponse])
def get_guides(
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = db.query(ApprovalGuide)
    if category:
        q = q.filter(ApprovalGuide.category == category)
    return q.all()


@app.get("/api/instructor-pay", response_model=List[InstructorPayResponse])
def get_pay(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return db.query(InstructorPay).all()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
