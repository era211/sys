from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from typing import List, Optional
from app.database import get_db
from app.models.models import Server, ServerResource
from app.schemas.schemas import (
    Server as ServerSchema,
    ServerCreate,
    ServerUpdate,
    ServerDetail,
    ServerResource as ServerResourceSchema,
    ServerResourceCreate,
    ServerResourceUpdate
)
from app.routers.auth import get_current_active_user
from app.models.models import User

router = APIRouter()

@router.get("/", response_model=List[ServerSchema])
def read_servers(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    is_monitored: Optional[bool] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(Server)
    if status:
        query = query.filter(Server.status == status)
    if is_monitored is not None:
        query = query.filter(Server.is_monitored == is_monitored)
    servers = query.order_by(Server.id).offset(skip).limit(limit).all()
    return servers

@router.get("/{server_id}", response_model=ServerDetail)
def read_server(
    server_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    server = db.query(Server).options(
        joinedload(Server.resources)
    ).filter(Server.id == server_id).first()
    if server is None:
        raise HTTPException(status_code=404, detail="服务器不存在")
    return server

@router.post("/", response_model=ServerSchema)
def create_server(
    server_data: ServerCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    existing = db.query(Server).filter(Server.code == server_data.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="服务器编号已存在")
    
    new_server = Server(**server_data.dict())
    db.add(new_server)
    db.commit()
    db.refresh(new_server)
    
    default_resource = ServerResource(
        server_id=new_server.id
    )
    db.add(default_resource)
    db.commit()
    
    return new_server

@router.put("/{server_id}", response_model=ServerSchema)
def update_server(
    server_id: int,
    server_data: ServerUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    server = db.query(Server).filter(Server.id == server_id).first()
    if server is None:
        raise HTTPException(status_code=404, detail="服务器不存在")
    
    update_data = server_data.dict(exclude_unset=True)
    
    if "code" in update_data:
        existing = db.query(Server).filter(
            Server.code == update_data["code"],
            Server.id != server_id
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="服务器编号已存在")
    
    for key, value in update_data.items():
        setattr(server, key, value)
    
    db.commit()
    db.refresh(server)
    return server

@router.delete("/{server_id}")
def delete_server(
    server_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    
    server = db.query(Server).filter(Server.id == server_id).first()
    if server is None:
        raise HTTPException(status_code=404, detail="服务器不存在")
    
    db.delete(server)
    db.commit()
    return {"message": "服务器已删除"}

@router.get("/{server_id}/resources", response_model=ServerResourceSchema)
def get_server_resources(
    server_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    resources = db.query(ServerResource).filter(ServerResource.server_id == server_id).first()
    if resources is None:
        raise HTTPException(status_code=404, detail="服务器资源信息不存在")
    return resources

@router.put("/{server_id}/resources", response_model=ServerResourceSchema)
def update_server_resources(
    server_id: int,
    resource_data: ServerResourceUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    resources = db.query(ServerResource).filter(ServerResource.server_id == server_id).first()
    if resources is None:
        server = db.query(Server).filter(Server.id == server_id).first()
        if server is None:
            raise HTTPException(status_code=404, detail="服务器不存在")
        resources = ServerResource(server_id=server_id)
        db.add(resources)
        db.commit()
        db.refresh(resources)
    
    update_data = resource_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(resources, key, value)
    
    db.commit()
    db.refresh(resources)
    return resources
