from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.base import Base
from app.db.base_class import *  # noqa
from app.db.session import engine, SessionLocal

from app.api.routes.health import router as health_router
from app.api.routes.jobs import router as jobs_router
from app.services.bootstrap import bootstrap_defaults

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Distributed Job Scheduler")


@app.on_event("startup")
def startup_seed_defaults():
    db = SessionLocal()
    try:
        bootstrap_defaults(db)
    finally:
        db.close()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(jobs_router)