from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.models import Notification, User
from app.schemas.schemas import Notification as NotificationSchema, NotificationCreate
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("/", response_model=List[NotificationSchema])
def read_notifications(
    skip: int = 0,
    limit: int = 100,
    is_read: Optional[bool] = None,
    type: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(Notification).filter(
        (Notification.user_id == current_user.id) | (Notification.user_id == None)
    )
    
    if is_read is not None:
        query = query.filter(Notification.is_read == is_read)
    if type:
        query = query.filter(Notification.type == type)
    
    notifications = query.offset(skip).limit(limit).all()
    return notifications

@router.get("/unread-count")
def get_unread_count(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    count = db.query(Notification).filter(
        (Notification.user_id == current_user.id) | (Notification.user_id == None),
        Notification.is_read == False
    ).count()
    return {"count": count}

@router.get("/{notification_id}", response_model=NotificationSchema)
def read_notification(
    notification_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    notification = db.query(Notification).filter(
        Notification.id == notification_id
    ).first()
    
    if notification is None:
        raise HTTPException(status_code=404, detail="通知不存在")
    
    if notification.user_id and notification.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    return notification

@router.post("/", response_model=NotificationSchema)
def create_notification(
    notification_data: NotificationCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    new_notification = Notification(**notification_data.dict())
    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)
    return new_notification

@router.put("/{notification_id}/read", response_model=NotificationSchema)
def mark_as_read(
    notification_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    notification = db.query(Notification).filter(
        Notification.id == notification_id
    ).first()
    
    if notification is None:
        raise HTTPException(status_code=404, detail="通知不存在")
    
    if notification.user_id and notification.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    notification.is_read = True
    db.commit()
    db.refresh(notification)
    return notification

@router.put("/read-all")
def mark_all_as_read(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    db.query(Notification).filter(
        (Notification.user_id == current_user.id) | (Notification.user_id == None),
        Notification.is_read == False
    ).update({"is_read": True})
    db.commit()
    return {"message": "所有通知已标记为已读"}

@router.delete("/{notification_id}")
def delete_notification(
    notification_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    notification = db.query(Notification).filter(
        Notification.id == notification_id
    ).first()
    
    if notification is None:
        raise HTTPException(status_code=404, detail="通知不存在")
    
    if current_user.role not in ["admin", "teacher"]:
        if notification.user_id and notification.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="权限不足")
    
    db.delete(notification)
    db.commit()
    return {"message": "通知已删除"}