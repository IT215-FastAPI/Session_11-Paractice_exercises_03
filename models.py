from sqlalchemy import Column, Integer, String, Enum
from database import Base


class MedicalDeviceModel(Base):
    __tablename__ = "medical_devices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_code = Column(String(50), unique=True, nullable=False)
    device_name = Column(String(255), nullable=False)
    department = Column(String(100), nullable=False)
    status = Column(Enum("ACTIVE", "INACTIVE", name="device_status"), default="ACTIVE", nullable=False)
