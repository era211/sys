from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import datetime, date
from app.database import get_db
from app.models.models import WorkStation, User, Attendance
from app.schemas.schemas import (
    WorkStation as WorkStationSchema,
    WorkStationCreate,
    WorkStationUpdate,
    WorkStationUsageStats
)
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("/", response_model=List[WorkStationSchema])
def read_workstations(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(WorkStation).options(
        joinedload(WorkStation.current_user),
        joinedload(WorkStation.bound_user)
    )
    
    if status:
        query = query.filter(WorkStation.status == status)
    if is_active is not None:
        query = query.filter(WorkStation.is_active == is_active)
    
    workstations = query.offset(skip).limit(limit).all()
    return workstations

@router.get("/available", response_model=List[WorkStationSchema])
def read_available_workstations(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    workstations = db.query(WorkStation).options(
        joinedload(WorkStation.current_user),
        joinedload(WorkStation.bound_user)
    ).filter(
        WorkStation.is_active == True,
        WorkStation.status == "available"
    ).all()
    return workstations

@router.get("/status", response_model=dict)
def get_workstations_status(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    total = db.query(WorkStation).filter(WorkStation.is_active == True).count()
    occupied = db.query(WorkStation).filter(
        WorkStation.is_active == True,
        WorkStation.status == "occupied"
    ).count()
    available = db.query(WorkStation).filter(
        WorkStation.is_active == True,
        WorkStation.status == "available"
    ).count()
    maintenance = db.query(WorkStation).filter(
        WorkStation.is_active == True,
        WorkStation.status == "maintenance"
    ).count()
    
    return {
        "total": total,
        "occupied": occupied,
        "available": available,
        "maintenance": maintenance
    }

@router.get("/{workstation_id}", response_model=WorkStationSchema)
def read_workstation(
    workstation_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    workstation = db.query(WorkStation).options(
        joinedload(WorkStation.current_user),
        joinedload(WorkStation.bound_user)
    ).filter(WorkStation.id == workstation_id).first()
    
    if workstation is None:
        raise HTTPException(status_code=404, detail="工位不存在")
    
    return workstation

@router.post("/", response_model=WorkStationSchema)
def create_workstation(
    workstation: WorkStationCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not (current_user.role == "teacher" or current_user.role == "admin"):
        raise HTTPException(status_code=403, detail="权限不足")
    
    existing = db.query(WorkStation).filter(WorkStation.code == workstation.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="工位编号已存在")
    
    new_workstation = WorkStation(
        code=workstation.code,
        name=workstation.name,
        location=workstation.location,
        row=workstation.row,
        col=workstation.col,
        status=workstation.status,
        description=workstation.description,
        is_active=workstation.is_active
    )
    db.add(new_workstation)
    db.commit()
    db.refresh(new_workstation)
    
    return db.query(WorkStation).options(
        joinedload(WorkStation.current_user),
        joinedload(WorkStation.bound_user)
    ).filter(WorkStation.id == new_workstation.id).first()

@router.put("/{workstation_id}", response_model=WorkStationSchema)
def update_workstation(
    workstation_id: int,
    workstation: WorkStationUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not (current_user.role == "teacher" or current_user.role == "admin"):
        raise HTTPException(status_code=403, detail="权限不足")
    
    db_workstation = db.query(WorkStation).filter(WorkStation.id == workstation_id).first()
    
    if db_workstation is None:
        raise HTTPException(status_code=404, detail="工位不存在")
    
    update_data = workstation.model_dump(exclude_unset=True)
    
    if "code" in update_data and update_data["code"] != db_workstation.code:
        existing = db.query(WorkStation).filter(
            WorkStation.code == update_data["code"],
            WorkStation.id != workstation_id
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="工位编号已存在")
    
    for key, value in update_data.items():
        setattr(db_workstation, key, value)
    
    db.commit()
    db.refresh(db_workstation)
    
    return db.query(WorkStation).options(
        joinedload(WorkStation.current_user),
        joinedload(WorkStation.bound_user)
    ).filter(WorkStation.id == workstation_id).first()

@router.delete("/{workstation_id}")
def delete_workstation(
    workstation_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not (current_user.role == "teacher" or current_user.role == "admin"):
        raise HTTPException(status_code=403, detail="权限不足")
    
    workstation = db.query(WorkStation).filter(WorkStation.id == workstation_id).first()
    
    if workstation is None:
        raise HTTPException(status_code=404, detail="工位不存在")
    
    db.delete(workstation)
    db.commit()
    
    return {"message": "删除成功"}

@router.post("/init-default")
def init_default_workstations(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not (current_user.role == "teacher" or current_user.role == "admin"):
        raise HTTPException(status_code=403, detail="权限不足")
    
    existing_count = db.query(WorkStation).count()
    if existing_count > 0:
        raise HTTPException(status_code=400, detail="工位已存在，无需初始化")
    
    workstations = []
    rows = 8
    cols = 5
    
    for row in range(1, rows + 1):
        for col in range(1, cols + 1):
            code = f"W{row:02d}-{col:02d}"
            name = f"工位 {row}排{col}列"
            workstations.append(WorkStation(
                code=code,
                name=name,
                row=row,
                col=col,
                status="available",
                is_active=True
            ))
    
    for ws in workstations:
        db.add(ws)
    db.commit()
    
    return {"message": f"成功初始化 {len(workstations)} 个工位", "count": len(workstations)}

@router.get("/stats/usage", response_model=List[WorkStationUsageStats])
def get_workstation_usage_stats(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not (current_user.role == "teacher" or current_user.role == "admin"):
        raise HTTPException(status_code=403, detail="权限不足")
    
    workstations = db.query(WorkStation).filter(WorkStation.is_active == True).all()
    
    stats = []
    for ws in workstations:
        query = db.query(Attendance).filter(Attendance.workstation_id == ws.id)
        
        if date_from:
            query = query.filter(Attendance.date >= date_from)
        if date_to:
            query = query.filter(Attendance.date <= date_to)
        
        attendances = query.all()
        total_uses = len(attendances)
        total_duration = sum(a.duration or 0 for a in attendances)
        avg_duration = total_duration / total_uses if total_uses > 0 else 0
        
        current_user_name = None
        if ws.current_user_id:
            user = db.query(User).filter(User.id == ws.current_user_id).first()
            if user:
                current_user_name = user.name
        
        stats.append(WorkStationUsageStats(
            workstation_id=ws.id,
            workstation_code=ws.code,
            workstation_name=ws.name,
            total_uses=total_uses,
            total_duration=round(total_duration, 2),
            avg_duration=round(avg_duration, 2),
            current_user=current_user_name
        ))
    
    return stats