import os
import time
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.db.session import SessionLocal, engine
from app.db.base import Base
from app.db.base_class import *  # noqa: F401,F403

from app.models.job import Job
from app.models.job_execution import JobExecution
from app.models.worker import Worker

POLL_INTERVAL = 3
PROCESSING_TIME = 5
WORKER_NAME = os.getenv("WORKER_NAME", "worker-1")


def utcnow():
    return datetime.now(timezone.utc)


def get_or_create_worker(db: Session) -> Worker:
    worker = db.query(Worker).filter(Worker.worker_name == WORKER_NAME).first()

    if worker:
        worker.status = "idle"
        worker.last_heartbeat_at = utcnow()
        db.commit()
        db.refresh(worker)
        return worker

    worker = Worker(
        worker_name=WORKER_NAME,
        status="idle",
        last_heartbeat_at=utcnow(),
    )
    db.add(worker)
    db.commit()
    db.refresh(worker)
    return worker


def heartbeat_worker(db: Session, worker: Worker, status: str | None = None):
    if status:
        worker.status = status
    worker.last_heartbeat_at = utcnow()
    db.commit()
    db.refresh(worker)


def create_execution(db: Session, job: Job, worker: Worker) -> JobExecution:
    execution = JobExecution(
        job_id=job.id,
        worker_id=worker.id,
        attempt_number=job.attempt_count,
        status="running",
        started_at=utcnow(),
    )
    db.add(execution)
    db.commit()
    db.refresh(execution)
    return execution


def mark_execution_completed(db: Session, execution: JobExecution, output: dict):
    execution.status = "completed"
    execution.output = output
    execution.finished_at = utcnow()
    db.commit()
    db.refresh(execution)


def mark_execution_failed(db: Session, execution: JobExecution, error_message: str):
    execution.status = "failed"
    execution.error_message = error_message
    execution.finished_at = utcnow()
    db.commit()
    db.refresh(execution)


def process_job(db: Session, job: Job, worker: Worker):
    execution = None

    try:
        print(f"[WORKER] Picked job {job.id} - {job.name}", flush=True)

        # Mark job as running
        job.status = "running"
        job.attempt_count += 1
        job.started_at = utcnow()
        job.last_claimed_by_worker_id = worker.id
        worker.current_job_id = job.id
        worker.status = "busy"
        worker.last_heartbeat_at = utcnow()

        db.commit()
        db.refresh(job)
        db.refresh(worker)

        # Create execution record
        execution = create_execution(db, job, worker)

        print(f"[WORKER] Processing job {job.id}...", flush=True)
        time.sleep(PROCESSING_TIME)

        # Fake processing result
        result = {
            "message": f"Job {job.name} processed successfully"
        }

        job.status = "completed"
        job.result = result
        job.error_message = None
        job.completed_at = utcnow()

        worker.current_job_id = None
        worker.status = "idle"
        worker.last_heartbeat_at = utcnow()

        db.commit()
        db.refresh(job)
        db.refresh(worker)

        mark_execution_completed(db, execution, result)

        print(f"[WORKER] Completed job {job.id}", flush=True)

    except Exception as e:
        db.rollback()
        error_message = str(e)

        try:
            # Re-fetch worker/job if needed after rollback
            db.refresh(worker)
            db.refresh(job)

            job.status = "failed"
            job.error_message = error_message
            job.completed_at = utcnow()

            worker.current_job_id = None
            worker.status = "idle"
            worker.last_heartbeat_at = utcnow()

            db.commit()
            db.refresh(job)
            db.refresh(worker)

            if execution:
                mark_execution_failed(db, execution, error_message)

        except Exception:
            db.rollback()

        print(f"[WORKER] Job {job.id} failed: {error_message}", flush=True)


def claim_next_runnable_job(db: Session) -> Job | None:
    now = utcnow()

    job = (
        db.query(Job)
        .filter(
            Job.status == "pending",
            Job.available_at.isnot(None),
            Job.available_at <= now,
        )
        .order_by(Job.id.asc())
        .first()
    )

    return job


def worker_loop():
    print("[WORKER] Worker started. Polling for runnable jobs...", flush=True)

    db = SessionLocal()
    try:
        worker = get_or_create_worker(db)
        print(f"[WORKER] Registered worker: {worker.worker_name} (id={worker.id})", flush=True)
    finally:
        db.close()

    while True:
        db = SessionLocal()

        try:
            worker = db.query(Worker).filter(Worker.worker_name == WORKER_NAME).first()
            if not worker:
                worker = get_or_create_worker(db)

            heartbeat_worker(db, worker, status="idle")

            job = claim_next_runnable_job(db)

            if job:
                print(f"[WORKER] Found runnable job {job.id}", flush=True)
                process_job(db, job, worker)
            else:
                print("[WORKER] No runnable jobs found.", flush=True)

        except Exception as e:
            print(f"[WORKER] Worker loop error: {e}", flush=True)

        finally:
            db.close()

        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    worker_loop()