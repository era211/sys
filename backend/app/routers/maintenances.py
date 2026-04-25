from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from app.database import get_db
from app.models.models import Maintenance, Device, User
from app.schemas.schemas import Maintenance as MaintenanceSchema, MaintenanceCreate, MaintenanceUpdate
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("/", response_model=List[MaintenanceSchema])
def read_maintenances(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    type: Optional[str] = None,
    device_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(Maintenance).options(joinedload(Maintenance.device))
    
    if status:
        query = query.filter(Maintenance.status == status)
    if type:
        query = query.filter(Maintenance.type == type)
    if device_id:
        query = query.filter(Maintenance.device_id == device_id)
    
    maintenances = query.offset(skip).limit(limit).all()
    return maintenances

@router.get("/{maintenance_id}", response_model=MaintenanceSchema)
def read_maintenance(
    maintenance_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    maintenance = db.query(Maintenance).options(joinedload(Maintenance.device)).filter(
        Maintenance.id == maintenance_id
    ).first()
    
    if maintenance is None:
        raise HTTPException(status_code=404, detail="维护记录不存在")
    return maintenance

@router.post("/", response_model=MaintenanceSchema)
def create_maintenance(
    maintenance_data: MaintenanceCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    new_maintenance = Maintenance(**maintenance_data.dict())
    db.add(new_maintenance)
    db.commit()
    db.refresh(new_maintenance)
    return new_maintenance

@router.put("/{maintenance_id}", response_model=MaintenanceSchema)
def update_maintenance(
    maintenance_id: int,
    maintenance_data: MaintenanceUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    maintenance = db.query(Maintenance).filter(Maintenance.id == maintenance_id).first()
    
    if maintenance is None:
        raise HTTPException(status_code=404, detail="维护记录不存在")
    
    update_data = maintenance_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(maintenance, key, value)
    
    db.commit()
    db.refresh(maintenance)
    return maintenance

@router.delete("/{maintenance_id}")
def delete_maintenance(
    maintenance_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    
    maintenance = db.query(Maintenance).filter(Maintenance.id == maintenance_id).first()
    
    if maintenance is None:
        raise HTTPException(status_code=404, detail="维护记录不存在")
    
    db.delete(maintenance)
    db.commit()
    return {"message": "维护记录已删除"}