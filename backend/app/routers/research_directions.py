from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import ResearchDirection
from app.schemas.schemas import (
    ResearchDirection as ResearchDirectionSchema,
    ResearchDirectionCreate,
    ResearchDirectionUpdate
)
from app.routers.auth import get_current_active_user
from app.models.models import User

router = APIRouter()

@router.get("/", response_model=List[ResearchDirectionSchema])
def read_research_directions(
    skip: int = 0,
    limit: int = 100,
    lab_profile_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(ResearchDirection)
    if lab_profile_id:
        query = query.filter(ResearchDirection.lab_profile_id == lab_profile_id)
    if is_active is not None:
        query = query.filter(ResearchDirection.is_active == is_active)
    directions = query.order_by(ResearchDirection.sort_order, ResearchDirection.id).offset(skip).limit(limit).all()
    return directions

@router.get("/{direction_id}", response_model=ResearchDirectionSchema)
def read_research_direction(
    direction_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    direction = db.query(ResearchDirection).filter(ResearchDirection.id == direction_id).first()
    if direction is None:
        raise HTTPException(status_code=404, detail="研究方向不存在")
    return direction

@router.post("/", response_model=ResearchDirectionSchema)
def create_research_direction(
    direction_data: ResearchDirectionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    new_direction = ResearchDirection(**direction_data.dict())
    db.add(new_direction)
    db.commit()
    db.refresh(new_direction)
    return new_direction

@router.put("/{direction_id}", response_model=ResearchDirectionSchema)
def update_research_direction(
    direction_id: int,
    direction_data: ResearchDirectionUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    direction = db.query(ResearchDirection).filter(ResearchDirection.id == direction_id).first()
    if direction is None:
        raise HTTPException(status_code=404, detail="研究方向不存在")
    
    update_data = direction_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(direction, key, value)
    
    db.commit()
    db.refresh(direction)
    return direction

@router.delete("/{direction_id}")
def delete_research_direction(
    direction_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    
    direction = db.query(ResearchDirection).filter(ResearchDirection.id == direction_id).first()
    if direction is None:
        raise HTTPException(status_code=404, detail="研究方向不存在")
    
    db.delete(direction)
    db.commit()
    return {"message": "研究方向已删除"}
