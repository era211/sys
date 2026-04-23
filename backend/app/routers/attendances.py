from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import datetime, date
from app.database import get_db
from app.models.models import Attendance, User
from app.schemas.schemas import Attendance as AttendanceSchema, AttendanceCreate
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("/", response_model=List[AttendanceSchema])
def read_attendances(
    skip: int = 0,
    limit: int = 100,
    user_id: Optional[int] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(Attendance).options(joinedload(Attendance.user))
    
    if current_user.role == "student":
        query = query.filter(Attendance.user_id == current_user.id)
    elif user_id:
        query = query.filter(Attendance.user_id == user_id)
    
    if date_from:
        query = query.filter(Attendance.date >= date_from)
    if date_to:
        query = query.filter(Attendance.date <= date_to)
    
    attendances = query.offset(skip).limit(limit).all()
    return attendances

@router.get("/my", response_model=List[AttendanceSchema])
def read_my_attendances(
    skip: int = 0,
    limit: int = 100,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(Attendance).options(joinedload(Attendance.user)).filter(
        Attendance.user_id == current_user.id
    )
    
    if date_from:
        query = query.filter(Attendance.date >= date_from)
    if date_to:
        query = query.filter(Attendance.date <= date_to)
    
    attendances = query.offset(skip).limit(limit).all()
    return attendances

@router.get("/today", response_model=Optional[AttendanceSchema])
def read_today_attendance(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    today = date.today()
    attendance = db.query(Attendance).options(joinedload(Attendance.user)).filter(
        Attendance.user_id == current_user.id,
        Attendance.date == today
    ).first()
    return attendance

@router.post("/check-in", response_model=AttendanceSchema)
def check_in(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    today = date.today()
    existing_attendance = db.query(Attendance).filter(
        Attendance.user_id == current_user.id,
        Attendance.date == today
    ).first()
    
    if existing_attendance and existing_attendance.check_in_time:
        raise HTTPException(status_code=400, detail="今日已签到")
    
    now = datetime.now()
    if existing_attendance:
        existing_attendance.check_in_time = now
        db.commit()
        db.refresh(existing_attendance)
        return existing_attendance
    else:
        new_attendance = Attendance(
            user_id=current_user.id,
            check_in_time=now,
            date=today
        )
        db.add(new_attendance)
        db.commit()
        db.refresh(new_attendance)
        return new_attendance

@router.post("/check-out", response_model=AttendanceSchema)
def check_out(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    today = date.today()
    attendance = db.query(Attendance).filter(
        Attendance.user_id == current_user.id,
        Attendance.date == today
    ).first()
    
    if not attendance:
        raise HTTPException(status_code=400, detail="今日未签到")
    
    if attendance.check_out_time:
        raise HTTPException(status_code=400, detail="今日已签退")
    
    now = datetime.now()
    attendance.check_out_time = now
    
    if attendance.check_in_time:
        duration = (now - attendance.check_in_time).total_seconds() / 3600
        attendance.duration = round(duration, 2)
    
    db.commit()
    db.refresh(attendance)
    return attendance

@router.get("/{attendance_id}", response_model=AttendanceSchema)
def read_attendance(
    attendance_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    attendance = db.query(Attendance).options(joinedload(Attendance.user)).filter(
        Attendance.id == attendance_id
    ).first()
    
    if attendance is None:
        raise HTTPException(status_code=404, detail="考勤记录不存在")
    
    if current_user.role == "student" and attendance.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    return attendance