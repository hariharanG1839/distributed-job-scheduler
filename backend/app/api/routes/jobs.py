from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.job import Job
from app.models.project import Project
from app.models.queue import Queue
from app.models.retry_policy import RetryPolicy
from app.schemas.job import JobCreate, JobResponse

router = APIRouter(prefix="/jobs", tags=["jobs"])


DEFAULT_PROJECT_NAME = "Default Project"
DEFAULT_QUEUE_NAME = "default"
DEFAULT_RETRY_POLICY_NAME = "default-fixed"


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_default_project(db: Session) -> Project:
    project = db.query(Project).filter(Project.name == DEFAULT_PROJECT_NAME).first()
    if not project:
        raise HTTPException(status_code=500, detail="Default project not found")
    return project


def get_default_queue(db: Session, project_id: int) -> Queue:
    queue = (
        db.query(Queue)
        .filter(Queue.project_id == project_id, Queue.name == DEFAULT_QUEUE_NAME)
        .first()
    )
    if not queue:
        raise HTTPException(status_code=500, detail="Default queue not found")
    return queue


def get_default_retry_policy(db: Session) -> RetryPolicy:
    retry_policy = (
        db.query(RetryPolicy)
        .filter(RetryPolicy.name == DEFAULT_RETRY_POLICY_NAME)
        .first()
    )
    if not retry_policy:
        raise HTTPException(status_code=500, detail="Default retry policy not found")
    return retry_policy


@router.post("/", response_model=JobResponse)
def create_job(job_in: JobCreate, db: Session = Depends(get_db)):
    # Resolve defaults if caller did not provide IDs
    default_project = get_default_project(db)

    project_id = job_in.project_id or default_project.id

    if job_in.queue_id:
        queue = db.query(Queue).filter(Queue.id == job_in.queue_id).first()
        if not queue:
            raise HTTPException(status_code=404, detail="Queue not found")
        queue_id = queue.id
    else:
        queue = get_default_queue(db, project_id)
        queue_id = queue.id

    if job_in.retry_policy_id:
        retry_policy = (
            db.query(RetryPolicy)
            .filter(RetryPolicy.id == job_in.retry_policy_id)
            .first()
        )
        if not retry_policy:
            raise HTTPException(status_code=404, detail="Retry policy not found")
        retry_policy_id = retry_policy.id
    else:
        retry_policy = get_default_retry_policy(db)
        retry_policy_id = retry_policy.id

    now = datetime.now(timezone.utc)

    if job_in.scheduled_at and job_in.scheduled_at > now:
        status = "scheduled"
        available_at = job_in.scheduled_at
    else:
        status = "pending"
        available_at = now

    job = Job(
        name=job_in.name,
        project_id=project_id,
        queue_id=queue_id,
        retry_policy_id=retry_policy_id,
        payload=job_in.payload,
        status=status,
        scheduled_at=job_in.scheduled_at,
        available_at=available_at,
        attempt_count=0,
    )

    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.get("/", response_model=list[JobResponse])
def list_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Job).order_by(Job.id.desc()).all()
    return jobs