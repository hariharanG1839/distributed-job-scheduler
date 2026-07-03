# Architecture Diagram and System Flow

## High-Level Architecture

The system consists of four main services:

1. **Frontend**  
   React dashboard for creating jobs and viewing job status.

2. **Backend API**  
   FastAPI service that exposes REST endpoints and writes scheduler data to PostgreSQL.

3. **Worker Service**  
   Background worker process that polls the database for runnable jobs, processes them, and updates job / execution state.

4. **PostgreSQL Database**  
   Stores jobs, queues, retry policies, workers, and execution history.

---

## Architecture Diagram

```text
+---------------------+
|     USER / BROWSER  |
+----------+----------+
           |
           v
+---------------------+
|  REACT FRONTEND     |
|  (Job Dashboard)    |
+----------+----------+
           |
           | REST API calls
           v
+---------------------+
|  FASTAPI BACKEND    |
|  - create jobs      |
|  - list jobs        |
|  - health endpoint  |
|  - DB bootstrap     |
+----------+----------+
           |
           | read / write
           v
+---------------------+
|   POSTGRESQL DB     |
|  - projects         |
|  - queues           |
|  - retry_policies   |
|  - jobs             |
|  - job_executions   |
|  - workers          |
+---------------------+

+---------------------+
|   WORKER SERVICE    |
|  - polls DB         |
|  - finds jobs       |
|  - marks running    |
|  - processes jobs   |
|  - marks completed  |
+----------+----------+
           |
           | read / write
           v
+---------------------+
|   POSTGRESQL DB     |
+---------------------+

```

# Component Responsibilities
1. Frontend

The frontend is built using React + Vite.

It is responsible for:
    creating jobs
    sending job requests to the backend
    displaying the list of jobs
    showing job status, payload, result, and timestamps

2. Backend API

The backend is built using FastAPI.

It is responsible for:
    exposing REST endpoints such as /health and /jobs/
    validating incoming job creation requests
    creating job records in PostgreSQL
    assigning default project / queue / retry policy
    returning job data to the frontend and Swagger UI
    initializing database schema and seed data at startup

3. Worker Service

The worker is a separate Python service.

It is responsible for:
    polling the database for runnable jobs
    claiming a pending job
    marking the job as running
    creating a job execution record
    simulating / processing the job
    marking the job as completed or failed
    updating worker status and heartbeat metadata

4. PostgreSQL Database

PostgreSQL acts as the system of record for the scheduler.

It stores:
    projects
    queues
    retry policies
    jobs
    job execution history
    worker records

# Immediate Job Flow

When a user creates an immediate job, the system behaves as follows:

## Step-by-step flow
    User enters job details in the React frontend or Swagger UI.
    Frontend sends a POST /jobs/ request to the FastAPI backend.
    Backend validates the request and inserts a new row into the jobs table with pending status.
    Worker polls the database and finds the pending job.
    Worker updates the job status to running.
    Worker inserts a record into job_executions.
    Worker simulates processing and generates a result.
    Worker updates the job row to completed and stores the result.

# Scheduled Job Flow

When a user creates a scheduled job, the system behaves as follows:

Step-by-step flow
    User sends a job request with a future scheduled_at timestamp.
    Backend stores the job with scheduled status and an available_at value.
    Worker continues polling the database.
    Worker ignores the job until the scheduled / available time is reached.
    Once the job becomes runnable, the worker processes it like a normal job.
    Job status eventually moves to running and then completed.

# Runtime Deployment

The project runs through Docker Compose and starts the following containers:

scheduler_db
scheduler_backend
scheduler_worker
scheduler_frontend

This makes the project reproducible and easy to run using a single command.

# Summary

The architecture separates concerns clearly:

Frontend handles user interaction
Backend handles API logic and persistence
Worker handles asynchronous job execution
PostgreSQL stores scheduler state and execution history

This design mirrors a production-inspired distributed job scheduler where API requests and job execution are decoupled.