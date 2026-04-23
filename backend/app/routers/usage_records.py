from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from typing import List, Optional
from datetime import date
from app.database import get_db
from app.models.models import UsageRecord
from app.schemas.schemas import (
    UsageRecord as UsageRecordSchema,
    UsageRecordCreate
)
from app.routers.auth import get_current_active_user
from app.models.models import User

router = APIRouter()

@router.get("/", response_model=List[UsageRecordSchema])
def read_usage_records(
    skip: int = 0,
    limit: int = 100,
    server_id: Optional[int] = None,
    user_id: Optional[int] = None,
    task_id: Optional[int] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(UsageRecord).options(
        joinedload(UsageRecord.server),
        joinedload(UsageRecord.user),
        joinedload(UsageRecord.task)
    )
    
    if server_id:
        query = query.filter(UsageRecord.server_id == server_id)
    if task_id:
        query = query.filter(UsageRecord.task_id == task_id)
    
    if user_id and (current_user.role == "admin" or current_user.role == "teacher"):
        query = query.filter(UsageRecord.user_id == user_id)
    elif user_id is None and current_user.role == "student":
        query = query.filter(UsageRecord.user_id == current_user.id)
    
    if date_from:
        query = query.filter(UsageRecord.record_date >= date_from)
    if date_to:
        query = query.filter(UsageRecord.record_date <= date_to)
    
    records = query.order_by(UsageRecord.record_date.desc(), UsageRecord.id).offset(skip).limit(limit).all()
    return records

@router.get("/my", response_model=List[UsageRecordSchema])
def read_my_usage_records(
    skip: int = 0,
    limit: int = 100,
    server_id: Optional[int] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(UsageRecord).options(
        joinedload(UsageRecord.server),
        joinedload(UsageRecord.user),
        joinedload(UsageRecord.task)
    ).filter(UsageRecord.user_id == current_user.id)
    
    if server_id:
        query = query.filter(UsageRecord.server_id == server_id)
    if date_from:
        query = query.filter(UsageRecord.record_date >= date_from)
    if date_to:
        query = query.filter(UsageRecord.record_date <= date_to)
    
    records = query.order_by(UsageRecord.record_date.desc(), UsageRecord.id).offset(skip).limit(limit).all()
    return records

@router.get("/{record_id}", response_model=UsageRecordSchema)
def read_usage_record(
    record_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    record = db.query(UsageRecord).options(
        joinedload(UsageRecord.server),
        joinedload(UsageRecord.user),
        joinedload(UsageRecord.task)
    ).filter(UsageRecord.id == record_id).first()
    
    if record is None:
        raise HTTPException(status_code=404, detail="使用记录不存在")
    
    if current_user.role == "student" and record.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    return record

@router.get("/stats/summary")
def get_usage_summary(
    server_id: Optional[int] = None,
    user_id: Optional[int] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    from sqlalchemy import func
    
    query = db.query(
        func.sum(UsageRecord.cpu_usage_hours).label("total_cpu_hours"),
        func.sum(UsageRecord.gpu_usage_hours).label("total_gpu_hours"),
        func.sum(UsageRecord.memory_usage_gb_hours).label("total_memory_gb_hours"),
        func.sum(UsageRecord.storage_usage_tb_hours).label("total_storage_tb_hours"),
        func.sum(UsageRecord.network_upload_gb).label("total_upload_gb"),
        func.sum(UsageRecord.network_download_gb).label("total_download_gb"),
        func.count(UsageRecord.id).label("total_records"),
        func.avg(UsageRecord.peak_cpu_percent).label("avg_cpu_percent"),
        func.avg(UsageRecord.peak_memory_percent).label("avg_memory_percent"),
        func.avg(UsageRecord.peak_gpu_percent).label("avg_gpu_percent")
    )
    
    if server_id:
        query = query.filter(UsageRecord.server_id == server_id)
    
    if user_id and (current_user.role == "admin" or current_user.role == "teacher"):
        query = query.filter(UsageRecord.user_id == user_id)
    elif user_id is None and current_user.role == "student":
        query = query.filter(UsageRecord.user_id == current_user.id)
    
    if date_from:
        query = query.filter(UsageRecord.record_date >= date_from)
    if date_to:
        query = query.filter(UsageRecord.record_date <= date_to)
    
    result = query.first()
    
    return {
        "total_cpu_hours": float(result.total_cpu_hours or 0),
        "total_gpu_hours": float(result.total_gpu_hours or 0),
        "total_memory_gb_hours": float(result.total_memory_gb_hours or 0),
        "total_storage_tb_hours": float(result.total_storage_tb_hours or 0),
        "total_upload_gb": float(result.total_upload_gb or 0),
        "total_download_gb": float(result.total_download_gb or 0),
        "total_records": int(result.total_records or 0),
        "avg_cpu_percent": float(result.avg_cpu_percent or 0),
        "avg_memory_percent": float(result.avg_memory_percent or 0),
        "avg_gpu_percent": float(result.avg_gpu_percent or 0)
    }

@router.post("/", response_model=UsageRecordSchema)
def create_usage_record(
    record_data: UsageRecordCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    new_record = UsageRecord(**record_data.dict())
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    
    record = db.query(UsageRecord).options(
        joinedload(UsageRecord.server),
        joinedload(UsageRecord.user),
        joinedload(UsageRecord.task)
    ).filter(UsageRecord.id == new_record.id).first()
    
    return record
