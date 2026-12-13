from datetime import datetime

from pydantic import BaseModel, ConfigDict


class GaugeOut(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "8060",
                "river": "Soča",
                "station": "Log Čezsoški",
                "lat": 46.33,
                "lon": 13.59,
            }
        },
    )

    id: str
    river: str
    station: str
    lat: float | None
    lon: float | None


class ReadingOut(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "gauge_id": "8060",
                "measured_at": "2026-12-13T10:00:00+01:00",
                "level_cm": 70.0,
                "discharge": 8.31,
                "water_temp": 5.2,
            }
        },
    )

    gauge_id: str
    measured_at: datetime
    level_cm: float | None
    discharge: float | None
    water_temp: float | None