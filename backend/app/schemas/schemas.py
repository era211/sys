from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime, date
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"
    ASSISTANT = "assistant"

class StatusEnum(str, Enum):
    AVAILABLE = "available"
    IN_USE = "in_use"
    MAINTENANCE = "maintenance"
    UNAVAILABLE = "unavailable"

class ReservationStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"
    COMPLETED = "completed"

class ExperimentStatus(str, Enum):
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    PUBLISHED = "published"

class MaintenanceType(str, Enum):
    ROUTINE = "routine"
    REPAIR = "repair"
    UPGRADE = "upgrade"
    INSPECTION = "inspection"

class NotificationType(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    SUCCESS = "success"
    GENERAL = "general"
    CLEANING = "cleaning"
    CONFERENCE_DDL = "conference_ddl"

class NotificationSource(str, Enum):
    MANUAL = "manual"
    AUTO = "auto"

class ConferenceLevel(str, Enum):
    A = "A"
    B = "B"
    C = "C"

class UserBase(BaseModel):
    username: str
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    role: str = "student"
    student_id: Optional[str] = None
    major: Optional[str] = None
    grade: Optional[str] = None
    advisor: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    role: Optional[str] = None
    student_id: Optional[str] = None
    major: Optional[str] = None
    grade: Optional[str] = None
    advisor: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None

class PasswordChange(BaseModel):
    old_password: str
    new_password: str

class UserLogin(BaseModel):
    username: str
    password: str

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: User

class LaboratoryBase(BaseModel):
    name: str
    code: str
    location: Optional[str] = None
    capacity: int = 0
    manager: Optional[str] = None
    description: Optional[str] = None
    status: str = "available"

class LaboratoryCreate(LaboratoryBase):
    pass

class LaboratoryUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    location: Optional[str] = None
    capacity: Optional[int] = None
    manager: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None

class Laboratory(LaboratoryBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class DeviceBase(BaseModel):
    name: str
    code: str
    type: Optional[str] = None
    model: Optional[str] = None
    brand: Optional[str] = None
    serial_number: Optional[str] = None
    purchase_date: Optional[date] = None
    price: Optional[float] = None
    status: str = "available"
    location: Optional[str] = None
    description: Optional[str] = None
    maintenance_cycle: int = 0
    last_maintenance: Optional[date] = None
    laboratory_id: Optional[int] = None
    user_id: Optional[int] = None

class DeviceCreate(DeviceBase):
    pass

class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    type: Optional[str] = None
    model: Optional[str] = None
    brand: Optional[str] = None
    serial_number: Optional[str] = None
    purchase_date: Optional[date] = None
    price: Optional[float] = None
    status: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    maintenance_cycle: Optional[int] = None
    last_maintenance: Optional[date] = None
    laboratory_id: Optional[int] = None
    user_id: Optional[int] = None

class Device(DeviceBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    laboratory: Optional[Laboratory] = None
    user: Optional[User] = None

    class Config:
        from_attributes = True

class ReservationBase(BaseModel):
    title: str
    purpose: Optional[str] = None
    start_time: datetime
    end_time: datetime
    remarks: Optional[str] = None
    laboratory_id: Optional[int] = None
    device_id: Optional[int] = None

class ReservationCreate(ReservationBase):
    pass

class ReservationUpdate(BaseModel):
    title: Optional[str] = None
    purpose: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: Optional[str] = None
    remarks: Optional[str] = None

class Reservation(ReservationBase):
    id: int
    user_id: int
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    user: Optional[User] = None
    laboratory: Optional[Laboratory] = None
    device: Optional[Device] = None

    class Config:
        from_attributes = True

class ExperimentBase(BaseModel):
    title: str
    content: Optional[str] = None
    purpose: Optional[str] = None
    hypothesis: Optional[str] = None
    procedure: Optional[str] = None
    result: Optional[str] = None
    conclusion: Optional[str] = None
    status: str = "draft"
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    laboratory_id: Optional[int] = None

class ExperimentCreate(ExperimentBase):
    pass

class ExperimentUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    purpose: Optional[str] = None
    hypothesis: Optional[str] = None
    procedure: Optional[str] = None
    result: Optional[str] = None
    conclusion: Optional[str] = None
    status: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    laboratory_id: Optional[int] = None

class Experiment(ExperimentBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    user: Optional[User] = None
    laboratory: Optional[Laboratory] = None

    class Config:
        from_attributes = True

class WorkStationStatus(str, Enum):
    AVAILABLE = "available"
    OCCUPIED = "occupied"
    MAINTENANCE = "maintenance"
    INACTIVE = "inactive"

class WorkStationBase(BaseModel):
    code: str
    name: str
    location: Optional[str] = None
    row: Optional[int] = None
    col: Optional[int] = None
    status: str = "available"
    description: Optional[str] = None
    is_active: bool = True

class WorkStationCreate(WorkStationBase):
    pass

class WorkStationUpdate(BaseModel):
    code: Optional[str] = None
    name: Optional[str] = None
    location: Optional[str] = None
    row: Optional[int] = None
    col: Optional[int] = None
    status: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    current_user_id: Optional[int] = None

class WorkStation(WorkStationBase):
    id: int
    current_user_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    current_user: Optional[User] = None
    bound_user: Optional[User] = None

    class Config:
        from_attributes = True

class WorkStationDetail(WorkStation):
    pass

class AttendanceBase(BaseModel):
    check_in_time: datetime
    check_out_time: Optional[datetime] = None

class AttendanceCreate(AttendanceBase):
    workstation_id: Optional[int] = None

class CheckInRequest(BaseModel):
    workstation_id: Optional[int] = None

class AttendanceUpdate(BaseModel):
    check_out_time: Optional[datetime] = None
    duration: Optional[float] = None

class Attendance(AttendanceBase):
    id: int
    user_id: int
    workstation_id: Optional[int] = None
    duration: Optional[float] = None
    date: date
    created_at: datetime
    updated_at: Optional[datetime] = None
    user: Optional[User] = None
    workstation: Optional[WorkStation] = None

    class Config:
        from_attributes = True

class AttendanceDetail(Attendance):
    pass

class DailyAttendanceStats(BaseModel):
    date: date
    total_users: int = 0
    checked_in: int = 0
    checked_out: int = 0
    avg_duration: float = 0.0
    total_duration: float = 0.0

class UserAttendanceStats(BaseModel):
    user_id: int
    user_name: str
    total_days: int = 0
    total_duration: float = 0.0
    avg_duration: float = 0.0
    late_days: int = 0
    early_leave_days: int = 0

class WorkStationUsageStats(BaseModel):
    workstation_id: int
    workstation_code: str
    workstation_name: str
    total_uses: int = 0
    total_duration: float = 0.0
    avg_duration: float = 0.0
    current_user: Optional[str] = None

class MaintenanceBase(BaseModel):
    title: str
    description: Optional[str] = None
    type: str = "routine"
    status: str = "scheduled"
    scheduled_date: Optional[date] = None
    completed_date: Optional[date] = None
    cost: Optional[float] = None
    remarks: Optional[str] = None

class MaintenanceCreate(MaintenanceBase):
    device_id: int

class MaintenanceUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    status: Optional[str] = None
    scheduled_date: Optional[date] = None
    completed_date: Optional[date] = None
    cost: Optional[float] = None
    remarks: Optional[str] = None

class Maintenance(MaintenanceBase):
    id: int
    device_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    device: Optional[Device] = None

    class Config:
        from_attributes = True

class NotificationBase(BaseModel):
    title: str
    content: Optional[str] = None
    type: str = "general"
    source: str = "manual"
    priority: int = 0
    expires_at: Optional[datetime] = None

class NotificationCreate(NotificationBase):
    user_id: Optional[int] = None

class NotificationUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    type: Optional[str] = None
    priority: Optional[int] = None
    expires_at: Optional[datetime] = None
    is_read: Optional[bool] = None

class Notification(NotificationBase):
    id: int
    is_read: bool
    user_id: Optional[int] = None
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ConferenceDDLBase(BaseModel):
    conference_name: str
    conference_name_en: Optional[str] = None
    level: str = "C"
    deadline_date: datetime
    notification_date: Optional[datetime] = None
    conference_date: Optional[date] = None
    location: Optional[str] = None
    link_url: Optional[str] = None
    description: Optional[str] = None
    keywords: Optional[str] = None
    source_url: Optional[str] = None
    source_name: Optional[str] = None

class ConferenceDDLCreate(ConferenceDDLBase):
    notification_id: int

class ConferenceDDLUpdate(BaseModel):
    conference_name: Optional[str] = None
    conference_name_en: Optional[str] = None
    level: Optional[str] = None
    deadline_date: Optional[datetime] = None
    notification_date: Optional[datetime] = None
    conference_date: Optional[date] = None
    location: Optional[str] = None
    link_url: Optional[str] = None
    description: Optional[str] = None
    keywords: Optional[str] = None
    source_url: Optional[str] = None
    source_name: Optional[str] = None
    is_expired: Optional[bool] = None

class ConferenceDDL(ConferenceDDLBase):
    id: int
    notification_id: int
    last_updated: Optional[datetime] = None
    is_expired: bool = False
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class NotificationWithConferenceDDL(Notification):
    conference_ddl: Optional[ConferenceDDL] = None

class ItemBase(BaseModel):
    name: str
    description: Optional[str] = None

class ItemCreate(ItemBase):
    pass

class ItemUpdate(ItemBase):
    pass

class Item(ItemBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class DashboardStats(BaseModel):
    total_users: int
    total_laboratories: int
    total_devices: int
    total_experiments: int
    today_attendances: int
    pending_reservations: int
    active_devices: int
    maintenance_devices: int

class AchievementType(str, Enum):
    PAPER = "paper"
    PATENT = "patent"
    PROJECT = "project"
    AWARD = "award"
    SOFTWARE = "software"
    OTHER = "other"

class TaskStatus(str, Enum):
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"

class ServerStatus(str, Enum):
    AVAILABLE = "available"
    BUSY = "busy"
    MAINTENANCE = "maintenance"
    OFFLINE = "offline"
    ERROR = "error"

class LabProfileBase(BaseModel):
    name: str
    name_en: Optional[str] = None
    code: str
    logo_url: Optional[str] = None
    location: Optional[str] = None
    building: Optional[str] = None
    room: Optional[str] = None
    established_year: Optional[int] = None
    director: Optional[str] = None
    director_title: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    introduction: Optional[str] = None
    mission: Optional[str] = None
    vision: Optional[str] = None
    history: Optional[str] = None
    facilities: Optional[str] = None
    achievements_overview: Optional[str] = None
    is_active: bool = True
    sort_order: int = 0

class LabProfileCreate(LabProfileBase):
    pass

class LabProfileUpdate(BaseModel):
    name: Optional[str] = None
    name_en: Optional[str] = None
    code: Optional[str] = None
    logo_url: Optional[str] = None
    location: Optional[str] = None
    building: Optional[str] = None
    room: Optional[str] = None
    established_year: Optional[int] = None
    director: Optional[str] = None
    director_title: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    introduction: Optional[str] = None
    mission: Optional[str] = None
    vision: Optional[str] = None
    history: Optional[str] = None
    facilities: Optional[str] = None
    achievements_overview: Optional[str] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None

class LabProfile(LabProfileBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class TeacherBase(BaseModel):
    name: str
    name_en: Optional[str] = None
    avatar_url: Optional[str] = None
    title: Optional[str] = None
    position: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    office: Optional[str] = None
    research_interests: Optional[str] = None
    education: Optional[str] = None
    experience: Optional[str] = None
    publications: Optional[str] = None
    projects: Optional[str] = None
    honors: Optional[str] = None
    personal_website: Optional[str] = None
    lab_profile_id: Optional[int] = None
    sort_order: int = 0
    is_active: bool = True

class TeacherCreate(TeacherBase):
    pass

class TeacherUpdate(BaseModel):
    name: Optional[str] = None
    name_en: Optional[str] = None
    avatar_url: Optional[str] = None
    title: Optional[str] = None
    position: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    office: Optional[str] = None
    research_interests: Optional[str] = None
    education: Optional[str] = None
    experience: Optional[str] = None
    publications: Optional[str] = None
    projects: Optional[str] = None
    honors: Optional[str] = None
    personal_website: Optional[str] = None
    lab_profile_id: Optional[int] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None

class Teacher(TeacherBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ResearchDirectionBase(BaseModel):
    name: str
    name_en: Optional[str] = None
    description: Optional[str] = None
    icon: Optional[str] = None
    key_technologies: Optional[str] = None
    applications: Optional[str] = None
    lab_profile_id: Optional[int] = None
    sort_order: int = 0
    is_active: bool = True

class ResearchDirectionCreate(ResearchDirectionBase):
    pass

class ResearchDirectionUpdate(BaseModel):
    name: Optional[str] = None
    name_en: Optional[str] = None
    description: Optional[str] = None
    icon: Optional[str] = None
    key_technologies: Optional[str] = None
    applications: Optional[str] = None
    lab_profile_id: Optional[int] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None

class ResearchDirection(ResearchDirectionBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ResearchAchievementBase(BaseModel):
    title: str
    type: str = "paper"
    authors: Optional[str] = None
    publication: Optional[str] = None
    publication_date: Optional[date] = None
    journal: Optional[str] = None
    volume: Optional[str] = None
    issue: Optional[str] = None
    pages: Optional[str] = None
    doi: Optional[str] = None
    patent_number: Optional[str] = None
    project_number: Optional[str] = None
    funding_amount: Optional[float] = None
    funding_source: Optional[str] = None
    abstract: Optional[str] = None
    keywords: Optional[str] = None
    link_url: Optional[str] = None
    google_scholar_url: Optional[str] = None
    citations: Optional[int] = 0
    image_url: Optional[str] = None
    lab_profile_id: Optional[int] = None
    sort_order: int = 0
    is_active: bool = True

class ResearchAchievementCreate(ResearchAchievementBase):
    pass

class ResearchAchievementUpdate(BaseModel):
    title: Optional[str] = None
    type: Optional[str] = None
    authors: Optional[str] = None
    publication: Optional[str] = None
    publication_date: Optional[date] = None
    journal: Optional[str] = None
    volume: Optional[str] = None
    issue: Optional[str] = None
    pages: Optional[str] = None
    doi: Optional[str] = None
    patent_number: Optional[str] = None
    project_number: Optional[str] = None
    funding_amount: Optional[float] = None
    funding_source: Optional[str] = None
    abstract: Optional[str] = None
    keywords: Optional[str] = None
    link_url: Optional[str] = None
    google_scholar_url: Optional[str] = None
    citations: Optional[int] = None
    image_url: Optional[str] = None
    lab_profile_id: Optional[int] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None

class ResearchAchievement(ResearchAchievementBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class LabMemberBase(BaseModel):
    user_id: Optional[int] = None
    name: str
    student_id: Optional[str] = None
    avatar_url: Optional[str] = None
    degree: Optional[str] = None
    grade: Optional[str] = None
    major: Optional[str] = None
    advisor: Optional[str] = None
    advisor_id: Optional[int] = None
    research_topic: Optional[str] = None
    bio: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    enrollment_date: Optional[date] = None
    graduation_date: Optional[date] = None
    status: str = "active"
    lab_profile_id: Optional[int] = None
    sort_order: int = 0

class LabMemberCreate(LabMemberBase):
    pass

class LabMemberUpdate(BaseModel):
    user_id: Optional[int] = None
    name: Optional[str] = None
    student_id: Optional[str] = None
    avatar_url: Optional[str] = None
    degree: Optional[str] = None
    grade: Optional[str] = None
    major: Optional[str] = None
    advisor: Optional[str] = None
    advisor_id: Optional[int] = None
    research_topic: Optional[str] = None
    bio: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    enrollment_date: Optional[date] = None
    graduation_date: Optional[date] = None
    status: Optional[str] = None
    lab_profile_id: Optional[int] = None
    sort_order: Optional[int] = None

class LabMember(LabMemberBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class TeamActivityBase(BaseModel):
    title: str
    description: Optional[str] = None
    activity_date: Optional[date] = None
    location: Optional[str] = None
    participants: Optional[str] = None
    image_urls: Optional[str] = None
    lab_profile_id: Optional[int] = None
    sort_order: int = 0
    is_active: bool = True

class TeamActivityCreate(TeamActivityBase):
    pass

class TeamActivityUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    activity_date: Optional[date] = None
    location: Optional[str] = None
    participants: Optional[str] = None
    image_urls: Optional[str] = None
    lab_profile_id: Optional[int] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None

class TeamActivity(TeamActivityBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ServerBase(BaseModel):
    name: str
    code: str
    hostname: Optional[str] = None
    ip_address: Optional[str] = None
    ssh_port: int = 22
    ssh_user: Optional[str] = None
    ssh_password: Optional[str] = None
    ssh_key_path: Optional[str] = None
    location: Optional[str] = None
    rack: Optional[str] = None
    model: Optional[str] = None
    brand: Optional[str] = None
    purchase_date: Optional[date] = None
    warranty_expiry: Optional[date] = None
    description: Optional[str] = None
    status: str = "available"
    is_monitored: bool = True

class ServerCreate(ServerBase):
    pass

class ServerUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    hostname: Optional[str] = None
    ip_address: Optional[str] = None
    ssh_port: Optional[int] = None
    ssh_user: Optional[str] = None
    ssh_password: Optional[str] = None
    ssh_key_path: Optional[str] = None
    location: Optional[str] = None
    rack: Optional[str] = None
    model: Optional[str] = None
    brand: Optional[str] = None
    purchase_date: Optional[date] = None
    warranty_expiry: Optional[date] = None
    description: Optional[str] = None
    status: Optional[str] = None
    is_monitored: Optional[bool] = None

class Server(ServerBase):
    id: int
    last_checked_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ServerResourceBase(BaseModel):
    server_id: int
    total_cpu_cores: int = 0
    used_cpu_cores: int = 0
    total_cpu_sockets: int = 1
    cpu_model: Optional[str] = None
    cpu_frequency: Optional[str] = None
    total_memory_gb: float = 0.0
    used_memory_gb: float = 0.0
    total_storage_tb: float = 0.0
    used_storage_tb: float = 0.0
    storage_type: Optional[str] = None
    total_gpus: int = 0
    used_gpus: int = 0
    gpu_model: Optional[str] = None
    gpu_memory_gb: float = 0.0
    network_bandwidth_gbps: float = 1.0
    power_consumption_watts: Optional[int] = None
    cpu_usage_percent: float = 0.0
    memory_usage_percent: float = 0.0
    gpu_usage_percent: float = 0.0
    disk_usage_percent: float = 0.0
    uptime_seconds: int = 0
    load_average: Optional[str] = None

class ServerResourceCreate(ServerResourceBase):
    pass

class ServerResourceUpdate(BaseModel):
    total_cpu_cores: Optional[int] = None
    used_cpu_cores: Optional[int] = None
    total_cpu_sockets: Optional[int] = None
    cpu_model: Optional[str] = None
    cpu_frequency: Optional[str] = None
    total_memory_gb: Optional[float] = None
    used_memory_gb: Optional[float] = None
    total_storage_tb: Optional[float] = None
    used_storage_tb: Optional[float] = None
    storage_type: Optional[str] = None
    total_gpus: Optional[int] = None
    used_gpus: Optional[int] = None
    gpu_model: Optional[str] = None
    gpu_memory_gb: Optional[float] = None
    network_bandwidth_gbps: Optional[float] = None
    power_consumption_watts: Optional[int] = None
    cpu_usage_percent: Optional[float] = None
    memory_usage_percent: Optional[float] = None
    gpu_usage_percent: Optional[float] = None
    disk_usage_percent: Optional[float] = None
    uptime_seconds: Optional[int] = None
    load_average: Optional[str] = None

class ServerResource(ServerResourceBase):
    id: int
    last_updated: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ComputeTaskBase(BaseModel):
    name: str
    task_id: Optional[str] = None
    description: Optional[str] = None
    priority: int = 5
    required_cpu_cores: int = 1
    required_memory_gb: float = 1.0
    required_gpus: int = 0
    required_storage_gpu_memory_gb: float = 0.0
    estimated_duration_hours: Optional[float] = None
    workspace_path: Optional[str] = None
    script_path: Optional[str] = None
    command: Optional[str] = None
    environment: Optional[str] = None
    container_image: Optional[str] = None
    output_path: Optional[str] = None
    log_path: Optional[str] = None
    is_public: bool = False
    parent_task_id: Optional[int] = None

class ComputeTaskCreate(ComputeTaskBase):
    pass

class ComputeTaskUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[int] = None
    status: Optional[str] = None
    progress: Optional[int] = None
    output_path: Optional[str] = None
    log_path: Optional[str] = None
    is_public: Optional[bool] = None

class ComputeTask(ComputeTaskBase):
    id: int
    user_id: int
    server_id: Optional[int] = None
    status: str = "pending"
    progress: int = 0
    queue_position: Optional[int] = None
    pid: Optional[int] = None
    submit_time: Optional[datetime] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    actual_duration_seconds: Optional[int] = None
    exit_code: Optional[int] = None
    error_message: Optional[str] = None
    result_summary: Optional[str] = None
    allocated_cpu_cores: int = 0
    allocated_memory_gb: float = 0.0
    allocated_gpus: int = 0
    peak_cpu_usage_percent: Optional[float] = None
    peak_memory_usage_gb: Optional[float] = None
    gpu_usage: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class UsageRecordBase(BaseModel):
    server_id: int
    user_id: Optional[int] = None
    task_id: Optional[int] = None
    record_date: date
    cpu_usage_hours: float = 0.0
    gpu_usage_hours: float = 0.0
    memory_usage_gb_hours: float = 0.0
    storage_usage_tb_hours: float = 0.0
    network_upload_gb: float = 0.0
    network_download_gb: float = 0.0
    peak_cpu_percent: Optional[float] = None
    peak_memory_percent: Optional[float] = None
    peak_gpu_percent: Optional[float] = None
    cost_estimate: Optional[float] = None

class UsageRecordCreate(UsageRecordBase):
    pass

class UsageRecord(UsageRecordBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class LabProfileDetail(LabProfile):
    teachers: List[Teacher] = []
    research_directions: List[ResearchDirection] = []
    achievements: List[ResearchAchievement] = []
    members: List[LabMember] = []
    team_activities: List[TeamActivity] = []

class ServerDetail(Server):
    resources: Optional[ServerResource] = None

class TaskDetail(ComputeTask):
    user: Optional[User] = None
    server: Optional[Server] = None

class FinanceRecordType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"

class FinanceCategoryBase(BaseModel):
    name: str
    code: str
    type: str
    description: Optional[str] = None
    parent_id: Optional[int] = None
    sort_order: int = 0
    is_active: bool = True

class FinanceCategoryCreate(FinanceCategoryBase):
    pass

class FinanceCategoryUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    type: Optional[str] = None
    description: Optional[str] = None
    parent_id: Optional[int] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None

class FinanceCategory(FinanceCategoryBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    parent: Optional['FinanceCategory'] = None
    children: List['FinanceCategory'] = []

    class Config:
        from_attributes = True

class FinanceRecordBase(BaseModel):
    type: str
    amount: float
    category_id: int
    date: date
    description: Optional[str] = None
    operator: Optional[str] = None
    payment_method: Optional[str] = None
    invoice_no: Optional[str] = None
    remark: Optional[str] = None
    laboratory_id: Optional[int] = None

class FinanceRecordCreate(FinanceRecordBase):
    pass

class FinanceRecordUpdate(BaseModel):
    type: Optional[str] = None
    amount: Optional[float] = None
    category_id: Optional[int] = None
    date: Optional[date] = None
    description: Optional[str] = None
    operator: Optional[str] = None
    payment_method: Optional[str] = None
    invoice_no: Optional[str] = None
    remark: Optional[str] = None
    is_approved: Optional[bool] = None
    laboratory_id: Optional[int] = None

class FinanceRecord(FinanceRecordBase):
    id: int
    record_no: str
    balance: float
    is_approved: bool
    approved_by: Optional[int] = None
    approved_at: Optional[datetime] = None
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    category: Optional[FinanceCategory] = None
    user: Optional[User] = None
    approved_user: Optional[User] = None
    laboratory: Optional[Laboratory] = None

    class Config:
        from_attributes = True

class FinanceOperationLogBase(BaseModel):
    record_id: Optional[int] = None
    action: str
    action_details: Optional[str] = None
    old_value: Optional[str] = None
    new_value: Optional[str] = None

class FinanceOperationLog(FinanceOperationLogBase):
    id: int
    user_id: int
    user_name: Optional[str] = None
    user_role: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    created_at: datetime
    user: Optional[User] = None
    record: Optional[FinanceRecord] = None

    class Config:
        from_attributes = True

class FinanceStats(BaseModel):
    total_income: float = 0.0
    total_expense: float = 0.0
    net_balance: float = 0.0
    total_records: int = 0
    income_count: int = 0
    expense_count: int = 0

class FinanceCategoryStats(BaseModel):
    category_id: int
    category_name: str
    category_code: str
    type: str
    total_amount: float
    record_count: int

class FinanceMonthlyStats(BaseModel):
    month: str
    total_income: float
    total_expense: float
    net_balance: float
    record_count: int

class FinanceDailyStats(BaseModel):
    date: date
    total_income: float
    total_expense: float
    net_balance: float
    record_count: int

class PaperType(str, Enum):
    THESIS = "thesis"
    PAPER = "paper"

class PaperStatus(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    PUBLISHED = "published"
    REJECTED = "rejected"

class PaperFileBase(BaseModel):
    filename: str
    description: Optional[str] = None

class PaperFileCreate(PaperFileBase):
    file_path: str
    file_size: int = 0
    file_type: Optional[str] = None

class PaperFileUpdate(BaseModel):
    filename: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class PaperFile(PaperFileBase):
    id: int
    paper_id: int
    file_path: str
    file_size: int
    file_type: Optional[str] = None
    uploaded_by: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class PaperBase(BaseModel):
    title: str
    authors: Optional[str] = None
    paper_type: str = "paper"
    abstract: Optional[str] = None
    keywords: Optional[str] = None
    publication: Optional[str] = None
    publication_date: Optional[date] = None
    journal: Optional[str] = None
    volume: Optional[str] = None
    issue: Optional[str] = None
    pages: Optional[str] = None
    doi: Optional[str] = None
    student_id: Optional[int] = None
    advisor_id: Optional[int] = None
    lab_profile_id: Optional[int] = None
    status: str = "draft"

class PaperCreate(PaperBase):
    pass

class PaperUpdate(BaseModel):
    title: Optional[str] = None
    authors: Optional[str] = None
    paper_type: Optional[str] = None
    abstract: Optional[str] = None
    keywords: Optional[str] = None
    publication: Optional[str] = None
    publication_date: Optional[date] = None
    journal: Optional[str] = None
    volume: Optional[str] = None
    issue: Optional[str] = None
    pages: Optional[str] = None
    doi: Optional[str] = None
    student_id: Optional[int] = None
    advisor_id: Optional[int] = None
    lab_profile_id: Optional[int] = None
    status: Optional[str] = None
    is_active: Optional[bool] = None

class Paper(PaperBase):
    id: int
    is_active: bool
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class PaperDetail(Paper):
    files: List[PaperFile] = []
    student: Optional[User] = None
    advisor: Optional[User] = None
    creator: Optional[User] = None

class PaperStats(BaseModel):
    total_papers: int = 0
    thesis_count: int = 0
    paper_count: int = 0
    draft_count: int = 0
    submitted_count: int = 0
    published_count: int = 0

FinanceCategory.model_rebuild()
FinanceRecord.model_rebuild()
FinanceOperationLog.model_rebuild()