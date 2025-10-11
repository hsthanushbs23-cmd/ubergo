from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    rides = relationship("RideRequest", back_populates="user")

class Driver(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    status = Column(String, default="available")  # available, busy
    rides = relationship("RideRequest", back_populates="driver")

class RideRequest(Base):
    __tablename__ = "ride_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    source = Column(String, nullable=False)
    destination = Column(String, nullable=False)
    status = Column(String, default="pending")  # pending, accepted, completed
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=True)
    user = relationship("User", back_populates="rides")
    driver = relationship("Driver", back_populates="rides")
