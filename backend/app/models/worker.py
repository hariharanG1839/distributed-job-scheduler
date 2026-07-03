from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.db.base import Base


class Worker(Base):
    __tablename__ = "workers"

    id = Column(Integer, primary_key=True, index=True)
    worker_name = Column(String(255), nullable=False, unique=True)
    status = Column(String(50), nullable=False, default="idle")  # idle, busy, offline

    current_job_id = Column(Integer, ForeignKey("jobs.id"), nullable=True)
    last_heartbeat_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    executions = relationship("JobExecution", back_populates="worker")