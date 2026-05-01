from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models.models import Reservation, User, Laboratory, Device
from app.schemas.schemas import Reservation as ReservationSchema, ReservationCreate, ReservationUpdate
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("/", response_model=List[ReservationSchema])
def read_reservations(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    user_id: Optional[int] = None,
    laboratory_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(Reservation).options(
        joinedload(Reservation.user),
        joinedload(Reservation.laboratory),
        joinedload(Reservation.device)
    )
    
    if status:
        query = query.filter(Reservation.status == status)
    if user_id:
        query = query.filter(Reservation.user_id == user_id)
    if laboratory_id:
        query = query.filter(Reservation.laboratory_id == laboratory_id)
    
    if current_user.role == "student":
        query = query.filter(Reservation.user_id == current_user.id)
    
    reservations = query.offset(skip).limit(limit).all()
    return reservations

@router.get("/my", response_model=List[ReservationSchema])
def read_my_reservations(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(Reservation).options(
        joinedload(Reservation.user),
        joinedload(Reservation.laboratory),
        joinedload(Reservation.device)
    ).filter(Reservation.user_id == current_user.id)
    
    if status:
        query = query.filter(Reservation.status == status)
    
    reservations = query.offset(skip).limit(limit).all()
    return reservations

@router.get("/{reservation_id}", response_model=ReservationSchema)
def read_reservation(
    reservation_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    reservation = db.query(Reservation).options(
        joinedload(Reservation.user),
        joinedload(Reservation.laboratory),
        joinedload(Reservation.device)
    ).filter(Reservation.id == reservation_id).first()
    
    if reservation is None:
        raise HTTPException(status_code=404, detail="预约不存在")
    
    if current_user.role == "student" and reservation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    return reservation

@router.post("/", response_model=ReservationSchema)
def create_reservation(
    reservation_data: ReservationCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    new_reservation = Reservation(**reservation_data.dict(), user_id=current_user.id)
    db.add(new_reservation)
    db.commit()
    db.refresh(new_reservation)
    return new_reservation

@router.put("/{reservation_id}", response_model=ReservationSchema)
def update_reservation(
    reservation_id: int,
    reservation_data: ReservationUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    
    if reservation is None:
        raise HTTPException(status_code=404, detail="预约不存在")
    
    if current_user.role == "student" and reservation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    update_data = reservation_data.dict(exclude_unset=True)
    
    if "status" in update_data and current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="无权修改预约状态")
    
    for key, value in update_data.items():
        setattr(reservation, key, value)
    
    db.commit()
    db.refresh(reservation)
    return reservation

@router.delete("/{reservation_id}")
def delete_reservation(
    reservation_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    
    if reservation is None:
        raise HTTPException(status_code=404, detail="预约不存在")
    
    if current_user.role not in ["admin", "teacher"] and reservation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    db.delete(reservation)
    db.commit()
    return {"message": "预约已取消"}