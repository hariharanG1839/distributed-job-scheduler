from app.db.base import Base

# Import all models so Base.metadata knows them
from app.models.project import Project  # noqa: F401
from app.models.queue import Queue  # noqa: F401
from app.models.retry_policy import RetryPolicy  # noqa: F401
from app.models.job import Job  # noqa: F401
from app.models.worker import Worker  # noqa: F401
from app.models.job_execution import JobExecution  # noqa: F401