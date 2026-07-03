# ER Diagram and Data Model

## Entity Relationship Overview

The distributed job scheduler uses six core entities:

- **projects**: logical container for queues and jobs
- **queues**: execution lanes inside a project
- **retry_policies**: retry and backoff configuration for jobs
- **jobs**: submitted tasks to be processed by workers
- **workers**: worker processes that pick and execute jobs
- **job_executions**: execution history for each job attempt

---

## ER Diagram

```text
PROJECTS
--------
id (PK)
name
description
created_at
updated_at

    1
    |
    | has many
    v

QUEUES
------
id (PK)
name
project_id (FK -> projects.id)
is_paused
concurrency_limit
created_at
updated_at


PROJECTS
--------
id (PK)
name
description
created_at
updated_at

    1
    |
    | has many
    v

JOBS
----
id (PK)
name
project_id (FK -> projects.id)
queue_id (FK -> queues.id)
retry_policy_id (FK -> retry_policies.id)
status
payload
result
error_message
attempt_count
scheduled_at
available_at
started_at
completed_at
last_claimed_by_worker_id
created_at
updated_at


QUEUES
------
id (PK)
name
project_id (FK -> projects.id)
is_paused
concurrency_limit
created_at
updated_at

    1
    |
    | has many
    v

JOBS
----
id (PK)
name
project_id (FK -> projects.id)
queue_id (FK -> queues.id)
retry_policy_id (FK -> retry_policies.id)
status
payload
result
error_message
attempt_count
scheduled_at
available_at
started_at
completed_at
last_claimed_by_worker_id
created_at
updated_at


RETRY_POLICIES
--------------
id (PK)
name
max_retries
backoff_type
base_delay_seconds
created_at
updated_at

    1
    |
    | has many
    v

JOBS
----
id (PK)
name
project_id (FK -> projects.id)
queue_id (FK -> queues.id)
retry_policy_id (FK -> retry_policies.id)
status
payload
result
error_message
attempt_count
scheduled_at
available_at
started_at
completed_at
last_claimed_by_worker_id
created_at
updated_at


JOBS
----
id (PK)
...

    1
    |
    | has many
    v

JOB_EXECUTIONS
--------------
id (PK)
job_id (FK -> jobs.id)
worker_id (FK -> workers.id)
attempt_number
status
error_message
output
started_at
finished_at
created_at


WORKERS
-------
id (PK)
worker_name
status
current_job_id
last_heartbeat_at
created_at
updated_at

    1
    |
    | has many
    v

JOB_EXECUTIONS
--------------
id (PK)
job_id (FK -> jobs.id)
worker_id (FK -> workers.id)
attempt_number
status
error_message
output
started_at
finished_at
created_at