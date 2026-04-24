from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import datetime, date, timedelta
from sqlalchemy import func, and_
from app.database import get_db
from app.models.models import Attendance, User, WorkStation
from app.schemas.schemas import (
    Attendance as AttendanceSchema,
    AttendanceCreate,
    CheckInRequest,
    DailyAttendanceStats,
    UserAttendanceStats
)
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
    query = db.query(Attendance).options(
        joinedload(Attendance.user),
        joinedload(Attendance.workstation)
    )
    
    if current_user.role == "student":
        query = query.filter(Attendance.user_id == current_user.id)
    elif user_id:
        query = query.filter(Attendance.user_id == user_id)
    
    if date_from:
        query = query.filter(Attendance.date >= date_from)
    if date_to:
        query = query.filter(Attendance.date <= date_to)
    
    query = query.order_by(Attendance.date.desc(), Attendance.check_in_time.desc())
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
    query = db.query(Attendance).options(
        joinedload(Attendance.user),
        joinedload(Attendance.workstation)
    ).filter(Attendance.user_id == current_user.id)
    
    if date_from:
        query = query.filter(Attendance.date >= date_from)
    if date_to:
        query = query.filter(Attendance.date <= date_to)
    
    query = query.order_by(Attendance.date.desc(), Attendance.check_in_time.desc())
    attendances = query.offset(skip).limit(limit).all()
    return attendances

@router.get("/today", response_model=Optional[AttendanceSchema])
def read_today_attendance(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    today = date.today()
    attendance = db.query(Attendance).options(
        joinedload(Attendance.user),
        joinedload(Attendance.workstation)
    ).filter(
        Attendance.user_id == current_user.id,
        Attendance.date == today
    ).first()
    return attendance

@router.get("/current-status", response_model=dict)
def get_current_status(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    today = date.today()
    attendance = db.query(Attendance).filter(
        Attendance.user_id == current_user.id,
        Attendance.date == today
    ).first()
    
    bound_workstation = None
    if current_user.bound_workstation_id:
        ws = db.query(WorkStation).filter(
            WorkStation.id == current_user.bound_workstation_id
        ).first()
        if ws:
            bound_workstation = {
                "id": ws.id,
                "code": ws.code,
                "name": ws.name,
                "status": ws.status
            }
    
    is_checked_in = attendance is not None and attendance.check_in_time is not None
    is_checked_out = attendance is not None and attendance.check_out_time is not None
    
    current_workstation = None
    if attendance and attendance.workstation_id:
        ws = db.query(WorkStation).filter(
            WorkStation.id == attendance.workstation_id
        ).first()
        if ws:
            current_workstation = {
                "id": ws.id,
                "code": ws.code,
                "name": ws.name
            }
    
    return {
        "is_checked_in": is_checked_in,
        "is_checked_out": is_checked_out,
        "bound_workstation": bound_workstation,
        "current_workstation": current_workstation,
        "today_attendance": attendance
    }

@router.post("/check-in", response_model=AttendanceSchema)
def check_in(
    request: CheckInRequest,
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
    
    workstation_id = request.workstation_id
    
    if not workstation_id:
        if current_user.bound_workstation_id:
            workstation_id = current_user.bound_workstation_id
        else:
            raise HTTPException(status_code=400, detail="请选择工位")
    
    workstation = db.query(WorkStation).filter(
        WorkStation.id == workstation_id,
        WorkStation.is_active == True
    ).first()
    
    if not workstation:
        raise HTTPException(status_code=400, detail="工位不存在或已停用")
    
    if workstation.status == "maintenance":
        raise HTTPException(status_code=400, detail="该工位正在维护中")
    
    if workstation.current_user_id and workstation.current_user_id != current_user.id:
        raise HTTPException(status_code=400, detail="该工位已被占用")
    
    now = datetime.now()
    
    if existing_attendance:
        existing_attendance.check_in_time = now
        existing_attendance.workstation_id = workstation_id
        attendance = existing_attendance
    else:
        new_attendance = Attendance(
            user_id=current_user.id,
            check_in_time=now,
            date=today,
            workstation_id=workstation_id
        )
        db.add(new_attendance)
        attendance = new_attendance
    
    workstation.status = "occupied"
    workstation.current_user_id = current_user.id
    
    db.commit()
    db.refresh(attendance)
    
    return db.query(Attendance).options(
        joinedload(Attendance.user),
        joinedload(Attendance.workstation)
    ).filter(Attendance.id == attendance.id).first()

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
    
    if attendance.workstation_id:
        workstation = db.query(WorkStation).filter(
            WorkStation.id == attendance.workstation_id
        ).first()
        if workstation:
            workstation.status = "available"
            workstation.current_user_id = None
    
    db.commit()
    db.refresh(attendance)
    
    return db.query(Attendance).options(
        joinedload(Attendance.user),
        joinedload(Attendance.workstation)
    ).filter(Attendance.id == attendance.id).first()

@router.post("/force-check-out/{user_id}")
def force_check_out(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not (current_user.role == "teacher" or current_user.role == "admin"):
        raise HTTPException(status_code=403, detail="权限不足")
    
    today = date.today()
    attendance = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.date == today
    ).first()
    
    if not attendance:
        raise HTTPException(status_code=400, detail="该用户今日未签到")
    
    if attendance.check_out_time:
        raise HTTPException(status_code=400, detail="该用户今日已签退")
    
    now = datetime.now()
    attendance.check_out_time = now
    
    if attendance.check_in_time:
        duration = (now - attendance.check_in_time).total_seconds() / 3600
        attendance.duration = round(duration, 2)
    
    if attendance.workstation_id:
        workstation = db.query(WorkStation).filter(
            WorkStation.id == attendance.workstation_id
        ).first()
        if workstation:
            workstation.status = "available"
            workstation.current_user_id = None
    
    db.commit()
    
    return {"message": "强制签退成功"}

@router.post("/bind-workstation/{workstation_id}")
def bind_workstation(
    workstation_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    workstation = db.query(WorkStation).filter(
        WorkStation.id == workstation_id,
        WorkStation.is_active == True
    ).first()
    
    if not workstation:
        raise HTTPException(status_code=400, detail="工位不存在或已停用")
    
    existing_user = db.query(User).filter(
        User.bound_workstation_id == workstation_id,
        User.id != current_user.id
    ).first()
    
    if existing_user:
        raise HTTPException(status_code=400, detail="该工位已被其他用户绑定")
    
    current_user.bound_workstation_id = workstation_id
    db.commit()
    
    return {"message": "绑定成功", "workstation_id": workstation_id}

@router.post("/unbind-workstation")
def unbind_workstation(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not current_user.bound_workstation_id:
        raise HTTPException(status_code=400, detail="您尚未绑定任何工位")
    
    current_user.bound_workstation_id = None
    db.commit()
    
    return {"message": "解绑成功"}

@router.get("/stats/daily", response_model=List[DailyAttendanceStats])
def get_daily_stats(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not (current_user.role == "teacher" or current_user.role == "admin"):
        raise HTTPException(status_code=403, detail="权限不足")
    
    if not date_from:
        date_from = date.today() - timedelta(days=30)
    if not date_to:
        date_to = date.today()
    
    query = db.query(
        Attendance.date,
        func.count(Attendance.id).label('total_records'),
        func.count(Attendance.check_in_time).label('checked_in'),
        func.count(Attendance.check_out_time).label('checked_out'),
        func.avg(Attendance.duration).label('avg_duration'),
        func.sum(Attendance.duration).label('total_duration')
    ).filter(
        Attendance.date >= date_from,
        Attendance.date <= date_to
    ).group_by(Attendance.date).order_by(Attendance.date.desc())
    
    results = query.all()
    
    stats = []
    for row in results:
        stats.append(DailyAttendanceStats(
            date=row.date,
            total_users=row.total_records,
            checked_in=row.checked_in,
            checked_out=row.checked_out,
            avg_duration=round(row.avg_duration or 0, 2),
            total_duration=round(row.total_duration or 0, 2)
        ))
    
    return stats

@router.get("/stats/by-user", response_model=List[UserAttendanceStats])
def get_user_stats(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not (current_user.role == "teacher" or current_user.role == "admin"):
        raise HTTPException(status_code=403, detail="权限不足")
    
    if not date_from:
        date_from = date.today() - timedelta(days=30)
    if not date_to:
        date_to = date.today()
    
    users = db.query(User).filter(User.is_active == True).all()
    
    stats = []
    for user in users:
        query = db.query(Attendance).filter(
            Attendance.user_id == user.id,
            Attendance.date >= date_from,
            Attendance.date <= date_to
        )
        
        attendances = query.all()
        total_days = len(attendances)
        total_duration = sum(a.duration or 0 for a in attendances)
        avg_duration = total_duration / total_days if total_days > 0 else 0
        
        stats.append(UserAttendanceStats(
            user_id=user.id,
            user_name=user.name,
            total_days=total_days,
            total_duration=round(total_duration, 2),
            avg_duration=round(avg_duration, 2),
            late_days=0,
            early_leave_days=0
        ))
    
    return stats

@router.get("/{attendance_id}", response_model=AttendanceSchema)
def read_attendance(
    attendance_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    attendance = db.query(Attendance).options(
        joinedload(Attendance.user),
        joinedload(Attendance.workstation)
    ).filter(Attendance.id == attendance_id).first()
    
    if attendance is None:
        raise HTTPException(status_code=404, detail="考勤记录不存在")
    
    if current_user.role == "student" and attendance.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    return attendance