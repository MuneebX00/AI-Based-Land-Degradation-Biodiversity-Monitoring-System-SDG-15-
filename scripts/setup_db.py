"""Initialize PostgreSQL database schema for land monitoring system."""

import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

SCHEMA_SQL = """
-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- Land status records
CREATE TABLE IF NOT EXISTS land_records (
    id SERIAL PRIMARY KEY,
    latitude FLOAT NOT NULL,
    longitude FLOAT NOT NULL,
    district VARCHAR(100),
    ndvi_value FLOAT,
    land_status VARCHAR(20),
    risk_score FLOAT,
    recorded_at TIMESTAMP DEFAULT NOW()
);

-- Climate data
CREATE TABLE IF NOT EXISTS climate_records (
    id SERIAL PRIMARY KEY,
    latitude FLOAT,
    longitude FLOAT,
    district VARCHAR(100),
    temperature FLOAT,
    rainfall FLOAT,
    humidity FLOAT,
    recorded_at TIMESTAMP DEFAULT NOW()
);

-- Model predictions
CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    latitude FLOAT,
    longitude FLOAT,
    predicted_status VARCHAR(20),
    confidence FLOAT,
    forecast_date DATE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Recommendations log
CREATE TABLE IF NOT EXISTS recommendations (
    id SERIAL PRIMARY KEY,
    land_record_id INT REFERENCES land_records(id),
    action_type VARCHAR(100),
    priority VARCHAR(20),
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_land_records_district ON land_records(district);
CREATE INDEX IF NOT EXISTS idx_land_records_status ON land_records(land_status);
CREATE INDEX IF NOT EXISTS idx_climate_records_district ON climate_records(district);
CREATE INDEX IF NOT EXISTS idx_predictions_coords ON predictions(latitude, longitude);
"""


def get_connection_params() -> dict:
    """
    Build database connection parameters from environment variables.

    Returns:
        dict: Connection parameters for psycopg2.
    """
    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "5432")),
        "dbname": os.getenv("DB_NAME", "land_monitoring_db"),
        "user": os.getenv("DB_USER", "land_user"),
        "password": os.getenv("DB_PASSWORD", "land_password"),
    }


def setup_postgresql() -> bool:
    """
    Create database schema in PostgreSQL.

    Returns:
        bool: True if schema was created successfully.
    """
    try:
        import psycopg2

        params = get_connection_params()
        logger.info("Connecting to PostgreSQL at %s:%s", params["host"], params["port"])
        conn = psycopg2.connect(**params)
        conn.autocommit = True
        cursor = conn.cursor()
        cursor.execute(SCHEMA_SQL)
        cursor.close()
        conn.close()
        logger.info("PostgreSQL schema initialized successfully.")
        return True
    except Exception as exc:
        logger.warning("PostgreSQL setup failed: %s", exc)
        return False


def setup_sqlite_fallback() -> bool:
    """
    Create SQLite fallback database with equivalent schema.

    Returns:
        bool: True if SQLite database was created successfully.
    """
    try:
        import sqlite3

        db_path = PROJECT_ROOT / "data" / "land_monitoring.db"
        db_path.parent.mkdir(parents=True, exist_ok=True)
        logger.info("Creating SQLite fallback at %s", db_path)

        sqlite_schema = """
        CREATE TABLE IF NOT EXISTS land_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            district TEXT,
            ndvi_value REAL,
            land_status TEXT,
            risk_score REAL,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS climate_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            latitude REAL,
            longitude REAL,
            district TEXT,
            temperature REAL,
            rainfall REAL,
            humidity REAL,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            latitude REAL,
            longitude REAL,
            predicted_status TEXT,
            confidence REAL,
            forecast_date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            land_record_id INTEGER,
            action_type TEXT,
            priority TEXT,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (land_record_id) REFERENCES land_records(id)
        );
        """

        conn = sqlite3.connect(db_path)
        conn.executescript(sqlite_schema)
        conn.commit()
        conn.close()
        logger.info("SQLite fallback database initialized successfully.")
        return True
    except Exception as exc:
        logger.error("SQLite setup failed: %s", exc)
        return False


def main() -> None:
    """Run database initialization with PostgreSQL primary and SQLite fallback."""
    logger.info("Starting database setup...")
    if not setup_postgresql():
        logger.info("Falling back to SQLite...")
        if not setup_sqlite_fallback():
            logger.error("Database setup failed completely.")
            sys.exit(1)
    logger.info("Database setup complete.")


if __name__ == "__main__":
    main()
