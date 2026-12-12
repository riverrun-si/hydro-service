from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo
import xml.etree.ElementTree as ET

import requests

ARSO_URL = "http://www.arso.gov.si/xml/vode/hidro_podatki_zadnji.xml"
TZ = ZoneInfo("Europe/Ljubljana")

@dataclass
class ArsoReading:
    gauge_id: str
    river: str
    station: str
    lat: float | None
    lon: float | None
    measured_at: datetime
    level_cm: float | None
    discharge: float | None
    water_temp: float | None

def _num(el, tag):
    child = el.find(tag)
    if child is None or not (child.text or "").strip():
        return None
    try:
        return float(child.text.strip())
    except ValueError:
        return None

def fetch_readings(url: str = ARSO_URL) -> list[ArsoReading]:
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    root = ET.fromstring(resp.content)
    out = []
    for p in root.findall("postaja"):
        gauge_id = p.get("sifra")
        if not gauge_id:
            continue
        ts = (p.findtext("datum_cet") or p.findtext("datum") or "").strip()
        if not ts:
            continue
        lon, lat = p.get("wgs84_dolzina"), p.get("wgs84_sirina")
        out.append(ArsoReading(
            gauge_id=gauge_id,
            river=(p.findtext("reka") or "").strip(),
            station=(p.findtext("merilno_mesto") or "").strip(),
            lat=float(lat) if lat else None,
            lon=float(lon) if lon else None,
            measured_at=datetime.strptime(ts, "%Y-%m-%d %H:%M").replace(tzinfo=TZ),
            level_cm=_num(p, "vodostaj"),
            discharge=_num(p, "pretok"),
            water_temp=_num(p, "temp_vode"),
        ))
    return out

if __name__ == "__main__":
    readings = fetch_readings()
    print(len(readings), "stations")
    for r in readings:
        if r.river in {"Soča", "Sava", "Kolpa", "Savinja"}:
            print(r.gauge_id, r.river, r.station, r.level_cm, r.discharge)