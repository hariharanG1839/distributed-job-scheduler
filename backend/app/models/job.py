from sqlalchemy import Column, Integer, String, DateTime, JSON, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.db.base import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(255), nullable=False)

    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    queue_id = Column(Integer, ForeignKey("queues.id", ondelete="SET NULL"), nullable=True)
    retry_policy_id = Column(Integer, ForeignKey("retry_policies.id", ondelete="SET NULL"), nullable=True)

    status = Column(String(50), nullable=False, default="pending")
    # pending, scheduled, running, completed, failed, dead_letter

    payload = Column(JSON, nullable=True)
    result = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)

    attempt_count = Column(Integer, nullable=False, default=0)

    scheduled_at = Column(DateTime(timezone=True), nullable=True)
    available_at = Column(DateTime(timezone=True), nullable=True)

    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    last_claimed_by_worker_id = Column(Integer, ForeignKey("workers.id"), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    project = relationship("Project", back_populates="jobs")
    queue = relationship("Queue", back_populates="jobs")
    retry_policy = relationship("RetryPolicy", back_populates="jobs")

    executions = relationship(
        "JobExecution",
        back_populates="job",
        cascade="all, delete-orphan"
    )

    claimed_by_worker = relationship(
        "Worker",
        foreign_keys=[last_claimed_by_worker_id]
    )