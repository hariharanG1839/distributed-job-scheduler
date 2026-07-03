from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.queue import Queue
from app.models.retry_policy import RetryPolicy


DEFAULT_PROJECT_NAME = "Default Project"
DEFAULT_QUEUE_NAME = "default"
DEFAULT_RETRY_POLICY_NAME = "default-fixed"


def bootstrap_defaults(db: Session):
    # 1) Default project
    project = db.query(Project).filter(Project.name == DEFAULT_PROJECT_NAME).first()
    if not project:
        project = Project(
            name=DEFAULT_PROJECT_NAME,
            description="Default project created automatically at startup",
        )
        db.add(project)
        db.commit()
        db.refresh(project)

    # 2) Default queue
    queue = (
        db.query(Queue)
        .filter(Queue.project_id == project.id, Queue.name == DEFAULT_QUEUE_NAME)
        .first()
    )
    if not queue:
        queue = Queue(
            name=DEFAULT_QUEUE_NAME,
            project_id=project.id,
            is_paused=False,
            concurrency_limit=1,
        )
        db.add(queue)
        db.commit()
        db.refresh(queue)

    # 3) Default retry policy
    retry_policy = (
        db.query(RetryPolicy)
        .filter(RetryPolicy.name == DEFAULT_RETRY_POLICY_NAME)
        .first()
    )
    if not retry_policy:
        retry_policy = RetryPolicy(
            name=DEFAULT_RETRY_POLICY_NAME,
            max_retries=3,
            backoff_type="fixed",
            base_delay_seconds=10,
        )
        db.add(retry_policy)
        db.commit()
        db.refresh(retry_policy)

    return {
        "project_id": project.id,
        "queue_id": queue.id,
        "retry_policy_id": retry_policy.id,
    }