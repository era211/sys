from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import LabMember
from app.schemas.schemas import (
    LabMember as LabMemberSchema,
    LabMemberCreate,
    LabMemberUpdate
)
from app.routers.auth import get_current_active_user
from app.models.models import User

router = APIRouter()

@router.get("/", response_model=List[LabMemberSchema])
def read_lab_members(
    skip: int = 0,
    limit: int = 100,
    lab_profile_id: Optional[int] = None,
    status: Optional[str] = None,
    degree: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(LabMember)
    if lab_profile_id:
        query = query.filter(LabMember.lab_profile_id == lab_profile_id)
    if status:
        query = query.filter(LabMember.status == status)
    if degree:
        query = query.filter(LabMember.degree == degree)
    members = query.order_by(LabMember.sort_order, LabMember.id).offset(skip).limit(limit).all()
    return members

@router.get("/{member_id}", response_model=LabMemberSchema)
def read_lab_member(
    member_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    member = db.query(LabMember).filter(LabMember.id == member_id).first()
    if member is None:
        raise HTTPException(status_code=404, detail="实验室成员不存在")
    return member

@router.post("/", response_model=LabMemberSchema)
def create_lab_member(
    member_data: LabMemberCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    new_member = LabMember(**member_data.dict())
    db.add(new_member)
    db.commit()
    db.refresh(new_member)
    return new_member

@router.put("/{member_id}", response_model=LabMemberSchema)
def update_lab_member(
    member_id: int,
    member_data: LabMemberUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    member = db.query(LabMember).filter(LabMember.id == member_id).first()
    if member is None:
        raise HTTPException(status_code=404, detail="实验室成员不存在")
    
    update_data = member_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(member, key, value)
    
    db.commit()
    db.refresh(member)
    return member

@router.delete("/{member_id}")
def delete_lab_member(
    member_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    
    member = db.query(LabMember).filter(LabMember.id == member_id).first()
    if member is None:
        raise HTTPException(status_code=404, detail="实验室成员不存在")
    
    db.delete(member)
    db.commit()
    return {"message": "实验室成员已删除"}
