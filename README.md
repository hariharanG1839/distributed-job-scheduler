# Distributed Job Scheduler

A production-inspired distributed job scheduling platform built with **FastAPI**, **PostgreSQL**, **React**, and a background **worker service**. The system supports creating asynchronous jobs, storing them in a relational database, and executing them through a polling worker process. It includes a web dashboard for viewing and creating jobs, as well as worker and queue level operational visibility.

## Tech Stack

### Backend
- FastAPI
- SQLAlchemy ORM
- PostgreSQL
- Pydantic

### Worker
- Python worker process using polling model
- SQLAlchemy for job fetching and state updates

### Frontend
- React + Vite

### DevOps / Runtime
- Docker
- Docker Compose

---

# Features Implemented

## Core Scheduler Features
- Create **immediate jobs**
- Create **scheduled jobs**
- Persist jobs in PostgreSQL
- Worker service polls for runnable jobs
- Worker updates job status from pending to running to completed
- Worker records execution attempts in `job_executions`
- Worker registration and basic heartbeat tracking
- Queue/project/retry policy default bootstrapping on backend startup

## Queue / Project Model
- Projects
- Queues
- Retry policies
- Jobs
- Job executions
- Workers

## Dashboard
- Create job form
- Jobs listing dashboard
- Job status visibility
- Result / error visibility

---

# System Architecture

The application is composed of 4 services:

1. **Frontend**  
   React dashboard used to create and inspect jobs.

2. **Backend API**  
   FastAPI service that exposes REST endpoints for job creation and inspection, and initializes the database schema plus default seed data.

3. **Worker**  
   Background process that continuously polls the database for runnable jobs, claims them, executes them, and updates status and execution metadata.

4. **PostgreSQL**  
   Primary relational data store for jobs, projects, queues, retry policies, workers, and job execution history.

For a more detailed architecture description, see:

- `docs/ARCHITECTURE.md`
- `docs/ER_DIAGRAM.md`
- `docs/API_DOCS.md`
- `DESIGN_DECISIONS.md`

---

# Folder Structure

distributed-job-scheduler/
│   docker-compose.yml
│   README.md
│   DESIGN_DECISIONS.md
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py
│       ├── api/routes/
│       ├── core/
│       ├── db/
│       ├── models/
│       ├── schemas/
│       ├── services/
│       └── worker/
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── ER_DIAGRAM.md
│   └── API_DOCS.md
│
└── frontend/
    ├── Dockerfile
    ├── package.json
    └── src/

---

# Data model overview

The backend models currently include:

    Project: logical grouping for queues and jobs
    Queue: logical queue for jobs, supports queue-level configuration
    RetryPolicy: stores retry strategy metadata
    Job: primary unit of work
    JobExecution: per-attempt execution history
    Worker: background worker metadata and heartbeat tracking

See docs/ER_DIAGRAM.md for the full schema description.

# Job Lifecycle:

The implemented job lifecycle currently supports:

    pending → job created and waiting to be processed
    scheduled → job scheduled for future execution
    running → worker has claimed and is processing the job
    completed → job finished successfully
    failed → job failed during execution

The worker processes jobs by polling the database, selecting runnable jobs, updating their state, simulating processing, and writing results back to the job record.

# API Overview

The current backend exposes REST endpoints for:
    health check
    create job
    list jobs

API details and request/response examples are documented in:
    docs/API_DOCS.md

Swagger UI is available at:
    http://localhost:8000/docs

# Running the Project
Prerequisites
    Docker Desktop
    Docker Compose

Start the full system
From the project root:
    docker compose up --build

This starts:

    PostgreSQL database
    FastAPI backend on port 8000
    worker service
    React frontend on port 5173

# Access Points
Frontend
    http://localhost:5173
Backend API
    http://localhost:8000
Swagger Docs
    http://localhost:8000/docs

# Example Workflow
1. Create an immediate job

Use Swagger or the frontend dashboard to create a job:

{
  "name": "sample-job",
  "payload": {
    "task": "run immediately"
  }
}

Expected behavior:

    Job is created with pending status
    Worker picks it up
    Worker marks it running
    Worker completes it and stores result

2. Create a scheduled job

Example request:

{
  "name": "scheduled-job",
  "payload": {
    "task": "run later"
  },
  "scheduled_at": "2026-12-31T10:00:00Z"
}

Expected behavior:
    Job is stored with scheduling metadata
    Worker ignores it until it becomes runnable

# Current Scope vs Future Work
This project focuses on building a production-inspired scheduler MVP rather than a fully complete enterprise scheduling platform.

Implemented / partially implemented
    Dockerized multi-service architecture
    relational scheduler schema
    job creation and execution flow
    worker polling and execution updates
    scheduled job metadata support
    worker registration and execution history foundation
    dashboard for job inspection and creation

# Planned / future enhancements
    full authentication and user management
    organization-level multi-tenancy
    queue pause/resume API and queue statistics endpoints
    full automatic retry backoff engine
    dead-letter queue management
    recurring cron jobs
    batch job support
    richer metrics dashboard
    stronger atomic claiming with advanced concurrency handling
    automated tests for all critical flows

# Notes on Design Philosophy

This project was designed to emphasize:
    modular backend structure
    normalized relational schema
    clear separation between API service and worker service
    explicit execution history via job_executions
    production-style service orchestration through Docker Compose

Trade-offs and design rationale are documented in:
    DESIGN_DECISIONS.md

# Author Notes

This project was implemented as an internship assignment focused on:
    backend engineering
    database design
    job lifecycle orchestration
    reliability-oriented worker architecture
    full-stack delivery under time constraints