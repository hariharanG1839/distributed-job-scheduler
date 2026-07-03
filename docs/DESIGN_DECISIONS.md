# Design Decisions

This document explains the key design choices, trade-offs, and implementation scope for the Distributed Job Scheduler project.

# 1. Architectural Style

The system is designed as a **multi-service scheduler platform** with clear separation of concerns:

- Frontend: user-facing dashboard for job creation and visibility
- Backend API: REST API and database bootstrap layer
- Worker: asynchronous background execution engine
- PostgreSQL: source of truth for scheduler state

This separation reflects a production-inspired scheduler architecture where job submission and job execution are decoupled.

---

# 2. Why FastAPI

FastAPI was chosen because it provides:

- simple and expressive REST API development
- automatic Swagger/OpenAPI documentation
- strong request/response validation via Pydantic
- clean async-friendly Python backend structure
- fast iteration for backend-heavy assignments

For an assignment with both API design and system architecture requirements, FastAPI provides a good balance between developer speed and production-style structure.

---

# 3. Why PostgreSQL

PostgreSQL was selected because the assignment emphasizes:

- relational schema design
- foreign keys and normalization
- execution history
- queue and worker metadata
- structured scheduler state

A relational database is well-suited for:
- jobs and their status transitions
- queue relationships
- retry policies
- job execution history
- worker tracking

PostgreSQL also supports concurrency-oriented features such as row-level locking, which is useful for atomic job claiming in more advanced scheduler implementations.

---

# 4. Core Data Model Decisions

The backend schema includes the following core entities:

- Project
- Queue
- RetryPolicy
- Job
- JobExecution
- Worker

## Why this structure
A scheduler system typically needs to separate:
- job metadata
- queue configuration
- retry behavior
- execution attempts
- worker state

Keeping these as separate tables improves clarity and makes the system easier to extend with:
- queue statistics
- DLQ handling
- recurring jobs
- multi-worker execution
- per-attempt observability

---

# 5. Why `JobExecution` is a Separate Table

The `Job` table stores the **current state of a job**, while `JobExecution` stores **attempt-level history**.

This split is important because one job can have multiple execution attempts due to:
- retries
- worker failures
- reprocessing

Storing execution history separately avoids overloading the `Job` row with attempt-level operational data.

---

# 6. Worker as a Separate Service

The worker is implemented as a separate process instead of executing jobs inside the API service.

## Benefits
- decouples request handling from background execution
- mirrors real production job processing systems
- makes it easier to scale workers independently
- avoids blocking the API server during long-running jobs
- improves architecture clarity

This also aligns with the assignment’s requirement for a distributed job execution model.

---

# 7. Polling-Based Worker Model

The worker currently uses a polling loop to check for runnable jobs.

## Why polling was chosen
- simpler to implement within assignment time constraints
- easy to reason about and debug
- sufficient to demonstrate asynchronous execution flow
- does not require introducing an external broker like RabbitMQ or Kafka

In a more advanced production implementation, this could be extended with:
- atomic claim queries using `FOR UPDATE SKIP LOCKED`
- queue-level concurrency enforcement
- event-driven execution triggers

---

# 8. Scheduled Job Design

The system supports scheduling metadata through:

- `scheduled_at`
- `available_at`

The design intention is:
- immediate jobs become runnable immediately
- scheduled jobs become runnable only once their scheduled time is reached

This keeps the scheduling logic explicit at the data model level and allows workers to decide job eligibility based on time.

---

# 9. Retry Policy Design

Retry behavior is modeled through a dedicated `RetryPolicy` entity rather than storing retry parameters directly on each job.

## Why
This allows:
- reuse of retry policies across multiple jobs
- central configuration of retry behavior
- easier extension for fixed / linear / exponential backoff
- cleaner normalization of scheduler configuration

The current project lays the schema foundation for retry strategies, with room to expand worker-side retry handling further.

---

# 10. Worker Metadata and Heartbeats

Workers are tracked through a dedicated `Worker` table containing:
- worker name
- status
- current job
- last heartbeat timestamp

This provides operational visibility and forms the basis for a worker monitoring dashboard.

A more advanced implementation could introduce a separate `WorkerHeartbeat` table for historical heartbeat tracking, but for the current scope the latest heartbeat is stored directly on the worker record.

---

# 11. Default Bootstrapping Strategy

The backend seeds a default:
- project
- queue
- retry policy

on startup.

## Why
This ensures the system is immediately usable after `docker compose up --build` without requiring manual setup through admin endpoints first.

This is a practical trade-off for an assignment setting, while still preserving a clean relational model.

---

# 12. Frontend Scope Decision

The frontend focuses on:
- creating jobs
- viewing job state
- showing scheduler activity

Rather than implementing a fully styled enterprise console, the goal was to prioritize:
- scheduler functionality
- operational visibility
- integration with the backend workflow

This reflects the assignment’s emphasis on engineering quality and system design over visual polish alone.

---

# 13. Trade-offs / Simplifications

Due to time constraints, the implementation intentionally prioritizes:
- core job lifecycle flow
- multi-service architecture
- relational data model
- execution visibility
- Dockerized reproducibility

over fully completing every possible advanced feature.

## Simplified / partially implemented areas
- authentication and organization management
- recurring cron jobs
- batch jobs
- full DLQ workflow
- advanced retry backoff execution
- rich queue analytics
- full concurrency locking strategy
- comprehensive automated test suite

These are natural next steps for evolving the project into a more complete production scheduler.

---

# 14. Future Improvements

If extended further, the next improvements would be:

1. atomic job claiming using row-level locking
2. automatic retry scheduling with backoff strategies
3. dead-letter queue storage and reprocessing tools
4. queue pause/resume APIs and live queue metrics
5. recurring cron and batch job support
6. authentication and RBAC
7. WebSocket-based live dashboard updates
8. historical worker heartbeat tracking
9. broader automated integration tests

---

# 15. Final Design Goal

The overall design goal was to produce a scheduler system that demonstrates:

- sound backend structure
- clean database modeling
- separation of concerns
- asynchronous job execution flow
- observability of job and worker state
- a realistic foundation for future production hardening