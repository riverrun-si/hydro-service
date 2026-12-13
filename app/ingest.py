from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.arso import fetch_readings
from app.config import GAUGE_IDS
from app.db import engine
from app.models import Gauge, Reading


def ingest() -> int:
    """Fetch ARSO data and store it. Returns the number of NEW readings."""
    readings = [r for r in fetch_readings() if r.gauge_id in GAUGE_IDS]
    new = 0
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
            if inserted_id is not None:
                new += 1
        session.commit()
    return new


if __name__ == "__main__":
    print(f"{ingest()} new readings stored")