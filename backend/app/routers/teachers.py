from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import Teacher
from app.schemas.schemas import (
    Teacher as TeacherSchema,
    TeacherCreate,
    TeacherUpdate
)
from app.routers.auth import get_current_active_user
from app.models.models import User

router = APIRouter()

@router.get("/", response_model=List[TeacherSchema])
def read_teachers(
    skip: int = 0,
    limit: int = 100,
    lab_profile_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(Teacher)
    if lab_profile_id:
        query = query.filter(Teacher.lab_profile_id == lab_profile_id)
    if is_active is not None:
        query = query.filter(Teacher.is_active == is_active)
    teachers = query.order_by(Teacher.sort_order, Teacher.id).offset(skip).limit(limit).all()
    return teachers

@router.get("/{teacher_id}", response_model=TeacherSchema)
def read_teacher(
    teacher_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if teacher is None:
        raise HTTPException(status_code=404, detail="教师不存在")
    return teacher

@router.post("/", response_model=TeacherSchema)
def create_teacher(
    teacher_data: TeacherCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    new_teacher = Teacher(**teacher_data.dict())
    db.add(new_teacher)
    db.commit()
    db.refresh(new_teacher)
    return new_teacher

@router.put("/{teacher_id}", response_model=TeacherSchema)
def update_teacher(
    teacher_id: int,
    teacher_data: TeacherUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if teacher is None:
        raise HTTPException(status_code=404, detail="教师不存在")
    
    update_data = teacher_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(teacher, key, value)
    
    db.commit()
    db.refresh(teacher)
    return teacher

@router.delete("/{teacher_id}")
def delete_teacher(
    teacher_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if teacher is None:
        raise HTTPException(status_code=404, detail="教师不存在")
    
    db.delete(teacher)
    db.commit()
    return {"message": "教师已删除"}
