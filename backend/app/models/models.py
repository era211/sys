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
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    devices = relationship("Device", back_populates="user")
    reservations = relationship("Reservation", back_populates="user")
    experiments = relationship("Experiment", back_populates="user")
    attendances = relationship("Attendance", back_populates="user")
    notifications = relationship("Notification", back_populates="user")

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

class Attendance(Base):
    __tablename__ = "attendances"

    id = Column(Integer, primary_key=True, index=True)
    check_in_time = Column(DateTime(timezone=True), nullable=False)
    check_out_time = Column(DateTime(timezone=True), nullable=True)
    duration = Column(Float, nullable=True)
    date = Column(Date, nullable=False, index=True)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="attendances")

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

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=True)
    type = Column(String(20), default="info")
    is_read = Column(Boolean, default=False)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="notifications")

class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())