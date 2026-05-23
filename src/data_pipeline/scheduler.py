"""Celery tasks for automated data downloads."""

import logging
import os
from datetime import datetime, timedelta

from celery import Celery
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

app = Celery(
    "land_monitoring",
    broker=REDIS_URL,
    backend=REDIS_URL,
)

app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Asia/Karachi",
    enable_utc=True,
    beat_schedule={
        "download-ndvi-weekly": {
            "task": "src.data_pipeline.scheduler.download_ndvi_data",
            "schedule": timedelta(days=7),
        },
        "download-climate-daily": {
            "task": "src.data_pipeline.scheduler.download_climate_data",
            "schedule": timedelta(days=1),
        },
    },
)


@app.task(name="src.data_pipeline.scheduler.download_ndvi_data")
def download_ndvi_data() -> dict:
    """
    Celery task: download latest Sentinel NDVI data for Punjab.

    Returns:
        dict: Task result with record count.
    """
    from src.data_pipeline.sentinel_client import SentinelClient

    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    client = SentinelClient()
    df = client.fetch_ndvi(start_date, end_date)
    logger.info("NDVI download task complete: %d records", len(df))
    return {"status": "success", "records": len(df), "period": f"{start_date} to {end_date}"}


@app.task(name="src.data_pipeline.scheduler.download_climate_data")
def download_climate_data() -> dict:
    """
    Celery task: download climate data for all Punjab cities.

    Returns:
        dict: Task result with record count.
    """
    from src.data_pipeline.climate_client import ClimateClient

    client = ClimateClient()
    df = client.fetch_all_cities(days_back=7)
    logger.info("Climate download task complete: %d records", len(df))
    return {"status": "success", "records": len(df)}
