from database import engine, SessionLocal, Base
from models import User, Schedule, TeacherAssignment, ApprovalGuide, InstructorPay
from auth import hash_password
from datetime import date, timedelta
import random


def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    if db.query(User).count() > 0:
        db.close()
        return

    admin = User(
        username="admin",
        password_hash=hash_password("admin123"),
        name="관리자",
        role="admin",
    )
    teacher1 = User(
        username="kim",
        password_hash=hash_password("kim123"),
        name="김교사",
        role="teacher",
    )
    teacher2 = User(
        username="lee",
        password_hash=hash_password("lee123"),
        name="이교사",
        role="teacher",
    )
    db.add_all([admin, teacher1, teacher2])

    sample_events = [
        ("개학식", date(2026, 3, 2), "학사일정", "#3788d8"),
        ("입학식", date(2026, 3, 2), "학사일정", "#3788d8"),
        ("시업식", date(2026, 3, 2), "학사일정", "#3788d8"),
        ("학부모 상담주간", date(2026, 3, 23), "공지사항", "#ff9f89"),
        ("1차 지필고사", date(2026, 4, 27), "학사일정", "#3788d8"),
        ("1차 지필고사", date(2026, 4, 28), "학사일정", "#3788d8"),
        ("1차 지필고사", date(2026, 4, 29), "학사일정", "#3788d8"),
        ("재량휴업일", date(2026, 5, 4), "학사일정", "#3788d8"),
        ("어린이날", date(2026, 5, 5), "학사일정", "#3788d8"),
        ("석가탄신일", date(2026, 5, 27), "학사일정", "#3788d8"),
        ("학교장 재량휴업", date(2026, 5, 29), "학사일정", "#3788d8"),
        ("대체공휴일", date(2026, 6, 1), "학사일정", "#3788d8"),
        ("현충일", date(2026, 6, 6), "학사일정", "#3788d8"),
        ("2차 지필고사", date(2026, 6, 29), "학사일정", "#3788d8"),
        ("2차 지필고사", date(2026, 6, 30), "학사일정", "#3788d8"),
        ("여름방학식", date(2026, 7, 20), "학사일정", "#3788d8"),
        ("개학식", date(2026, 8, 17), "학사일정", "#3788d8"),
        ("3차 지필고사", date(2026, 9, 28), "학사일정", "#3788d8"),
        ("3차 지필고사", date(2026, 9, 29), "학사일정", "#3788d8"),
        ("추석연휴", date(2026, 10, 3), "학사일정", "#3788d8"),
        ("추석연휴", date(2026, 10, 4), "학사일정", "#3788d8"),
        ("추석연휴", date(2026, 10, 5), "학사일정", "#3788d8"),
        ("대체공휴일", date(2026, 10, 6), "학사일정", "#3788d8"),
        ("수학여행", date(2026, 10, 19), "출장", "#f0ad4e"),
        ("수학여행", date(2026, 10, 20), "출장", "#f0ad4e"),
        ("수학여행", date(2026, 10, 21), "출장", "#f0ad4e"),
        ("4차 지필고사", date(2026, 12, 7), "학사일정", "#3788d8"),
        ("4차 지필고사", date(2026, 12, 8), "학사일정", "#3788d8"),
        ("겨울방학식", date(2026, 12, 23), "학사일정", "#3788d8"),
        ("종업식", date(2027, 2, 4), "학사일정", "#3788d8"),
        ("김교사 관내출장", date(2026, 3, 15), "출장", "#f0ad4e"),
        ("이교사 관외출장", date(2026, 4, 12), "출장", "#f0ad4e"),
        ("박교사 연수출장", date(2026, 6, 10), "출장", "#f0ad4e"),
        ("전교직원 회의", date(2026, 3, 10), "공지사항", "#ff9f89"),
        ("교내 체육대회", date(2026, 5, 15), "공지사항", "#ff9f89"),
        ("학교폭력예방교육", date(2026, 6, 17), "공지사항", "#ff9f89"),
    ]

    for title, dt, cat, color in sample_events:
        db.add(Schedule(title=title, date=dt, category=cat, color=color))

    assignments = [
        (1, 1, "김철수", "박영희"),
        (1, 2, "이민호", "최수진"),
        (1, 3, "박지영", "정민석"),
        (2, 1, "홍길동", "김미영"),
        (2, 2, "최재원", "이은주"),
        (2, 3, "강대성", "송혜교"),
        (3, 1, "윤상현", "임지연"),
        (3, 2, "배용준", "한지민"),
        (3, 3, "송중기", "김태희"),
    ]
    for g, c, hr, dt in assignments:
        db.add(TeacherAssignment(year=2026, grade=g, class_num=c, homeroom_teacher=hr, deputy_teacher=dt))

    guides = [
        ("출장", "관내출장 결재선", "담임 → 교감 → 교장 (당일 출장, 1일 이내)"),
        ("출장", "관외출장 결재선", "담임 → 부장교사 → 교감 → 교장 (최소 3일 전 신청)"),
        ("연가", "연가 결재선", "담임 → 교감 → 교장 (최소 1주 전 신청, 공휴일 제외)"),
        ("초과근무", "초과근무 결재선", "담당자 → 부장교사 → 교감 (사전 승인 필수)"),
        ("품의", "지출품의 결재선", "담당자 → 부장교사 → 교감 → 교장 (10만원 이상)"),
        ("품의", "예산품의 결재선", "담당자 → 부장교사 → 교감 → 교장 (전액)"),
    ]
    for cat, title, content in guides:
        db.add(ApprovalGuide(category=cat, title=title, content=content))

    pays = [
        ("특별강사(외부전문가)", 150000, 100000, "시간당 기준, 교내 특별활동 강사"),
        ("일반강사(방과후)", 0, 50000, "시간당 기준, 방과후학교 강사"),
        ("원어민강사", 2500000, 80000, "월정액+시간외수당, 주 20시간 기준"),
        ("스포츠강사", 0, 45000, "시간당 기준, 체육수업 보조"),
        ("보조강사(특수교육)", 0, 40000, "시간당 기준, 특수교육 보조"),
    ]
    for itype, base, hourly, desc in pays:
        db.add(InstructorPay(instructor_type=itype, base_pay=base, hourly_rate=hourly, description=desc))

    db.commit()
    db.close()
    print("Database initialized with sample data.")


if __name__ == "__main__":
    init_db()
