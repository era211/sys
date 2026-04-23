from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime, timedelta
from app.database import get_db
from app.models.models import User, Laboratory, Device, Experiment, Reservation, Attendance
from app.schemas.schemas import DashboardStats
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    today = date.today()
    
    total_users = db.query(User).count()
    total_laboratories = db.query(Laboratory).count()
    total_devices = db.query(Device).count()
    total_experiments = db.query(Experiment).count()
    
    today_attendances = db.query(Attendance).filter(
        Attendance.date == today
    ).count()
    
    pending_reservations = db.query(Reservation).filter(
        Reservation.status == "pending"
    ).count()
    
    active_devices = db.query(Device).filter(
        Device.status == "in_use"
    ).count()
    
    maintenance_devices = db.query(Device).filter(
        Device.status == "maintenance"
    ).count()
    
    return DashboardStats(
        total_users=total_users,
        total_laboratories=total_laboratories,
        total_devices=total_devices,
        total_experiments=total_experiments,
        today_attendances=today_attendances,
        pending_reservations=pending_reservations,
        active_devices=active_devices,
        maintenance_devices=maintenance_devices
    )

@router.get("/recent-activities")
def get_recent_activities(
    limit: int = 10,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    activities = []
    
    recent_experiments = db.query(Experiment).order_by(
        Experiment.created_at.desc()
    ).limit(limit).all()
    
    for exp in recent_experiments:
        activities.append({
            "id": exp.id,
            "type": "experiment",
            "title": f"实验: {exp.title}",
            "status": exp.status,
            "created_at": exp.created_at
        })
    
    recent_reservations = db.query(Reservation).order_by(
        Reservation.created_at.desc()
    ).limit(limit).all()
    
    for res in recent_reservations:
        activities.append({
            "id": res.id,
            "type": "reservation",
            "title": f"预约: {res.title}",
            "status": res.status,
            "created_at": res.created_at
        })
    
    activities.sort(key=lambda x: x["created_at"], reverse=True)
    return activities[:limit]

@router.get("/monthly-stats")
def get_monthly_stats(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    today = date.today()
    first_day = today.replace(day=1)
    
    monthly_attendances = db.query(
        func.date(Attendance.date).label('date'),
        func.count(Attendance.id).label('count')
    ).filter(
        Attendance.date >= first_day
    ).group_by(
        func.date(Attendance.date)
    ).all()
    
    monthly_experiments = db.query(
        func.date(Experiment.created_at).label('date'),
        func.count(Experiment.id).label('count')
    ).filter(
        Experiment.created_at >= first_day
    ).group_by(
        func.date(Experiment.created_at)
    ).all()
    
    return {
        "attendances": [{"date": str(row.date), "count": row.count} for row in monthly_attendances],
        "experiments": [{"date": str(row.date), "count": row.count} for row in monthly_experiments]
    }

@router.get("/device-distribution")
def get_device_distribution(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    status_distribution = db.query(
        Device.status,
        func.count(Device.id).label('count')
    ).group_by(Device.status).all()
    
    type_distribution = db.query(
        Device.type,
        func.count(Device.id).label('count')
    ).filter(Device.type != None).group_by(Device.type).all()
    
    return {
        "status": [{"status": row.status, "count": row.count} for row in status_distribution],
        "type": [{"type": row.type, "count": row.count} for row in type_distribution]
    }