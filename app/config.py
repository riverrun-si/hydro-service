import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://hydro_user:dev_password@localhost:5432/hydro_db",
)

GAUGE_IDS = set(os.getenv("GAUGE_IDS", "8060,8080,3420,3660,6020,4820").split(","))

POLL_INTERVAL_SECONDS = int(os.getenv("POLL_INTERVAL_SECONDS", "1800"))

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://riverrun:dev_password@localhost:5672/%2F")

