from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import User, FinanceCategory
from app.schemas.schemas import (
    FinanceCategory as FinanceCategorySchema,
    FinanceCategoryCreate,
    FinanceCategoryUpdate
)
from app.routers.auth import get_current_active_user
from app.utils.permissions import (
    Module,
    Permission,
    has_permission,
    can_view,
    can_create,
    can_edit,
    can_delete
)

router = APIRouter()

def check_permission(current_user: User, module: Module, permission: Permission):
    if not has_permission(current_user.role, module, permission):
        raise HTTPException(status_code=403, detail="权限不足")

@router.get("/", response_model=List[FinanceCategorySchema])
def read_categories(
    skip: int = 0,
    limit: int = 100,
    type: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    query = db.query(FinanceCategory)
    
    if type:
        query = query.filter(FinanceCategory.type == type)
    if is_active is not None:
        query = query.filter(FinanceCategory.is_active == is_active)
    
    categories = query.order_by(FinanceCategory.sort_order).offset(skip).limit(limit).all()
    return categories

@router.get("/tree", response_model=List[FinanceCategorySchema])
def read_categories_tree(
    type: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    query = db.query(FinanceCategory).filter(FinanceCategory.parent_id == None)
    
    if type:
        query = query.filter(FinanceCategory.type == type)
    
    categories = query.order_by(FinanceCategory.sort_order).all()
    return categories

@router.get("/{category_id}", response_model=FinanceCategorySchema)
def read_category(
    category_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.VIEW)
    
    category = db.query(FinanceCategory).filter(FinanceCategory.id == category_id).first()
    if category is None:
        raise HTTPException(status_code=404, detail="类别不存在")
    return category

@router.post("/", response_model=FinanceCategorySchema)
def create_category(
    category_data: FinanceCategoryCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.CREATE)
    
    existing_category = db.query(FinanceCategory).filter(
        FinanceCategory.code == category_data.code
    ).first()
    if existing_category:
        raise HTTPException(status_code=400, detail="类别代码已存在")
    
    if category_data.parent_id:
        parent = db.query(FinanceCategory).filter(
            FinanceCategory.id == category_data.parent_id
        ).first()
        if not parent:
            raise HTTPException(status_code=400, detail="父类别不存在")
    
    new_category = FinanceCategory(**category_data.dict())
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category

@router.put("/{category_id}", response_model=FinanceCategorySchema)
def update_category(
    category_id: int,
    category_data: FinanceCategoryUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.EDIT)
    
    category = db.query(FinanceCategory).filter(FinanceCategory.id == category_id).first()
    if category is None:
        raise HTTPException(status_code=404, detail="类别不存在")
    
    if category_data.parent_id and category_data.parent_id == category_id:
        raise HTTPException(status_code=400, detail="不能将自己设为父类别")
    
    update_data = category_data.dict(exclude_unset=True)
    
    for key, value in update_data.items():
        setattr(category, key, value)
    
    db.commit()
    db.refresh(category)
    return category

@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.DELETE)
    
    category = db.query(FinanceCategory).filter(FinanceCategory.id == category_id).first()
    if category is None:
        raise HTTPException(status_code=404, detail="类别不存在")
    
    if category.records:
        raise HTTPException(status_code=400, detail="该类别下存在经费记录，无法删除")
    
    if category.children:
        raise HTTPException(status_code=400, detail="该类别下存在子类别，无法删除")
    
    db.delete(category)
    db.commit()
    return {"message": "类别已删除"}

@router.post("/init-default")
def init_default_categories(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.FINANCE, Permission.CREATE)
    
    existing_count = db.query(FinanceCategory).count()
    if existing_count > 0:
        raise HTTPException(status_code=400, detail="已存在类别数据，无需初始化")
    
    default_categories = [
        {"name": "科研经费", "code": "INCOME_001", "type": "income", "description": "科研项目经费收入"},
        {"name": "设备采购", "code": "EXPENSE_001", "type": "expense", "description": "设备采购支出"},
        {"name": "耗材采购", "code": "EXPENSE_002", "type": "expense", "description": "实验耗材采购支出"},
        {"name": "维护费用", "code": "EXPENSE_003", "type": "expense", "description": "设备维护费用"},
        {"name": "差旅费", "code": "EXPENSE_004", "type": "expense", "description": "出差旅费"},
        {"name": "会议费", "code": "EXPENSE_005", "type": "expense", "description": "会议费用"},
        {"name": "论文版面费", "code": "EXPENSE_006", "type": "expense", "description": "论文发表费用"},
        {"name": "其他收入", "code": "INCOME_002", "type": "income", "description": "其他收入"},
        {"name": "其他支出", "code": "EXPENSE_007", "type": "expense", "description": "其他支出"},
    ]
    
    for cat_data in default_categories:
        category = FinanceCategory(**cat_data)
        db.add(category)
    
    db.commit()
    return {"message": f"成功初始化 {len(default_categories)} 个默认类别"}
