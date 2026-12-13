import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from sqlalchemy import text

from app.config import POLL_INTERVAL_SECONDS
from app.db import engine
from app.ingest import ingest
from app.api import router

log = logging.getLogger("uvicorn.error")

async def poll_loop():
    while True:
        try:
            new = await asyncio.to_thread(ingest)
            log.info("ARSO poll finished, %s new readings", new)
        except Exception:
            log.exception("ARSO poll failed")
        await asyncio.sleep(POLL_INTERVAL_SECONDS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(poll_loop())
    yield
    task.cancel()

app = FastAPI(title="hydro-service", lifespan=lifespan)
app.include_router(router)

@app.get("/health/live")
def live():
    return {"status": "ok"}

@app.get("/health/ready")
def ready():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(status_code=503, detail="database unavailable")
    return {"status": "ready"}