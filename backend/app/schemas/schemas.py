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

class AttendanceBase(BaseModel):
    check_in_time: datetime
    check_out_time: Optional[datetime] = None

class AttendanceCreate(AttendanceBase):
    pass

class Attendance(AttendanceBase):
    id: int
    user_id: int
    duration: Optional[float] = None
    date: date
    created_at: datetime
    updated_at: Optional[datetime] = None
    user: Optional[User] = None

    class Config:
        from_attributes = True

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
    type: str = "info"

class NotificationCreate(NotificationBase):
    user_id: Optional[int] = None

class Notification(NotificationBase):
    id: int
    is_read: bool
    user_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True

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