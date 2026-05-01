from enum import Enum as PyEnum
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Boolean, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=True)
    phone = Column(String(20), nullable=True)
    role = Column(String(20), default="student")
    student_id = Column(String(20), nullable=True)
    major = Column(String(100), nullable=True)
    grade = Column(String(20), nullable=True)
    advisor = Column(String(50), nullable=True)
    is_active = Column(Boolean, default=True)
    bound_workstation_id = Column(Integer, ForeignKey("workstations.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    devices = relationship("Device", back_populates="user")
    reservations = relationship("Reservation", back_populates="user")
    experiments = relationship("Experiment", back_populates="user")
    attendances = relationship("Attendance", back_populates="user")
    notifications = relationship("Notification", back_populates="user", foreign_keys="Notification.user_id")
    created_notifications = relationship("Notification", back_populates="creator", foreign_keys="Notification.created_by")
    bound_workstation = relationship("WorkStation", foreign_keys=[bound_workstation_id], back_populates="bound_user")

class Laboratory(Base):
    __tablename__ = "laboratories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    code = Column(String(50), unique=True, nullable=False, index=True)
    location = Column(String(200), nullable=True)
    capacity = Column(Integer, default=0)
    manager = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    status = Column(String(20), default="available")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    devices = relationship("Device", back_populates="laboratory")
    reservations = relationship("Reservation", back_populates="laboratory")
    experiments = relationship("Experiment", back_populates="laboratory")

class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    code = Column(String(50), unique=True, nullable=False, index=True)
    type = Column(String(50), nullable=True)
    model = Column(String(100), nullable=True)
    brand = Column(String(100), nullable=True)
    serial_number = Column(String(100), nullable=True)
    purchase_date = Column(Date, nullable=True)
    price = Column(Float, nullable=True)
    status = Column(String(20), default="available")
    location = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)
    maintenance_cycle = Column(Integer, default=0)
    last_maintenance = Column(Date, nullable=True)
    
    laboratory_id = Column(Integer, ForeignKey("laboratories.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    laboratory = relationship("Laboratory", back_populates="devices")
    user = relationship("User", back_populates="devices")
    reservations = relationship("Reservation", back_populates="device")
    maintenances = relationship("Maintenance", back_populates="device")

class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    purpose = Column(Text, nullable=True)
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(20), default="pending")
    remarks = Column(Text, nullable=True)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    laboratory_id = Column(Integer, ForeignKey("laboratories.id"), nullable=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="reservations")
    laboratory = relationship("Laboratory", back_populates="reservations")
    device = relationship("Device", back_populates="reservations")

class Experiment(Base):
    __tablename__ = "experiments"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=True)
    purpose = Column(Text, nullable=True)
    hypothesis = Column(Text, nullable=True)
    procedure = Column(Text, nullable=True)
    result = Column(Text, nullable=True)
    conclusion = Column(Text, nullable=True)
    status = Column(String(20), default="draft")
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    laboratory_id = Column(Integer, ForeignKey("laboratories.id"), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="experiments")
    laboratory = relationship("Laboratory", back_populates="experiments")

class WorkStation(Base):
    __tablename__ = "workstations"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    location = Column(String(200), nullable=True)
    row = Column(Integer, nullable=True)
    col = Column(Integer, nullable=True)
    status = Column(String(20), default="available")
    description = Column(Text, nullable=True)
    current_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    bound_user = relationship("User", foreign_keys="User.bound_workstation_id", back_populates="bound_workstation")
    current_user = relationship("User", foreign_keys=[current_user_id])
    attendances = relationship("Attendance", back_populates="workstation")

class Attendance(Base):
    __tablename__ = "attendances"

    id = Column(Integer, primary_key=True, index=True)
    check_in_time = Column(DateTime(timezone=True), nullable=False)
    check_out_time = Column(DateTime(timezone=True), nullable=True)
    duration = Column(Float, nullable=True)
    date = Column(Date, nullable=False, index=True)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    workstation_id = Column(Integer, ForeignKey("workstations.id"), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="attendances")
    workstation = relationship("WorkStation", back_populates="attendances")

class Maintenance(Base):
    __tablename__ = "maintenances"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    type = Column(String(20), default="routine")
    status = Column(String(20), default="scheduled")
    scheduled_date = Column(Date, nullable=True)
    completed_date = Column(Date, nullable=True)
    cost = Column(Float, nullable=True)
    remarks = Column(Text, nullable=True)
    
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    device = relationship("Device", back_populates="maintenances")

class NotificationType(str, PyEnum):
    GENERAL = "general"
    CLEANING = "cleaning"
    CONFERENCE_DDL = "conference_ddl"

class NotificationSource(str, PyEnum):
    MANUAL = "manual"
    AUTO = "auto"

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=True)
    type = Column(String(20), default=NotificationType.GENERAL)
    source = Column(String(20), default=NotificationSource.MANUAL)
    is_read = Column(Boolean, default=False)
    priority = Column(Integer, default=0)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="notifications", foreign_keys=[user_id])
    creator = relationship("User", back_populates="created_notifications", foreign_keys=[created_by])
    conference_ddl = relationship("ConferenceDDL", back_populates="notification", uselist=False, cascade="all, delete-orphan")

class ConferenceLevel(str, PyEnum):
    A = "A"
    B = "B"
    C = "C"

class ConferenceDDL(Base):
    __tablename__ = "conference_ddls"

    id = Column(Integer, primary_key=True, index=True)
    notification_id = Column(Integer, ForeignKey("notifications.id"), unique=True, nullable=False)
    
    conference_name = Column(String(200), nullable=False)
    conference_name_en = Column(String(200), nullable=True)
    level = Column(String(10), default=ConferenceLevel.C)
    deadline_date = Column(DateTime(timezone=True), nullable=False)
    notification_date = Column(DateTime(timezone=True), nullable=True)
    conference_date = Column(Date, nullable=True)
    location = Column(String(200), nullable=True)
    link_url = Column(String(500), nullable=True)
    description = Column(Text, nullable=True)
    keywords = Column(String(500), nullable=True)
    
    source_url = Column(String(500), nullable=True)
    source_name = Column(String(100), nullable=True)
    last_updated = Column(DateTime(timezone=True), nullable=True)
    is_expired = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    notification = relationship("Notification", back_populates="conference_ddl")

class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class LabProfile(Base):
    __tablename__ = "lab_profiles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    name_en = Column(String(200), nullable=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    logo_url = Column(String(500), nullable=True)
    location = Column(String(200), nullable=True)
    building = Column(String(100), nullable=True)
    room = Column(String(100), nullable=True)
    established_year = Column(Integer, nullable=True)
    director = Column(String(100), nullable=True)
    director_title = Column(String(100), nullable=True)
    contact_email = Column(String(100), nullable=True)
    contact_phone = Column(String(50), nullable=True)
    introduction = Column(Text, nullable=True)
    mission = Column(Text, nullable=True)
    vision = Column(Text, nullable=True)
    history = Column(Text, nullable=True)
    facilities = Column(Text, nullable=True)
    achievements_overview = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    teachers = relationship("Teacher", back_populates="lab_profile")
    research_directions = relationship("ResearchDirection", back_populates="lab_profile")
    achievements = relationship("ResearchAchievement", back_populates="lab_profile")
    members = relationship("LabMember", back_populates="lab_profile")
    team_activities = relationship("TeamActivity", back_populates="lab_profile")

class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    name_en = Column(String(100), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    title = Column(String(100), nullable=True)
    position = Column(String(100), nullable=True)
    email = Column(String(100), nullable=True)
    phone = Column(String(50), nullable=True)
    office = Column(String(100), nullable=True)
    research_interests = Column(Text, nullable=True)
    education = Column(Text, nullable=True)
    experience = Column(Text, nullable=True)
    publications = Column(Text, nullable=True)
    projects = Column(Text, nullable=True)
    honors = Column(Text, nullable=True)
    personal_website = Column(String(500), nullable=True)
    lab_profile_id = Column(Integer, ForeignKey("lab_profiles.id"), nullable=True)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    lab_profile = relationship("LabProfile", back_populates="teachers")

class ResearchDirection(Base):
    __tablename__ = "research_directions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    name_en = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)
    icon = Column(String(100), nullable=True)
    key_technologies = Column(Text, nullable=True)
    applications = Column(Text, nullable=True)
    lab_profile_id = Column(Integer, ForeignKey("lab_profiles.id"), nullable=True)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    lab_profile = relationship("LabProfile", back_populates="research_directions")

class ResearchAchievement(Base):
    __tablename__ = "research_achievements"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    type = Column(String(50), nullable=False, default="paper")
    authors = Column(String(500), nullable=True)
    publication = Column(String(300), nullable=True)
    publication_date = Column(Date, nullable=True)
    journal = Column(String(300), nullable=True)
    volume = Column(String(50), nullable=True)
    issue = Column(String(50), nullable=True)
    pages = Column(String(50), nullable=True)
    doi = Column(String(200), nullable=True)
    patent_number = Column(String(100), nullable=True)
    project_number = Column(String(100), nullable=True)
    funding_amount = Column(Float, nullable=True)
    funding_source = Column(String(200), nullable=True)
    abstract = Column(Text, nullable=True)
    keywords = Column(String(500), nullable=True)
    link_url = Column(String(500), nullable=True)
    google_scholar_url = Column(String(500), nullable=True)
    citations = Column(Integer, default=0)
    image_url = Column(String(500), nullable=True)
    lab_profile_id = Column(Integer, ForeignKey("lab_profiles.id"), nullable=True)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    lab_profile = relationship("LabProfile", back_populates="achievements")

class LabMember(Base):
    __tablename__ = "lab_members"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    name = Column(String(100), nullable=False)
    student_id = Column(String(50), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    degree = Column(String(50), nullable=True)
    grade = Column(String(50), nullable=True)
    major = Column(String(100), nullable=True)
    advisor = Column(String(100), nullable=True)
    advisor_id = Column(Integer, ForeignKey("teachers.id"), nullable=True)
    research_topic = Column(String(500), nullable=True)
    bio = Column(Text, nullable=True)
    email = Column(String(100), nullable=True)
    phone = Column(String(50), nullable=True)
    enrollment_date = Column(Date, nullable=True)
    graduation_date = Column(Date, nullable=True)
    status = Column(String(50), default="active")
    lab_profile_id = Column(Integer, ForeignKey("lab_profiles.id"), nullable=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    lab_profile = relationship("LabProfile", back_populates="members")
    user = relationship("User")
    advisor_teacher = relationship("Teacher")

class TeamActivity(Base):
    __tablename__ = "team_activities"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    activity_date = Column(Date, nullable=True)
    location = Column(String(200), nullable=True)
    participants = Column(String(500), nullable=True)
    image_urls = Column(Text, nullable=True)
    lab_profile_id = Column(Integer, ForeignKey("lab_profiles.id"), nullable=True)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    lab_profile = relationship("LabProfile", back_populates="team_activities")

class Server(Base):
    __tablename__ = "servers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    code = Column(String(50), unique=True, nullable=False, index=True)
    hostname = Column(String(100), nullable=True)
    ip_address = Column(String(50), nullable=True)
    ssh_port = Column(Integer, default=22)
    ssh_user = Column(String(50), nullable=True)
    ssh_password = Column(String(255), nullable=True)
    ssh_key_path = Column(String(500), nullable=True)
    location = Column(String(200), nullable=True)
    rack = Column(String(50), nullable=True)
    model = Column(String(200), nullable=True)
    brand = Column(String(100), nullable=True)
    purchase_date = Column(Date, nullable=True)
    warranty_expiry = Column(Date, nullable=True)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="available")
    is_monitored = Column(Boolean, default=True)
    last_checked_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    resources = relationship("ServerResource", back_populates="server", uselist=False)
    tasks = relationship("ComputeTask", back_populates="server")
    usage_records = relationship("UsageRecord", back_populates="server")

class ServerResource(Base):
    __tablename__ = "server_resources"

    id = Column(Integer, primary_key=True, index=True)
    server_id = Column(Integer, ForeignKey("servers.id"), nullable=False, unique=True)
    total_cpu_cores = Column(Integer, default=0)
    used_cpu_cores = Column(Integer, default=0)
    total_cpu_sockets = Column(Integer, default=1)
    cpu_model = Column(String(200), nullable=True)
    cpu_frequency = Column(String(50), nullable=True)
    total_memory_gb = Column(Float, default=0)
    used_memory_gb = Column(Float, default=0)
    total_storage_tb = Column(Float, default=0)
    used_storage_tb = Column(Float, default=0)
    storage_type = Column(String(50), nullable=True)
    total_gpus = Column(Integer, default=0)
    used_gpus = Column(Integer, default=0)
    gpu_model = Column(String(200), nullable=True)
    gpu_memory_gb = Column(Float, default=0)
    network_bandwidth_gbps = Column(Float, default=1)
    power_consumption_watts = Column(Integer, nullable=True)
    cpu_usage_percent = Column(Float, default=0)
    memory_usage_percent = Column(Float, default=0)
    gpu_usage_percent = Column(Float, default=0)
    disk_usage_percent = Column(Float, default=0)
    uptime_seconds = Column(Integer, default=0)
    load_average = Column(String(100), nullable=True)
    last_updated = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    server = relationship("Server", back_populates="resources")

class ComputeTask(Base):
    __tablename__ = "compute_tasks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    task_id = Column(String(100), unique=True, nullable=True, index=True)
    description = Column(Text, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    server_id = Column(Integer, ForeignKey("servers.id"), nullable=True)
    priority = Column(Integer, default=5)
    required_cpu_cores = Column(Integer, default=1)
    required_memory_gb = Column(Float, default=1)
    required_gpus = Column(Integer, default=0)
    required_storage_gpu_memory_gb = Column(Float, default=0)
    estimated_duration_hours = Column(Float, nullable=True)
    workspace_path = Column(String(500), nullable=True)
    script_path = Column(String(500), nullable=True)
    command = Column(Text, nullable=True)
    environment = Column(Text, nullable=True)
    container_image = Column(String(200), nullable=True)
    output_path = Column(String(500), nullable=True)
    log_path = Column(String(500), nullable=True)
    status = Column(String(50), default="pending")
    progress = Column(Integer, default=0)
    queue_position = Column(Integer, nullable=True)
    pid = Column(Integer, nullable=True)
    submit_time = Column(DateTime(timezone=True), nullable=True)
    start_time = Column(DateTime(timezone=True), nullable=True)
    end_time = Column(DateTime(timezone=True), nullable=True)
    actual_duration_seconds = Column(Integer, nullable=True)
    exit_code = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)
    result_summary = Column(Text, nullable=True)
    allocated_cpu_cores = Column(Integer, default=0)
    allocated_memory_gb = Column(Float, default=0)
    allocated_gpus = Column(Integer, default=0)
    peak_cpu_usage_percent = Column(Float, nullable=True)
    peak_memory_usage_gb = Column(Float, nullable=True)
    gpu_usage = Column(Text, nullable=True)
    is_public = Column(Boolean, default=False)
    parent_task_id = Column(Integer, ForeignKey("compute_tasks.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User")
    server = relationship("Server", back_populates="tasks")
    parent_task = relationship("ComputeTask", remote_side=[id])

class UsageRecord(Base):
    __tablename__ = "usage_records"

    id = Column(Integer, primary_key=True, index=True)
    server_id = Column(Integer, ForeignKey("servers.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    task_id = Column(Integer, ForeignKey("compute_tasks.id"), nullable=True)
    record_date = Column(Date, nullable=False, index=True)
    cpu_usage_hours = Column(Float, default=0)
    gpu_usage_hours = Column(Float, default=0)
    memory_usage_gb_hours = Column(Float, default=0)
    storage_usage_tb_hours = Column(Float, default=0)
    network_upload_gb = Column(Float, default=0)
    network_download_gb = Column(Float, default=0)
    peak_cpu_percent = Column(Float, nullable=True)
    peak_memory_percent = Column(Float, nullable=True)
    peak_gpu_percent = Column(Float, nullable=True)
    cost_estimate = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    server = relationship("Server", back_populates="usage_records")
    user = relationship("User")
    task = relationship("ComputeTask")

class FinanceCategory(Base):
    __tablename__ = "finance_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    code = Column(String(50), unique=True, nullable=False, index=True)
    type = Column(String(20), nullable=False)
    description = Column(Text, nullable=True)
    parent_id = Column(Integer, ForeignKey("finance_categories.id"), nullable=True)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    parent = relationship("FinanceCategory", remote_side=[id], backref="children")
    records = relationship("FinanceRecord", back_populates="category")

class FinanceRecord(Base):
    __tablename__ = "finance_records"

    id = Column(Integer, primary_key=True, index=True)
    record_no = Column(String(50), unique=True, nullable=False, index=True)
    type = Column(String(20), nullable=False)
    amount = Column(Float, nullable=False)
    balance = Column(Float, default=0)
    category_id = Column(Integer, ForeignKey("finance_categories.id"), nullable=False)
    date = Column(Date, nullable=False, index=True)
    description = Column(Text, nullable=True)
    operator = Column(String(100), nullable=True)
    payment_method = Column(String(50), nullable=True)
    invoice_no = Column(String(100), nullable=True)
    remark = Column(Text, nullable=True)
    is_approved = Column(Boolean, default=True)
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    laboratory_id = Column(Integer, ForeignKey("laboratories.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    category = relationship("FinanceCategory", back_populates="records")
    user = relationship("User", foreign_keys=[user_id])
    approved_user = relationship("User", foreign_keys=[approved_by])
    laboratory = relationship("Laboratory")
    logs = relationship("FinanceOperationLog", back_populates="record")

class FinanceOperationLog(Base):
    __tablename__ = "finance_operation_logs"

    id = Column(Integer, primary_key=True, index=True)
    record_id = Column(Integer, ForeignKey("finance_records.id"), nullable=True)
    action = Column(String(50), nullable=False)
    action_details = Column(Text, nullable=True)
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user_name = Column(String(100), nullable=True)
    user_role = Column(String(20), nullable=True)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    record = relationship("FinanceRecord", back_populates="logs")
    user = relationship("User")

class PaperType(str, PyEnum):
    THESIS = "thesis"
    PAPER = "paper"

class PaperStatus(str, PyEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    PUBLISHED = "published"
    REJECTED = "rejected"

class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    authors = Column(String(500), nullable=True)
    paper_type = Column(String(20), nullable=False, default="paper")
    abstract = Column(Text, nullable=True)
    keywords = Column(String(500), nullable=True)
    publication = Column(String(300), nullable=True)
    publication_date = Column(Date, nullable=True)
    journal = Column(String(300), nullable=True)
    volume = Column(String(50), nullable=True)
    issue = Column(String(50), nullable=True)
    pages = Column(String(50), nullable=True)
    doi = Column(String(200), nullable=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    advisor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    lab_profile_id = Column(Integer, ForeignKey("lab_profiles.id"), nullable=True)
    status = Column(String(20), default="draft")
    is_active = Column(Boolean, default=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    files = relationship("PaperFile", back_populates="paper", cascade="all, delete-orphan")
    student = relationship("User", foreign_keys=[student_id])
    advisor = relationship("User", foreign_keys=[advisor_id])
    creator = relationship("User", foreign_keys=[created_by])
    lab_profile = relationship("LabProfile")

class PaperFile(Base):
    __tablename__ = "paper_files"

    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=False)
    filename = Column(String(500), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, default=0)
    file_type = Column(String(100), nullable=True)
    description = Column(String(500), nullable=True)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    paper = relationship("Paper", back_populates="files")
    uploader = relationship("User", foreign_keys=[uploaded_by])