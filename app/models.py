from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Gauge(Base):
    __tablename__ = "gauges"

    id: Mapped[str] = mapped_column(String, primary_key=True)  # ARSO "sifra"
    river: Mapped[str] = mapped_column(String)
    station: Mapped[str] = mapped_column(String)
    lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    lon: Mapped[float | None] = mapped_column(Float, nullable=True)


class Reading(Base):
    __tablename__ = "readings"
    __table_args__ = (UniqueConstraint("gauge_id", "measured_at"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    gauge_id: Mapped[str] = mapped_column(ForeignKey("gauges.id"))
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    level_cm: Mapped[float | None] = mapped_column(Float, nullable=True)
    discharge: Mapped[float | None] = mapped_column(Float, nullable=True)
    water_temp: Mapped[float | None] = mapped_column(Float, nullable=True)