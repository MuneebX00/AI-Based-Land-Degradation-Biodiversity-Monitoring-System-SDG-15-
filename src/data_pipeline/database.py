"""PostgreSQL / SQLite database connection and queries."""

import logging
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
SQLITE_PATH = PROJECT_ROOT / "data" / "land_monitoring.db"


class DatabaseManager:
    """
    Manage database connections for PostgreSQL with SQLite fallback.

    Provides CRUD operations for land_records, climate_records,
    predictions, and recommendations tables.
    """

    def __init__(self):
        """Initialize database manager from environment variables."""
        self.host = os.getenv("DB_HOST", "localhost")
        self.port = int(os.getenv("DB_PORT", "5432"))
        self.dbname = os.getenv("DB_NAME", "land_monitoring_db")
        self.user = os.getenv("DB_USER", "land_user")
        self.password = os.getenv("DB_PASSWORD", "land_password")
        self._use_sqlite = False

    def _get_pg_connection(self):
        """Attempt PostgreSQL connection."""
        import psycopg2
        return psycopg2.connect(
            host=self.host,
            port=self.port,
            dbname=self.dbname,
            user=self.user,
            password=self.password,
        )

    @contextmanager
    def connect(self):
        """
        Context manager for database connections.

        Yields:
            Connection object (psycopg2 or sqlite3).
        """
        conn = None
        try:
            conn = self._get_pg_connection()
            yield conn
            conn.commit()
        except Exception as exc:
            logger.warning("PostgreSQL unavailable (%s), using SQLite", exc)
            self._use_sqlite = True
            conn = sqlite3.connect(SQLITE_PATH)
            conn.row_factory = sqlite3.Row
            yield conn
            conn.commit()
        finally:
            if conn:
                conn.close()

    def insert_land_records(self, df: pd.DataFrame) -> int:
        """
        Insert land records from DataFrame.

        Args:
            df: DataFrame with land record columns.

        Returns:
            int: Number of rows inserted.
        """
        count = 0
        with self.connect() as conn:
            cursor = conn.cursor()
            for _, row in df.iterrows():
                cursor.execute(
                    """
                    INSERT INTO land_records
                    (latitude, longitude, district, ndvi_value, land_status, risk_score)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """ if not self._use_sqlite else """
                    INSERT INTO land_records
                    (latitude, longitude, district, ndvi_value, land_status, risk_score)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        row["latitude"], row["longitude"], row.get("district"),
                        row.get("ndvi_value"), row.get("land_status"), row.get("risk_score"),
                    ),
                )
                count += 1
        logger.info("Inserted %d land records", count)
        return count

    def get_land_records(
        self,
        district: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 1000,
    ) -> pd.DataFrame:
        """
        Query land records with optional filters.

        Args:
            district: Filter by district name.
            status: Filter by land status.
            limit: Maximum rows to return.

        Returns:
            pd.DataFrame: Land records.
        """
        query = "SELECT * FROM land_records WHERE 1=1"
        params: List[Any] = []

        if district:
            query += " AND district = %s" if not self._use_sqlite else " AND district = ?"
            params.append(district)
        if status:
            query += " AND land_status = %s" if not self._use_sqlite else " AND land_status = ?"
            params.append(status)

        query += f" LIMIT {limit}"

        with self.connect() as conn:
            return pd.read_sql_query(query, conn, params=params or None)

    def get_climate_records(self, district: str, limit: int = 100) -> pd.DataFrame:
        """
        Query climate records for a district.

        Args:
            district: District name.
            limit: Maximum rows.

        Returns:
            pd.DataFrame: Climate records.
        """
        placeholder = "%s" if not self._use_sqlite else "?"
        query = f"SELECT * FROM climate_records WHERE district = {placeholder} ORDER BY recorded_at DESC LIMIT {limit}"

        with self.connect() as conn:
            return pd.read_sql_query(query, conn, params=[district])
