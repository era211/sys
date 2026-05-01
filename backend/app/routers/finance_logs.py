from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional
from datetime import date, datetime
from app.database import get_db
from app.models.models import User, FinanceOperationLog
from app.schemas.schemas import (
    FinanceOperationLog as FinanceOperationLogSchema
)
from app.routers.auth import get_current_active_user
from app.utils.permissions import (
    Module,
    Permission,
    has_permission
)

router = APIRouter()

def check_permission(current_user: User, module: Module, permission: Permission):
    if not has_permission(current_user.role, module, permission):
        raise HTTPException(status_code=403, detail="权限不足")

@router.get("/", response_model=List[FinanceOperationLogSchema])
def read_logs(
    skip: int = 0,
    limit: int = 100,
    action: Optional[str] = None,
    user_id: Optional[int] = None,
    user_role: Optional[str] = None,
    record_id: Optional[int] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    query = db.query(FinanceOperationLog)
    
    if action:
        query = query.filter(FinanceOperationLog.action == action)
    if user_id:
        query = query.filter(FinanceOperationLog.user_id == user_id)
    if user_role:
        query = query.filter(FinanceOperationLog.user_role == user_role)
    if record_id:
        query = query.filter(FinanceOperationLog.record_id == record_id)
    if date_from:
        query = query.filter(func.date(FinanceOperationLog.created_at) >= date_from)
    if date_to:
        query = query.filter(func.date(FinanceOperationLog.created_at) <= date_to)
    
    logs = query.order_by(desc(FinanceOperationLog.created_at)).offset(skip).limit(limit).all()
    return logs

@router.get("/{log_id}", response_model=FinanceOperationLogSchema)
def read_log(
    log_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    log = db.query(FinanceOperationLog).filter(FinanceOperationLog.id == log_id).first()
    if log is None:
        raise HTTPException(status_code=404, detail="日志不存在")
    return log

@router.get("/record/{record_id}", response_model=List[FinanceOperationLogSchema])
def read_logs_by_record(
    record_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    logs = db.query(FinanceOperationLog).filter(
        FinanceOperationLog.record_id == record_id
    ).order_by(
        desc(FinanceOperationLog.created_at)
    ).offset(skip).limit(limit).all()
    
    return logs

@router.get("/stats/actions")
def get_action_stats(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    query = db.query(
        FinanceOperationLog.action,
        func.count(FinanceOperationLog.id).label("count")
    )
    
    if date_from:
        query = query.filter(func.date(FinanceOperationLog.created_at) >= date_from)
    if date_to:
        query = query.filter(func.date(FinanceOperationLog.created_at) <= date_to)
    
    query = query.group_by(FinanceOperationLog.action)
    
    results = query.all()
    
    return {
        "stats": [{"action": row.action, "count": row.count} for row in results],
        "total": sum(row.count for row in results)
    }

@router.get("/stats/users")
def get_user_stats(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    limit: int = 10,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    query = db.query(
        FinanceOperationLog.user_id,
        FinanceOperationLog.user_name,
        FinanceOperationLog.user_role,
        func.count(FinanceOperationLog.id).label("count")
    )
    
    if date_from:
        query = query.filter(func.date(FinanceOperationLog.created_at) >= date_from)
    if date_to:
        query = query.filter(func.date(FinanceOperationLog.created_at) <= date_to)
    
    query = query.group_by(
        FinanceOperationLog.user_id,
        FinanceOperationLog.user_name,
        FinanceOperationLog.user_role
    ).order_by(
        desc(func.count(FinanceOperationLog.id))
    ).limit(limit)
    
    results = query.all()
    
    return {
        "stats": [
            {
                "user_id": row.user_id,
                "user_name": row.user_name,
                "user_role": row.user_role,
                "operation_count": row.count
            }
            for row in results
        ]
    }
