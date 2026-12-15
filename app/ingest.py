import logging

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.arso import fetch_readings
from app.config import GAUGE_IDS
from app.db import engine
from app.events import publish_event
from app.models import Gauge, Reading

log = logging.getLogger("uvicorn.error")


def ingest() -> int:
    """Fetch ARSO data, store it, and publish an event per NEW reading."""
    readings = [r for r in fetch_readings() if r.gauge_id in GAUGE_IDS]
    events = []
    with Session(engine) as session:
        for r in readings:
            session.execute(
                insert(Gauge)
                .values(id=r.gauge_id, river=r.river, station=r.station, lat=r.lat, lon=r.lon)
                .on_conflict_do_nothing(index_elements=["id"])
            )
            inserted_id = session.execute(
                insert(Reading)
                .values(
                    gauge_id=r.gauge_id,
                    measured_at=r.measured_at,
                    level_cm=r.level_cm,
                    discharge=r.discharge,
                    water_temp=r.water_temp,
                )
                .on_conflict_do_nothing(index_elements=["gauge_id", "measured_at"])
                .returning(Reading.id)
            ).scalar_one_or_none()
            if inserted_id is None:
                continue  # duplicate, no event

            previous = session.scalars(
                select(Reading)
                .where(Reading.gauge_id == r.gauge_id, Reading.measured_at < r.measured_at)
                .order_by(Reading.measured_at.desc())
                .limit(1)
            ).first()
            events.append({
                "gauge_id": r.gauge_id,
                "measured_at": r.measured_at.isoformat(),
                "level_cm": r.level_cm,
                "discharge": r.discharge,
                "water_temp": r.water_temp,
                "previous_level_cm": previous.level_cm if previous else None,
                "previous_measured_at": previous.measured_at.isoformat() if previous else None,
            })
        session.commit()

    for event in events:
        try:
            publish_event("waterlevel.updated", event)
        except Exception:
            log.exception("Could not publish event for gauge %s", event["gauge_id"])
    return len(events)


if __name__ == "__main__":
    print(f"{ingest()} new readings stored")