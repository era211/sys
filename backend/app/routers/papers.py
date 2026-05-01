from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from typing import List, Optional
from datetime import date, datetime
from pathlib import Path
import os
import uuid

from app.database import get_db
from app.models.models import User, Paper, PaperFile, LabProfile
from app.schemas.schemas import (
    Paper as PaperSchema,
    PaperCreate,
    PaperUpdate,
    PaperDetail,
    PaperFile as PaperFileSchema,
    PaperStats
)
from app.routers.auth import get_current_active_user
from app.utils.permissions import (
    Module,
    Permission,
    has_permission
)

router = APIRouter()

UPLOAD_DIR = Path("uploads/papers")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_PDF_TYPES = [
    "application/pdf"
]

MAX_FILE_SIZE = 50 * 1024 * 1024

def check_permission(current_user: User, module: Module, permission: Permission):
    if not has_permission(current_user.role, module, permission):
        raise HTTPException(status_code=403, detail="权限不足")

def get_file_extension(filename: str) -> str:
    return os.path.splitext(filename)[1].lower()

def generate_unique_filename(filename: str) -> str:
    ext = get_file_extension(filename)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = uuid.uuid4().hex[:8]
    return f"{timestamp}_{unique_id}{ext}"

@router.get("/", response_model=List[PaperSchema])
def read_papers(
    skip: int = 0,
    limit: int = 100,
    paper_type: Optional[str] = None,
    status: Optional[str] = None,
    student_id: Optional[int] = None,
    advisor_id: Optional[int] = None,
    lab_profile_id: Optional[int] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    keyword: Optional[str] = None,
    sort_by: Optional[str] = "created_at",
    sort_order: Optional[str] = "desc",
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.PAPERS, Permission.VIEW)
    
    query = db.query(Paper).filter(Paper.is_active == True)
    
    if paper_type:
        query = query.filter(Paper.paper_type == paper_type)
    if status:
        query = query.filter(Paper.status == status)
    if student_id:
        query = query.filter(Paper.student_id == student_id)
    if advisor_id:
        query = query.filter(Paper.advisor_id == advisor_id)
    if lab_profile_id:
        query = query.filter(Paper.lab_profile_id == lab_profile_id)
    if date_from:
        query = query.filter(func.date(Paper.created_at) >= date_from)
    if date_to:
        query = query.filter(func.date(Paper.created_at) <= date_to)
    if keyword:
        query = query.filter(
            Paper.title.contains(keyword) |
            Paper.authors.contains(keyword) |
            Paper.keywords.contains(keyword)
        )
    
    sort_column = getattr(Paper, sort_by, Paper.created_at)
    if sort_order == "desc":
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))
    
    papers = query.offset(skip).limit(limit).all()
    return papers

@router.get("/{paper_id}", response_model=PaperDetail)
def read_paper(
    paper_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.PAPERS, Permission.VIEW)
    
    paper = db.query(Paper).filter(Paper.id == paper_id, Paper.is_active == True).first()
    if paper is None:
        raise HTTPException(status_code=404, detail="论文不存在")
    return paper

@router.post("/", response_model=PaperSchema)
def create_paper(
    paper_data: PaperCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.PAPERS, Permission.CREATE)
    
    new_paper = Paper(
        **paper_data.dict(),
        created_by=current_user.id,
        is_active=True
    )
    
    db.add(new_paper)
    db.commit()
    db.refresh(new_paper)
    
    return new_paper

@router.put("/{paper_id}", response_model=PaperSchema)
def update_paper(
    paper_id: int,
    paper_data: PaperUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.PAPERS, Permission.EDIT)
    
    paper = db.query(Paper).filter(Paper.id == paper_id, Paper.is_active == True).first()
    if paper is None:
        raise HTTPException(status_code=404, detail="论文不存在")
    
    update_data = paper_data.dict(exclude_unset=True)
    
    for key, value in update_data.items():
        setattr(paper, key, value)
    
    db.commit()
    db.refresh(paper)
    
    return paper

@router.delete("/{paper_id}")
def delete_paper(
    paper_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.PAPERS, Permission.DELETE)
    
    paper = db.query(Paper).filter(Paper.id == paper_id, Paper.is_active == True).first()
    if paper is None:
        raise HTTPException(status_code=404, detail="论文不存在")
    
    paper.is_active = False
    db.commit()
    
    return {"message": "论文已删除"}

@router.post("/{paper_id}/upload", response_model=PaperFileSchema)
async def upload_paper_file(
    paper_id: int,
    file: UploadFile = File(...),
    description: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.PAPERS, Permission.CREATE)
    
    paper = db.query(Paper).filter(Paper.id == paper_id, Paper.is_active == True).first()
    if paper is None:
        raise HTTPException(status_code=404, detail="论文不存在")
    
    if not file.content_type:
        raise HTTPException(status_code=400, detail="无法识别文件类型")
    
    if file.content_type not in ALLOWED_PDF_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型。仅支持PDF文件"
        )
    
    file_content = await file.read()
    
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"文件大小超过限制。最大允许: {MAX_FILE_SIZE / 1024 / 1024}MB"
        )
    
    filename = generate_unique_filename(file.filename or "unknown.pdf")
    file_path = UPLOAD_DIR / filename
    
    with open(file_path, "wb") as f:
        f.write(file_content)
    
    new_file = PaperFile(
        paper_id=paper_id,
        filename=file.filename or filename,
        file_path=str(file_path),
        file_size=len(file_content),
        file_type=file.content_type,
        description=description,
        uploaded_by=current_user.id,
        is_active=True
    )
    
    db.add(new_file)
    db.commit()
    db.refresh(new_file)
    
    return new_file

@router.get("/files/{file_id}/download")
def download_paper_file(
    file_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.PAPERS, Permission.VIEW)
    
    paper_file = db.query(PaperFile).filter(
        PaperFile.id == file_id,
        PaperFile.is_active == True
    ).first()
    
    if paper_file is None:
        raise HTTPException(status_code=404, detail="文件不存在")
    
    file_path = Path(paper_file.file_path)
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    
    return FileResponse(
        path=str(file_path),
        media_type="application/pdf",
        filename=paper_file.filename
    )

@router.delete("/files/{file_id}")
def delete_paper_file(
    file_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.PAPERS, Permission.DELETE)
    
    paper_file = db.query(PaperFile).filter(
        PaperFile.id == file_id,
        PaperFile.is_active == True
    ).first()
    
    if paper_file is None:
        raise HTTPException(status_code=404, detail="文件不存在")
    
    paper_file.is_active = False
    db.commit()
    
    file_path = Path(paper_file.file_path)
    if file_path.exists():
        try:
            file_path.unlink()
        except Exception:
            pass
    
    return {"message": "文件已删除"}

@router.get("/stats/summary", response_model=PaperStats)
def get_paper_stats(
    paper_type: Optional[str] = None,
    lab_profile_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    check_permission(current_user, Module.PAPERS, Permission.VIEW)
    
    query = db.query(Paper).filter(Paper.is_active == True)
    
    if paper_type:
        query = query.filter(Paper.paper_type == paper_type)
    if lab_profile_id:
        query = query.filter(Paper.lab_profile_id == lab_profile_id)
    
    total_papers = query.count()
    thesis_count = query.filter(Paper.paper_type == "thesis").count()
    paper_count = query.filter(Paper.paper_type == "paper").count()
    draft_count = query.filter(Paper.status == "draft").count()
    submitted_count = query.filter(Paper.status == "submitted").count()
    published_count = query.filter(Paper.status == "published").count()
    
    return PaperStats(
        total_papers=total_papers,
        thesis_count=thesis_count,
        paper_count=paper_count,
        draft_count=draft_count,
        submitted_count=submitted_count,
        published_count=published_count
    )