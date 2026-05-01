from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models.models import ComputeTask, Server, ServerResource
from app.schemas.schemas import (
    ComputeTask as ComputeTaskSchema,
    ComputeTaskCreate,
    ComputeTaskUpdate,
    TaskDetail
)
from app.routers.auth import get_current_active_user
from app.models.models import User
import uuid

router = APIRouter()

@router.get("/", response_model=List[TaskDetail])
def read_tasks(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    server_id: Optional[int] = None,
    user_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(ComputeTask).options(
        joinedload(ComputeTask.user),
        joinedload(ComputeTask.server)
    )
    
    if status:
        query = query.filter(ComputeTask.status == status)
    if server_id:
        query = query.filter(ComputeTask.server_id == server_id)
    if user_id and (current_user.role == "admin" or current_user.role == "teacher"):
        query = query.filter(ComputeTask.user_id == user_id)
    elif user_id is None and current_user.role == "student":
        query = query.filter(ComputeTask.user_id == current_user.id)
    
    tasks = query.order_by(ComputeTask.submit_time.desc(), ComputeTask.id).offset(skip).limit(limit).all()
    return tasks

@router.get("/my", response_model=List[TaskDetail])
def read_my_tasks(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    query = db.query(ComputeTask).options(
        joinedload(ComputeTask.user),
        joinedload(ComputeTask.server)
    ).filter(ComputeTask.user_id == current_user.id)
    
    if status:
        query = query.filter(ComputeTask.status == status)
    
    tasks = query.order_by(ComputeTask.submit_time.desc(), ComputeTask.id).offset(skip).limit(limit).all()
    return tasks

@router.get("/{task_id}", response_model=TaskDetail)
def read_task(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    task = db.query(ComputeTask).options(
        joinedload(ComputeTask.user),
        joinedload(ComputeTask.server)
    ).filter(ComputeTask.id == task_id).first()
    
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if current_user.role == "student" and task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    return task

@router.post("/", response_model=TaskDetail)
def create_task(
    task_data: ComputeTaskCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    task_dict = task_data.dict()
    task_dict["user_id"] = current_user.id
    task_dict["status"] = "pending"
    task_dict["task_id"] = f"task_{uuid.uuid4().hex[:8]}"
    task_dict["submit_time"] = datetime.now()
    
    new_task = ComputeTask(**task_dict)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    
    task = db.query(ComputeTask).options(
        joinedload(ComputeTask.user),
        joinedload(ComputeTask.server)
    ).filter(ComputeTask.id == new_task.id).first()
    
    return task

@router.post("/submit", response_model=TaskDetail)
def submit_task(
    task_data: ComputeTaskCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    task_dict = task_data.dict()
    task_dict["user_id"] = current_user.id
    task_dict["task_id"] = f"task_{uuid.uuid4().hex[:8]}"
    task_dict["submit_time"] = datetime.now()
    
    available_servers = db.query(Server).filter(
        Server.status == "available"
    ).all()
    
    if not available_servers:
        task_dict["status"] = "queued"
    else:
        selected_server = None
        for server in available_servers:
            resources = db.query(ServerResource).filter(
                ServerResource.server_id == server.id
            ).first()
            if resources:
                available_cpu = resources.total_cpu_cores - resources.used_cpu_cores
                available_memory = resources.total_memory_gb - resources.used_memory_gb
                available_gpus = resources.total_gpus - resources.used_gpus
                
                if (available_cpu >= task_data.required_cpu_cores and
                    available_memory >= task_data.required_memory_gb and
                    available_gpus >= task_data.required_gpus):
                    selected_server = server
                    break
        
        if selected_server:
            task_dict["server_id"] = selected_server.id
            task_dict["status"] = "running"
            task_dict["start_time"] = datetime.now()
            task_dict["allocated_cpu_cores"] = task_data.required_cpu_cores
            task_dict["allocated_memory_gb"] = task_data.required_memory_gb
            task_dict["allocated_gpus"] = task_data.required_gpus
        else:
            task_dict["status"] = "queued"
    
    new_task = ComputeTask(**task_dict)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    
    task = db.query(ComputeTask).options(
        joinedload(ComputeTask.user),
        joinedload(ComputeTask.server)
    ).filter(ComputeTask.id == new_task.id).first()
    
    return task

@router.put("/{task_id}", response_model=TaskDetail)
def update_task(
    task_id: int,
    task_data: ComputeTaskUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    task = db.query(ComputeTask).filter(ComputeTask.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if current_user.role == "student" and task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    if task.status not in ["pending", "queued"]:
        raise HTTPException(status_code=400, detail="任务已开始执行，无法修改")
    
    update_data = task_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(task, key, value)
    
    db.commit()
    db.refresh(task)
    
    task_detail = db.query(ComputeTask).options(
        joinedload(ComputeTask.user),
        joinedload(ComputeTask.server)
    ).filter(ComputeTask.id == task.id).first()
    
    return task_detail

@router.post("/{task_id}/cancel")
def cancel_task(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    task = db.query(ComputeTask).filter(ComputeTask.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if current_user.role == "student" and task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    
    if task.status not in ["pending", "queued"]:
        raise HTTPException(status_code=400, detail="任务已开始执行，无法取消")
    
    task.status = "cancelled"
    task.end_time = datetime.now()
    db.commit()
    
    return {"message": "任务已取消"}

@router.post("/{task_id}/pause")
def pause_task(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    task = db.query(ComputeTask).filter(ComputeTask.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task.status != "running":
        raise HTTPException(status_code=400, detail="只有运行中的任务可以暂停")
    
    task.status = "paused"
    db.commit()
    
    return {"message": "任务已暂停"}

@router.post("/{task_id}/resume")
def resume_task(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    task = db.query(ComputeTask).filter(ComputeTask.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task.status != "paused":
        raise HTTPException(status_code=400, detail="只有暂停的任务可以恢复")
    
    task.status = "running"
    db.commit()
    
    return {"message": "任务已恢复"}

@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    task = db.query(ComputeTask).filter(ComputeTask.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if current_user.role != "admin":
        if task.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="权限不足")
        if task.status in ["running", "paused"]:
            raise HTTPException(status_code=400, detail="运行中的任务无法删除")
    
    db.delete(task)
    db.commit()
    return {"message": "任务已删除"}
