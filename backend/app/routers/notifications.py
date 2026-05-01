from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc, or_
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models.models import Notification, User, ConferenceDDL, NotificationType, NotificationSource
from app.schemas.schemas import (
    Notification as NotificationSchema, 
    NotificationCreate, 
    NotificationUpdate,
    ConferenceDDL as ConferenceDDLSchema,
    ConferenceDDLCreate,
    ConferenceDDLUpdate,
    NotificationWithConferenceDDL
)
from app.routers.auth import get_current_active_user
from app.utils.permissions import Module, Permission, has_permission, can_view, can_create, can_edit, can_delete

router = APIRouter()

@router.get("/", response_model=List[NotificationWithConferenceDDL])
def read_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    is_read: Optional[bool] = None,
    type: Optional[str] = None,
    source: Optional[str] = None,
    sort_by: Optional[str] = Query("created_at", description="排序字段: created_at, priority, expires_at"),
    sort_order: Optional[str] = Query("desc", description="排序方向: asc, desc"),
    keyword: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not can_view(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    query = db.query(Notification).filter(
        (Notification.user_id == current_user.id) | (Notification.user_id == None)
    )
    
    if is_read is not None:
        query = query.filter(Notification.is_read == is_read)
    if type:
        query = query.filter(Notification.type == type)
    if source:
        query = query.filter(Notification.source == source)
    if keyword:
        query = query.filter(
            or_(
                Notification.title.contains(keyword),
                Notification.content.contains(keyword)
            )
        )
    if date_from:
        query = query.filter(Notification.created_at >= date_from)
    if date_to:
        query = query.filter(Notification.created_at <= date_to)
    
    sort_column = getattr(Notification, sort_by, Notification.created_at)
    if sort_order == "desc":
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))
    
    notifications = query.offset(skip).limit(limit).all()
    return notifications

@router.get("/unread-count")
def get_unread_count(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not can_view(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    count = db.query(Notification).filter(
        (Notification.user_id == current_user.id) | (Notification.user_id == None),
        Notification.is_read == False
    ).count()
    return {"count": count}

@router.get("/types")
def get_notification_types(
    current_user: User = Depends(get_current_active_user)
):
    if not can_view(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    return {
        "types": [
            {"value": "general", "label": "日常事务通知"},
            {"value": "cleaning", "label": "实验室卫生打扫通知"},
            {"value": "conference_ddl", "label": "会议DDL通知"}
        ],
        "sources": [
            {"value": "manual", "label": "手动发布"},
            {"value": "auto", "label": "自动获取"}
        ]
    }

@router.get("/{notification_id}", response_model=NotificationWithConferenceDDL)
def read_notification(
    notification_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not can_view(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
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
    if not can_create(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    new_notification = Notification(
        **notification_data.dict(exclude_unset=True),
        created_by=current_user.id,
        is_read=False
    )
    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)
    return new_notification

@router.put("/{notification_id}", response_model=NotificationSchema)
def update_notification(
    notification_id: int,
    notification_data: NotificationUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not can_edit(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    notification = db.query(Notification).filter(
        Notification.id == notification_id
    ).first()
    
    if notification is None:
        raise HTTPException(status_code=404, detail="通知不存在")
    
    if notification.source == NotificationSource.AUTO and not has_permission(current_user.role, Module.NOTIFICATIONS, Permission.DELETE):
        raise HTTPException(status_code=403, detail="自动生成的通知不可修改")
    
    for key, value in notification_data.dict(exclude_unset=True).items():
        setattr(notification, key, value)
    
    db.commit()
    db.refresh(notification)
    return notification

@router.put("/{notification_id}/read", response_model=NotificationSchema)
def mark_as_read(
    notification_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not can_view(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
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
    if not can_view(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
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
    if not can_delete(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    notification = db.query(Notification).filter(
        Notification.id == notification_id
    ).first()
    
    if notification is None:
        raise HTTPException(status_code=404, detail="通知不存在")
    
    db.delete(notification)
    db.commit()
    return {"message": "通知已删除"}

@router.get("/conference-ddl/", response_model=List[ConferenceDDLSchema])
def get_conference_ddls(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    level: Optional[str] = None,
    is_expired: Optional[bool] = None,
    sort_by: Optional[str] = Query("deadline_date", description="排序字段: deadline_date, conference_date, created_at"),
    sort_order: Optional[str] = Query("asc", description="排序方向: asc, desc"),
    keyword: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not can_view(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    query = db.query(ConferenceDDL)
    
    if level:
        query = query.filter(ConferenceDDL.level == level)
    if is_expired is not None:
        query = query.filter(ConferenceDDL.is_expired == is_expired)
    if keyword:
        query = query.filter(
            or_(
                ConferenceDDL.conference_name.contains(keyword),
                ConferenceDDL.conference_name_en.contains(keyword),
                ConferenceDDL.description.contains(keyword)
            )
        )
    
    sort_column = getattr(ConferenceDDL, sort_by, ConferenceDDL.deadline_date)
    if sort_order == "desc":
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))
    
    conference_ddls = query.offset(skip).limit(limit).all()
    return conference_ddls

@router.get("/conference-ddl/upcoming")
def get_upcoming_conference_ddls(
    days: int = Query(90, ge=1, le=365, description="未来多少天内的会议"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not can_view(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    now = datetime.now()
    future_date = now + timedelta(days=days)
    
    conference_ddls = db.query(ConferenceDDL).filter(
        ConferenceDDL.deadline_date >= now,
        ConferenceDDL.deadline_date <= future_date,
        ConferenceDDL.is_expired == False
    ).order_by(asc(ConferenceDDL.deadline_date)).all()
    
    return conference_ddls

@router.get("/conference-ddl/{conference_ddl_id}", response_model=ConferenceDDLSchema)
def get_conference_ddl(
    conference_ddl_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not can_view(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    conference_ddl = db.query(ConferenceDDL).filter(
        ConferenceDDL.id == conference_ddl_id
    ).first()
    
    if conference_ddl is None:
        raise HTTPException(status_code=404, detail="会议DDL不存在")
    
    return conference_ddl

@router.post("/conference-ddl/", response_model=ConferenceDDLSchema)
def create_conference_ddl(
    conference_ddl_data: ConferenceDDLCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not can_create(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    new_conference_ddl = ConferenceDDL(
        **conference_ddl_data.dict(exclude_unset=True)
    )
    db.add(new_conference_ddl)
    db.commit()
    db.refresh(new_conference_ddl)
    return new_conference_ddl

@router.put("/conference-ddl/{conference_ddl_id}", response_model=ConferenceDDLSchema)
def update_conference_ddl(
    conference_ddl_id: int,
    conference_ddl_data: ConferenceDDLUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not can_edit(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    conference_ddl = db.query(ConferenceDDL).filter(
        ConferenceDDL.id == conference_ddl_id
    ).first()
    
    if conference_ddl is None:
        raise HTTPException(status_code=404, detail="会议DDL不存在")
    
    for key, value in conference_ddl_data.dict(exclude_unset=True).items():
        setattr(conference_ddl, key, value)
    
    db.commit()
    db.refresh(conference_ddl)
    return conference_ddl

@router.delete("/conference-ddl/{conference_ddl_id}")
def delete_conference_ddl(
    conference_ddl_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not can_delete(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    conference_ddl = db.query(ConferenceDDL).filter(
        ConferenceDDL.id == conference_ddl_id
    ).first()
    
    if conference_ddl is None:
        raise HTTPException(status_code=404, detail="会议DDL不存在")
    
    db.delete(conference_ddl)
    db.commit()
    return {"message": "会议DDL已删除"}
