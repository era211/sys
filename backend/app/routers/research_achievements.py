from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import ResearchAchievement
from app.schemas.schemas import (
    ResearchAchievement as ResearchAchievementSchema,
    ResearchAchievementCreate,
    ResearchAchievementUpdate
)
from app.routers.auth import get_current_active_user
from app.models.models import User

router = APIRouter()

@router.get("/", response_model=List[ResearchAchievementSchema])
def read_achievements(
    skip: int = 0,
    limit: int = 100,
    lab_profile_id: Optional[int] = None,
    type: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(ResearchAchievement)
    if lab_profile_id:
        query = query.filter(ResearchAchievement.lab_profile_id == lab_profile_id)
    if type:
        query = query.filter(ResearchAchievement.type == type)
    if is_active is not None:
        query = query.filter(ResearchAchievement.is_active == is_active)
    achievements = query.order_by(ResearchAchievement.sort_order, ResearchAchievement.publication_date.desc(), ResearchAchievement.id).offset(skip).limit(limit).all()
    return achievements

@router.get("/{achievement_id}", response_model=ResearchAchievementSchema)
def read_achievement(
    achievement_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    achievement = db.query(ResearchAchievement).filter(ResearchAchievement.id == achievement_id).first()
    if achievement is None:
        raise HTTPException(status_code=404, detail="研究成果不存在")
    return achievement

@router.post("/", response_model=ResearchAchievementSchema)
def create_achievement(
    achievement_data: ResearchAchievementCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    new_achievement = ResearchAchievement(**achievement_data.dict())
    db.add(new_achievement)
    db.commit()
    db.refresh(new_achievement)
    return new_achievement

@router.put("/{achievement_id}", response_model=ResearchAchievementSchema)
def update_achievement(
    achievement_id: int,
    achievement_data: ResearchAchievementUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    achievement = db.query(ResearchAchievement).filter(ResearchAchievement.id == achievement_id).first()
    if achievement is None:
        raise HTTPException(status_code=404, detail="研究成果不存在")
    
    update_data = achievement_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(achievement, key, value)
    
    db.commit()
    db.refresh(achievement)
    return achievement

@router.delete("/{achievement_id}")
def delete_achievement(
    achievement_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    
    achievement = db.query(ResearchAchievement).filter(ResearchAchievement.id == achievement_id).first()
    if achievement is None:
        raise HTTPException(status_code=404, detail="研究成果不存在")
    
    db.delete(achievement)
    db.commit()
    return {"message": "研究成果已删除"}
