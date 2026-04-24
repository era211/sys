from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import Laboratory, User
from app.schemas.schemas import Laboratory as LaboratorySchema, LaboratoryCreate, LaboratoryUpdate
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("/", response_model=List[LaboratorySchema])
def read_laboratories(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(Laboratory)
    if status:
        query = query.filter(Laboratory.status == status)
    laboratories = query.offset(skip).limit(limit).all()
    return laboratories

@router.get("/{lab_id}", response_model=LaboratorySchema)
def read_laboratory(
    lab_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    laboratory = db.query(Laboratory).filter(Laboratory.id == lab_id).first()
    if laboratory is None:
        raise HTTPException(status_code=404, detail="实验室不存在")
    return laboratory

@router.post("/", response_model=LaboratorySchema)
def create_laboratory(
    lab_data: LaboratoryCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    existing_lab = db.query(Laboratory).filter(Laboratory.code == lab_data.code).first()
    if existing_lab:
        raise HTTPException(status_code=400, detail="实验室编号已存在")
    
    new_lab = Laboratory(**lab_data.dict())
    db.add(new_lab)
    db.commit()
    db.refresh(new_lab)
    return new_lab

@router.put("/{lab_id}", response_model=LaboratorySchema)
def update_laboratory(
    lab_id: int,
    lab_data: LaboratoryUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    laboratory = db.query(Laboratory).filter(Laboratory.id == lab_id).first()
    if laboratory is None:
        raise HTTPException(status_code=404, detail="实验室不存在")
    
    update_data = lab_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(laboratory, key, value)
    
    db.commit()
    db.refresh(laboratory)
    return laboratory

@router.delete("/{lab_id}")
def delete_laboratory(
    lab_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    
    laboratory = db.query(Laboratory).filter(Laboratory.id == lab_id).first()
    if laboratory is None:
        raise HTTPException(status_code=404, detail="实验室不存在")
    
    db.delete(laboratory)
    db.commit()
    return {"message": "实验室已删除"}