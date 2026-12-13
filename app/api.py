from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import engine
from app.models import Gauge, Reading
from app.schemas import GaugeOut, ReadingOut

router = APIRouter(prefix="/api", tags=["gauges"])


def get_session():
    with Session(engine) as session:
        yield session


def _require_gauge(session: Session, gauge_id: str) -> None:
    if session.get(Gauge, gauge_id) is None:
        raise HTTPException(status_code=404, detail=f"Gauge {gauge_id} not found")


@router.get("/gauges", response_model=list[GaugeOut], summary="List all gauges")
def list_gauges(session: Session = Depends(get_session)):
    return session.scalars(select(Gauge).order_by(Gauge.river, Gauge.station)).all()


@router.get(
    "/gauges/{gauge_id}/latest",
    response_model=ReadingOut,
    summary="Latest reading of a gauge",
    responses={404: {"description": "Gauge not found, or it has no readings yet"}},
)
def latest_reading(gauge_id: str, session: Session = Depends(get_session)):
    _require_gauge(session, gauge_id)
    reading = session.scalars(
        select(Reading)
        .where(Reading.gauge_id == gauge_id)
        .order_by(Reading.measured_at.desc())
        .limit(1)
    ).first()
    if reading is None:
        raise HTTPException(status_code=404, detail="No readings for this gauge yet")
    return reading


@router.get(
    "/gauges/{gauge_id}/readings",
    response_model=list[ReadingOut],
    summary="Reading history of a gauge (for charts)",
    responses={404: {"description": "Gauge not found"}},
)
def gauge_readings(
    gauge_id: str,
    from_: datetime | None = Query(None, alias="from", description="Start time (ISO 8601)"),
    to: datetime | None = Query(None, description="End time (ISO 8601)"),
    limit: int = Query(500, ge=1, le=5000),
    session: Session = Depends(get_session),
):
    _require_gauge(session, gauge_id)
    stmt = select(Reading).where(Reading.gauge_id == gauge_id)
    if from_ is not None:
        stmt = stmt.where(Reading.measured_at >= from_)
    if to is not None:
        stmt = stmt.where(Reading.measured_at <= to)
    stmt = stmt.order_by(Reading.measured_at).limit(limit)
    return session.scalars(stmt).all()