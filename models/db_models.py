from sqlalchemy import Column, Integer, String, Date, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class OilRig(Base):
    __tablename__ = "oilrig"

    rig_id            = Column(Integer, primary_key=True, autoincrement=True)
    rig_name          = Column(String(100), nullable=False)
    location          = Column(String(200), nullable=False)
    installation_date = Column(Date, nullable=False)
    status            = Column(String(50), nullable=False, default="active")

    sensors      = relationship("Sensor", back_populates="rig", cascade="all, delete")
    maintenances = relationship("MaintenanceRecord", back_populates="rig", cascade="all, delete")

class Sensor(Base):
    __tablename__ = "sensor"

    sensor_id         = Column(Integer, primary_key=True, autoincrement=True)
    rig_id            = Column(Integer, ForeignKey("oilrig.rig_id", ondelete="CASCADE"), nullable=False)
    sensor_type       = Column(String(100), nullable=False)
    installation_date = Column(Date, nullable=False)
    status            = Column(String(50), nullable=False, default="active")

    rig = relationship("OilRig", back_populates="sensors")

class Technician(Base):
    __tablename__ = "technician"

    tech_id        = Column(Integer, primary_key=True, autoincrement=True)
    name           = Column(String(100), nullable=False)
    specialization = Column(String(100), nullable=False)
    phone          = Column(String(20))
    email          = Column(String(100), unique=True)

    maintenances = relationship("MaintenanceTechnician", back_populates="technician")

class MaintenanceRecord(Base):
    __tablename__ = "maintenancerecord"

    maintenance_id   = Column(Integer, primary_key=True, autoincrement=True)
    rig_id           = Column(Integer, ForeignKey("oilrig.rig_id", ondelete="CASCADE"), nullable=False)
    maintenance_date = Column(Date, nullable=False)
    maintenance_type = Column(String(100), nullable=False)
    cost             = Column(Numeric(15, 2), nullable=False, default=0)
    status           = Column(String(50), nullable=False, default="scheduled")

    rig         = relationship("OilRig", back_populates="maintenances")
    technicians = relationship("MaintenanceTechnician", back_populates="maintenance", cascade="all, delete")

class MaintenanceTechnician(Base):
    __tablename__ = "maintenancetechnician"

    maintenance_id = Column(Integer, ForeignKey("maintenancerecord.maintenance_id", ondelete="CASCADE"), primary_key=True)
    tech_id        = Column(Integer, ForeignKey("technician.tech_id", ondelete="CASCADE"), primary_key=True)
    role           = Column(String(100), default="technician")

    maintenance = relationship("MaintenanceRecord", back_populates="technicians")
    technician  = relationship("Technician", back_populates="maintenances")