from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
from app.routers import items, auth, users, laboratories, devices, reservations, experiments, attendances, maintenances, notifications, dashboard
from app.routers import lab_profiles, teachers, research_directions, research_achievements, lab_members, team_activities
from app.routers import servers, compute_tasks, usage_records, uploads, workstations
from app.routers import finance_categories, finance_records, finance_logs, papers
from app.database import engine, Base, get_db
from app.models.models import User, WorkStation
from app.database import SessionLocal
from app.utils.auth import get_password_hash
from app.utils.scheduler import init_scheduler, shutdown_scheduler, conference_scheduler
from app.utils.permissions import can_delete, Module

Base.metadata.create_all(bind=engine)

def init_default_workstations(db):
    existing_count = db.query(WorkStation).count()
    if existing_count > 0:
        print(f"已存在 {existing_count} 个工位，无需初始化")
        return
    
    workstations = []
    rows = 8
    cols = 5
    
    for row in range(1, rows + 1):
        for col in range(1, cols + 1):
            code = f"W{row:02d}-{col:02d}"
            name = f"工位 {row}排{col}列"
            workstations.append(WorkStation(
                code=code,
                name=name,
                row=row,
                col=col,
                status="available",
                is_active=True
            ))
    
    for ws in workstations:
        db.add(ws)
    db.commit()
    print(f"成功初始化 {len(workstations)} 个工位（8行5列布局）")

def init_db():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin_user = User(
                username="admin",
                password=get_password_hash("admin123"),
                name="管理员",
                email="admin@example.com",
                role="admin",
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            print("管理员账户已创建: admin / admin123")
        
        teacher = db.query(User).filter(User.username == "teacher").first()
        if not teacher:
            teacher_user = User(
                username="teacher",
                password=get_password_hash("teacher123"),
                name="张老师",
                email="teacher@example.com",
                role="teacher",
                is_active=True
            )
            db.add(teacher_user)
            db.commit()
            print("教师账户已创建: teacher / teacher123")
        
        student = db.query(User).filter(User.username == "student").first()
        if not student:
            student_user = User(
                username="student",
                password=get_password_hash("student123"),
                name="李学生",
                email="student@example.com",
                role="student",
                student_id="2024001",
                major="计算机科学与技术",
                grade="2024级",
                advisor="张教授",
                is_active=True
            )
            db.add(student_user)
            db.commit()
            print("学生账户已创建: student / student123")
        
        init_default_workstations(db)
    finally:
        db.close()

init_db()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_scheduler()
    yield
    shutdown_scheduler()

app = FastAPI(title="研究生实验室管理系统", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户管理"])
app.include_router(laboratories.router, prefix="/api/laboratories", tags=["实验室管理"])
app.include_router(devices.router, prefix="/api/devices", tags=["设备管理"])
app.include_router(reservations.router, prefix="/api/reservations", tags=["预约管理"])
app.include_router(experiments.router, prefix="/api/experiments", tags=["实验记录"])
app.include_router(attendances.router, prefix="/api/attendances", tags=["考勤管理"])
app.include_router(maintenances.router, prefix="/api/maintenances", tags=["维护管理"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["通知管理"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["仪表板"])
app.include_router(items.router, prefix="/api", tags=["示例项目"])

app.include_router(lab_profiles.router, prefix="/api/lab-profiles", tags=["实验室简介"])
app.include_router(teachers.router, prefix="/api/teachers", tags=["教师信息"])
app.include_router(research_directions.router, prefix="/api/research-directions", tags=["研究方向"])
app.include_router(research_achievements.router, prefix="/api/research-achievements", tags=["研究成果"])
app.include_router(lab_members.router, prefix="/api/lab-members", tags=["实验室成员"])
app.include_router(team_activities.router, prefix="/api/team-activities", tags=["团建活动"])

app.include_router(servers.router, prefix="/api/servers", tags=["服务器管理"])
app.include_router(compute_tasks.router, prefix="/api/compute-tasks", tags=["计算任务"])
app.include_router(usage_records.router, prefix="/api/usage-records", tags=["使用记录"])
app.include_router(uploads.router, prefix="/api/upload", tags=["文件上传"])
app.include_router(workstations.router, prefix="/api/workstations", tags=["工位管理"])

app.include_router(finance_categories.router, prefix="/api/finance/categories", tags=["财务管理-类别"])
app.include_router(finance_records.router, prefix="/api/finance/records", tags=["财务管理-记录"])
app.include_router(finance_logs.router, prefix="/api/finance/logs", tags=["财务管理-操作日志"])
app.include_router(papers.router, prefix="/api/papers", tags=["论文管理"])

@app.get("/")
def read_root():
    return {"message": "欢迎使用研究生实验室管理系统", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/api/admin/crawl-conferences")
def manual_crawl_conferences(
    current_user: User = Depends(auth.get_current_active_user)
):
    if not can_delete(current_user.role, Module.NOTIFICATIONS):
        raise HTTPException(status_code=403, detail="权限不足")
    
    result = conference_scheduler.run_manual_crawl()
    return result