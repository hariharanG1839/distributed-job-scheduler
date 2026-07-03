# API Documentation

## Base URL

Backend API runs at:
    http://localhost:8000

Swagger UI is available at:
    http://localhost:8000/docs

# 1. Health API
GET /health

Checks whether the backend service is running.

Request
GET /health
Example Response
{
  "status": "ok"
}
Purpose

Used to verify that the FastAPI backend is up and reachable.

# 2. Jobs API
POST /jobs/

Creates a new job in the system.

Depending on the payload:

if scheduled_at is not provided or is in the past/current time, the job is created as pending
if scheduled_at is in the future, the job is created as scheduled

The backend automatically attaches:

    default project
    default queue
    default retry policy

if the caller does not explicitly provide them.

POST /jobs/ Request Body
Immediate job example
{
  "name": "phase1-immediate-job",
  "payload": {
    "task": "run now"
  }
}

Scheduled job example
{
  "name": "scheduled-job-1",
  "payload": {
    "task": "run later"
  },
  "scheduled_at": "2026-12-31T10:00:00Z"
}

POST /jobs/ Example Response for Immediate Job
{
  "id": 1,
  "name": "phase1-immediate-job",
  "status": "pending",
  "project_id": 1,
  "queue_id": 1,
  "retry_policy_id": 1,
  "payload": {
    "task": "run now"
  },
  "result": null,
  "error_message": null,
  "attempt_count": 0,
  "scheduled_at": null,
  "available_at": "2026-07-03T13:50:30.866745Z",
  "started_at": null,
  "completed_at": null,
  "created_at": "2026-07-03T13:50:30.864080Z",
  "updated_at": "2026-07-03T13:50:30.864080Z"
}

POST /jobs/ Example Response for Scheduled Job
{
  "id": 2,
  "name": "scheduled-job-1",
  "status": "scheduled",
  "project_id": 1,
  "queue_id": 1,
  "retry_policy_id": 1,
  "payload": {
    "task": "run later"
  },
  "result": null,
  "error_message": null,
  "attempt_count": 0,
  "scheduled_at": "2026-12-31T10:00:00Z",
  "available_at": "2026-12-31T10:00:00Z",
  "started_at": null,
  "completed_at": null,
  "created_at": "2026-07-03T13:35:01.767658Z",
  "updated_at": "2026-07-03T13:35:01.767658Z"
}

GET /jobs/
Returns all jobs in descending order of creation / ID.

Request
GET /jobs/
Example Response
[
  {
    "id": 2,
    "name": "phase1-immediate-job",
    "status": "completed",
    "project_id": 1,
    "queue_id": 1,
    "retry_policy_id": 1,
    "payload": {
      "task": "run now"
    },
    "result": {
      "message": "Job phase1-immediate-job processed successfully"
    },
    "error_message": null,
    "attempt_count": 1,
    "scheduled_at": null,
    "available_at": "2026-07-03T13:50:30.866745Z",
    "started_at": "2026-07-03T13:50:33.000000Z",
    "completed_at": "2026-07-03T13:50:38.000000Z",
    "created_at": "2026-07-03T13:50:30.864080Z",
    "updated_at": "2026-07-03T13:50:38.000000Z"
  }
]

# 3. Job Lifecycle

A job moves through the following states:

scheduled

Used when a job is created with a future scheduled_at timestamp.

pending

Used when a job is ready to be picked by a worker.

running

Set by the worker when it claims and starts executing the job.

completed

Set by the worker after successful execution.

failed

Set if job execution fails.

# 4. Worker Behaviour

The worker continuously polls the database for runnable jobs.

A job is considered runnable if:

status is pending
or it is a scheduled job whose available_at time has arrived and has been promoted to pending

When a worker picks a job:

it marks the job as running
it creates a job_executions record
it simulates processing
it marks the job as completed
it stores the execution result
it updates worker heartbeat / status

# 5. Frontend Usage

The React dashboard performs two main actions.

Create Job

The user submits:

job name
task payload
optional scheduled timestamp

This triggers:

POST /jobs/
View Jobs

The dashboard fetches all jobs and displays:

job id
name
status
task payload
result
created time

This triggers:

GET /jobs/

# 6. Notes
    The current implementation uses a polling worker model.
    PostgreSQL is the single source of truth for jobs, workers, and execution history.
    Default project, queue, and retry policy are used for simplified testing.
    Swagger UI can be used to test both immediate and scheduled job creation.