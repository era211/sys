from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from typing import List, Optional
from datetime import date, datetime
from app.database import get_db
from app.models.models import User, FinanceRecord, FinanceCategory, FinanceOperationLog, Laboratory
from app.schemas.schemas import (
    FinanceRecord as FinanceRecordSchema,
    FinanceRecordCreate,
    FinanceRecordUpdate,
    FinanceStats,
    FinanceCategoryStats,
    FinanceMonthlyStats,
    FinanceDailyStats,
    FinanceOperationLog as FinanceOperationLogSchema
)
from app.routers.auth import get_current_active_user
from app.utils.permissions import (
    Module,
    Permission,
    has_permission
)
import json

router = APIRouter()

def check_permission(current_user: User, module: Module, permission: Permission):
    if not has_permission(current_user.role, module, permission):
        raise HTTPException(status_code=403, detail="权限不足")

def generate_record_no(db: Session) -> str:
    today = date.today()
    date_str = today.strftime("%Y%m%d")
    
    count = db.query(FinanceRecord).filter(
        func.date(FinanceRecord.created_at) == today
    ).count()
    
    return f"FIN{date_str}{count + 1:04d}"

def get_latest_balance(db: Session) -> float:
    latest_record = db.query(FinanceRecord).order_by(
        desc(FinanceRecord.date),
        desc(FinanceRecord.id)
    ).first()
    
    return latest_record.balance if latest_record else 0.0

def log_operation(
    db: Session,
    current_user: User,
    request: Request,
    action: str,
    record_id: Optional[int] = None,
    action_details: Optional[str] = None,
    old_value: Optional[dict] = None,
    new_value: Optional[dict] = None
):
    log = FinanceOperationLog(
        record_id=record_id,
        action=action,
        action_details=action_details,
        old_value=json.dumps(old_value, ensure_ascii=False) if old_value else None,
        new_value=json.dumps(new_value, ensure_ascii=False) if new_value else None,
        user_id=current_user.id,
        user_name=current_user.name,
        user_role=current_user.role,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("User-Agent")
    )
    db.add(log)
    db.commit()

@router.get("/", response_model=List[FinanceRecordSchema])
def read_records(
    skip: int = 0,
    limit: int = 100,
    type: Optional[str] = None,
    category_id: Optional[int] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    is_approved: Optional[bool] = None,
    laboratory_id: Optional[int] = None,
    sort_by: Optional[str] = "date",
    sort_order: Optional[str] = "desc",
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    query = db.query(FinanceRecord)
    
    if type:
        query = query.filter(FinanceRecord.type == type)
    if category_id:
        query = query.filter(FinanceRecord.category_id == category_id)
    if date_from:
        query = query.filter(FinanceRecord.date >= date_from)
    if date_to:
        query = query.filter(FinanceRecord.date <= date_to)
    if is_approved is not None:
        query = query.filter(FinanceRecord.is_approved == is_approved)
    if laboratory_id:
        query = query.filter(FinanceRecord.laboratory_id == laboratory_id)
    
    sort_column = getattr(FinanceRecord, sort_by, FinanceRecord.date)
    if sort_order == "desc":
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))
    
    records = query.offset(skip).limit(limit).all()
    return records

@router.get("/{record_id}", response_model=FinanceRecordSchema)
def read_record(
    record_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    record = db.query(FinanceRecord).filter(FinanceRecord.id == record_id).first()
    if record is None:
        raise HTTPException(status_code=404, detail="记录不存在")
    return record

@router.post("/", response_model=FinanceRecordSchema)
def create_record(
    request: Request,
    record_data: FinanceRecordCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.CREATE)
    
    category = db.query(FinanceCategory).filter(
        FinanceCategory.id == record_data.category_id
    ).first()
    if not category:
        raise HTTPException(status_code=400, detail="类别不存在")
    
    if category.type != record_data.type:
        raise HTTPException(status_code=400, detail="类别类型与记录类型不匹配")
    
    record_no = generate_record_no(db)
    current_balance = get_latest_balance(db)
    
    amount = record_data.amount
    if record_data.type == "income":
        new_balance = current_balance + amount
    else:
        new_balance = current_balance - amount
    
    new_record = FinanceRecord(
        **record_data.dict(),
        record_no=record_no,
        balance=new_balance,
        user_id=current_user.id,
        is_approved=True
    )
    
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    
    log_operation(
        db, current_user, request,
        action="create",
        record_id=new_record.id,
        action_details=f"创建经费记录: {new_record.record_no}",
        new_value={
            "record_no": new_record.record_no,
            "type": new_record.type,
            "amount": new_record.amount,
            "date": str(new_record.date),
            "description": new_record.description
        }
    )
    
    return new_record

@router.put("/{record_id}", response_model=FinanceRecordSchema)
def update_record(
    request: Request,
    record_id: int,
    record_data: FinanceRecordUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.EDIT)
    
    record = db.query(FinanceRecord).filter(FinanceRecord.id == record_id).first()
    if record is None:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    old_value = {
        "record_no": record.record_no,
        "type": record.type,
        "amount": record.amount,
        "date": str(record.date),
        "description": record.description,
        "category_id": record.category_id
    }
    
    update_data = record_data.dict(exclude_unset=True)
    
    if "category_id" in update_data:
        category = db.query(FinanceCategory).filter(
            FinanceCategory.id == update_data["category_id"]
        ).first()
        if not category:
            raise HTTPException(status_code=400, detail="类别不存在")
    
    for key, value in update_data.items():
        setattr(record, key, value)
    
    db.commit()
    db.refresh(record)
    
    log_operation(
        db, current_user, request,
        action="update",
        record_id=record.id,
        action_details=f"更新经费记录: {record.record_no}",
        old_value=old_value,
        new_value={
            "record_no": record.record_no,
            "type": record.type,
            "amount": record.amount,
            "date": str(record.date),
            "description": record.description
        }
    )
    
    return record

@router.delete("/{record_id}")
def delete_record(
    request: Request,
    record_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.DELETE)
    
    record = db.query(FinanceRecord).filter(FinanceRecord.id == record_id).first()
    if record is None:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    old_value = {
        "record_no": record.record_no,
        "type": record.type,
        "amount": record.amount,
        "date": str(record.date)
    }
    
    db.delete(record)
    db.commit()
    
    log_operation(
        db, current_user, request,
        action="delete",
        record_id=record.id,
        action_details=f"删除经费记录: {record.record_no}",
        old_value=old_value
    )
    
    return {"message": "记录已删除"}

@router.get("/stats/summary", response_model=FinanceStats)
def get_stats_summary(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    category_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    query = db.query(FinanceRecord)
    
    if date_from:
        query = query.filter(FinanceRecord.date >= date_from)
    if date_to:
        query = query.filter(FinanceRecord.date <= date_to)
    if category_id:
        query = query.filter(FinanceRecord.category_id == category_id)
    
    income_query = query.filter(FinanceRecord.type == "income")
    expense_query = query.filter(FinanceRecord.type == "expense")
    
    total_income = db.query(func.sum(FinanceRecord.amount)).filter(
        FinanceRecord.id.in_([r.id for r in income_query.all()])
    ).scalar() or 0.0
    
    total_expense = db.query(func.sum(FinanceRecord.amount)).filter(
        FinanceRecord.id.in_([r.id for r in expense_query.all()])
    ).scalar() or 0.0
    
    income_count = income_query.count()
    expense_count = expense_query.count()
    total_records = query.count()
    
    latest_balance = get_latest_balance(db)
    
    return FinanceStats(
        total_income=total_income,
        total_expense=total_expense,
        net_balance=latest_balance,
        total_records=total_records,
        income_count=income_count,
        expense_count=expense_count
    )

@router.get("/stats/by-category", response_model=List[FinanceCategoryStats])
def get_stats_by_category(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    type: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    query = db.query(
        FinanceCategory.id,
        FinanceCategory.name,
        FinanceCategory.code,
        FinanceCategory.type,
        func.sum(FinanceRecord.amount).label("total_amount"),
        func.count(FinanceRecord.id).label("record_count")
    ).join(
        FinanceRecord, FinanceCategory.id == FinanceRecord.category_id
    )
    
    if date_from:
        query = query.filter(FinanceRecord.date >= date_from)
    if date_to:
        query = query.filter(FinanceRecord.date <= date_to)
    if type:
        query = query.filter(FinanceRecord.type == type)
    
    query = query.group_by(
        FinanceCategory.id,
        FinanceCategory.name,
        FinanceCategory.code,
        FinanceCategory.type
    )
    
    results = query.all()
    
    return [
        FinanceCategoryStats(
            category_id=row.id,
            category_name=row.name,
            category_code=row.code,
            type=row.type,
            total_amount=row.total_amount or 0.0,
            record_count=row.record_count
        )
        for row in results
    ]

@router.get("/stats/monthly", response_model=List[FinanceMonthlyStats])
def get_stats_monthly(
    year: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    if not year:
        year = datetime.now().year
    
    query = db.query(
        func.strftime("%Y-%m", FinanceRecord.date).label("month"),
        func.sum(func.case((FinanceRecord.type == "income", FinanceRecord.amount), else_=0)).label("total_income"),
        func.sum(func.case((FinanceRecord.type == "expense", FinanceRecord.amount), else_=0)).label("total_expense"),
        func.count(FinanceRecord.id).label("record_count")
    ).filter(
        func.extract("year", FinanceRecord.date) == year
    ).group_by(
        func.strftime("%Y-%m", FinanceRecord.date)
    ).order_by(
        func.strftime("%Y-%m", FinanceRecord.date)
    )
    
    results = query.all()
    
    return [
        FinanceMonthlyStats(
            month=row.month,
            total_income=row.total_income or 0.0,
            total_expense=row.total_expense or 0.0,
            net_balance=(row.total_income or 0.0) - (row.total_expense or 0.0),
            record_count=row.record_count
        )
        for row in results
    ]

@router.get("/stats/daily", response_model=List[FinanceDailyStats])
def get_stats_daily(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    query = db.query(
        FinanceRecord.date,
        func.sum(func.case((FinanceRecord.type == "income", FinanceRecord.amount), else_=0)).label("total_income"),
        func.sum(func.case((FinanceRecord.type == "expense", FinanceRecord.amount), else_=0)).label("total_expense"),
        func.count(FinanceRecord.id).label("record_count")
    )
    
    if date_from:
        query = query.filter(FinanceRecord.date >= date_from)
    if date_to:
        query = query.filter(FinanceRecord.date <= date_to)
    
    query = query.group_by(FinanceRecord.date).order_by(FinanceRecord.date)
    
    results = query.all()
    
    return [
        FinanceDailyStats(
            date=row.date,
            total_income=row.total_income or 0.0,
            total_expense=row.total_expense or 0.0,
            net_balance=(row.total_income or 0.0) - (row.total_expense or 0.0),
            record_count=row.record_count
        )
        for row in results
    ]
