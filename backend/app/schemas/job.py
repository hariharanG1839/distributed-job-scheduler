from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel


class JobCreate(BaseModel):
    name: str
    payload: Optional[dict[str, Any]] = None

    project_id: Optional[int] = None
    queue_id: Optional[int] = None
    retry_policy_id: Optional[int] = None

    scheduled_at: Optional[datetime] = None


class JobResponse(BaseModel):
    id: int
    name: str
    status: str

    project_id: int
    queue_id: Optional[int] = None
    retry_policy_id: Optional[int] = None

    payload: Optional[dict[str, Any]] = None
    result: Optional[dict[str, Any]] = None
    error_message: Optional[str] = None

    attempt_count: int

    scheduled_at: Optional[datetime] = None
    available_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True