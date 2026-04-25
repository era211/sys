from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from typing import List, Optional
from app.database import get_db
from app.models.models import LabProfile, Teacher, ResearchDirection, ResearchAchievement, LabMember, TeamActivity
from app.schemas.schemas import (
    LabProfile as LabProfileSchema,
    LabProfileCreate,
    LabProfileUpdate,
    LabProfileDetail
)
from app.routers.auth import get_current_active_user
from app.models.models import User

router = APIRouter()

@router.get("/", response_model=List[LabProfileSchema])
def read_lab_profiles(
    skip: int = 0,
    limit: int = 100,
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(LabProfile)
    if is_active is not None:
        query = query.filter(LabProfile.is_active == is_active)
    lab_profiles = query.order_by(LabProfile.sort_order, LabProfile.id).offset(skip).limit(limit).all()
    return lab_profiles

@router.get("/{profile_id}", response_model=LabProfileDetail)
def read_lab_profile(
    profile_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    lab_profile = db.query(LabProfile).options(
        joinedload(LabProfile.teachers),
        joinedload(LabProfile.research_directions),
        joinedload(LabProfile.achievements),
        joinedload(LabProfile.members),
        joinedload(LabProfile.team_activities)
    ).filter(LabProfile.id == profile_id).first()
    if lab_profile is None:
        raise HTTPException(status_code=404, detail="实验室简介不存在")
    return lab_profile

@router.post("/", response_model=LabProfileSchema)
def create_lab_profile(
    profile_data: LabProfileCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    existing = db.query(LabProfile).filter(LabProfile.code == profile_data.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="实验室编号已存在")
    
    new_profile = LabProfile(**profile_data.dict())
    db.add(new_profile)
    db.commit()
    db.refresh(new_profile)
    return new_profile

@router.put("/{profile_id}", response_model=LabProfileSchema)
def update_lab_profile(
    profile_id: int,
    profile_data: LabProfileUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    lab_profile = db.query(LabProfile).filter(LabProfile.id == profile_id).first()
    if lab_profile is None:
        raise HTTPException(status_code=404, detail="实验室简介不存在")
    
    update_data = profile_data.dict(exclude_unset=True)
    
    if "code" in update_data:
        existing = db.query(LabProfile).filter(
            LabProfile.code == update_data["code"],
            LabProfile.id != profile_id
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="实验室编号已存在")
    
    for key, value in update_data.items():
        setattr(lab_profile, key, value)
    
    db.commit()
    db.refresh(lab_profile)
    return lab_profile

@router.delete("/{profile_id}")
def delete_lab_profile(
    profile_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    
    lab_profile = db.query(LabProfile).filter(LabProfile.id == profile_id).first()
    if lab_profile is None:
        raise HTTPException(status_code=404, detail="实验室简介不存在")
    
    db.delete(lab_profile)
    db.commit()
    return {"message": "实验室简介已删除"}
