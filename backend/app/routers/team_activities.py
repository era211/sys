from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import TeamActivity
from app.schemas.schemas import (
    TeamActivity as TeamActivitySchema,
    TeamActivityCreate,
    TeamActivityUpdate
)
from app.routers.auth import get_current_active_user
from app.models.models import User

router = APIRouter()

@router.get("/", response_model=List[TeamActivitySchema])
def read_team_activities(
    skip: int = 0,
    limit: int = 100,
    lab_profile_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(TeamActivity)
    if lab_profile_id:
        query = query.filter(TeamActivity.lab_profile_id == lab_profile_id)
    if is_active is not None:
        query = query.filter(TeamActivity.is_active == is_active)
    activities = query.order_by(TeamActivity.activity_date.desc(), TeamActivity.sort_order, TeamActivity.id).offset(skip).limit(limit).all()
    return activities

@router.get("/{activity_id}", response_model=TeamActivitySchema)
def read_team_activity(
    activity_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    activity = db.query(TeamActivity).filter(TeamActivity.id == activity_id).first()
    if activity is None:
        raise HTTPException(status_code=404, detail="团建活动不存在")
    return activity

@router.post("/", response_model=TeamActivitySchema)
def create_team_activity(
    activity_data: TeamActivityCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    new_activity = TeamActivity(**activity_data.dict())
    db.add(new_activity)
    db.commit()
    db.refresh(new_activity)
    return new_activity

@router.put("/{activity_id}", response_model=TeamActivitySchema)
def update_team_activity(
    activity_id: int,
    activity_data: TeamActivityUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    activity = db.query(TeamActivity).filter(TeamActivity.id == activity_id).first()
    if activity is None:
        raise HTTPException(status_code=404, detail="团建活动不存在")
    
    update_data = activity_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(activity, key, value)
    
    db.commit()
    db.refresh(activity)
    return activity

@router.delete("/{activity_id}")
def delete_team_activity(
    activity_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    
    activity = db.query(TeamActivity).filter(TeamActivity.id == activity_id).first()
    if activity is None:
        raise HTTPException(status_code=404, detail="团建活动不存在")
    
    db.delete(activity)
    db.commit()
    return {"message": "团建活动已删除"}
