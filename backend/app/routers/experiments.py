from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from app.database import get_db
from app.models.models import Experiment, User, Laboratory
from app.schemas.schemas import Experiment as ExperimentSchema, ExperimentCreate, ExperimentUpdate
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("/", response_model=List[ExperimentSchema])
def read_experiments(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    user_id: Optional[int] = None,
    laboratory_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(Experiment).options(
        joinedload(Experiment.user),
        joinedload(Experiment.laboratory)
    )
    
    if status:
        query = query.filter(Experiment.status == status)
    if user_id:
        query = query.filter(Experiment.user_id == user_id)
    if laboratory_id:
        query = query.filter(Experiment.laboratory_id == laboratory_id)
    
    if current_user.role == "student":
        query = query.filter(Experiment.user_id == current_user.id)
    
    experiments = query.offset(skip).limit(limit).all()
    return experiments

@router.get("/my", response_model=List[ExperimentSchema])
def read_my_experiments(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(Experiment).options(
        joinedload(Experiment.user),
        joinedload(Experiment.laboratory)
    ).filter(Experiment.user_id == current_user.id)
    
    if status:
        query = query.filter(Experiment.status == status)
    
    experiments = query.offset(skip).limit(limit).all()
    return experiments

@router.get("/{experiment_id}", response_model=ExperimentSchema)
def read_experiment(
    experiment_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    experiment = db.query(Experiment).options(
        joinedload(Experiment.user),
        joinedload(Experiment.laboratory)
    ).filter(Experiment.id == experiment_id).first()
    
    if experiment is None:
        raise HTTPException(status_code=404, detail="实验记录不存在")
    
    if current_user.role == "student" and experiment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    return experiment

@router.post("/", response_model=ExperimentSchema)
def create_experiment(
    experiment_data: ExperimentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    new_experiment = Experiment(**experiment_data.dict(), user_id=current_user.id)
    db.add(new_experiment)
    db.commit()
    db.refresh(new_experiment)
    return new_experiment

@router.put("/{experiment_id}", response_model=ExperimentSchema)
def update_experiment(
    experiment_id: int,
    experiment_data: ExperimentUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    experiment = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    
    if experiment is None:
        raise HTTPException(status_code=404, detail="实验记录不存在")
    
    if current_user.role == "student" and experiment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    update_data = experiment_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(experiment, key, value)
    
    db.commit()
    db.refresh(experiment)
    return experiment

@router.delete("/{experiment_id}")
def delete_experiment(
    experiment_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    experiment = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    
    if experiment is None:
        raise HTTPException(status_code=404, detail="实验记录不存在")
    
    if current_user.role not in ["admin", "teacher"] and experiment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    db.delete(experiment)
    db.commit()
    return {"message": "实验记录已删除"}