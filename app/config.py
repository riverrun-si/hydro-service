import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://hydro_user:dev_password@localhost:5432/hydro_db",
)