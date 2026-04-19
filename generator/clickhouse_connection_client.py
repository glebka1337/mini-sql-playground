import os
import time
import logging
from clickhouse_connect import get_client
from clickhouse_connect.driver import Client

logger = logging.getLogger(__name__)

class ClickHouseConnectionManager:
    """
    A professional singleton connection manager for ClickHouse.
    Relies on environment variables and handles startup retries gracefully.
    """
    _client: Client = None

    @classmethod
    def get_client(cls, retries: int = 10, delay_secs: int = 5) -> Client:
        if cls._client is not None:
            return cls._client

        host = os.environ.get("CLICKHOUSE_HOST", "localhost")
        port = int(os.environ.get("CLICKHOUSE_PORT", "8123"))
        user = os.environ.get("CLICKHOUSE_USER", "default")
        password = os.environ.get("CLICKHOUSE_PASSWORD", "")
        # The specific database to connect to. If generating new schema DBs, 'default' is fine.
        database = os.environ.get("CLICKHOUSE_DB", "default")

        for attempt in range(1, retries + 1):
            try:
                logger.info(f"Attempting to connect to ClickHouse at {host}:{port} (Attempt {attempt}/{retries})...")
                client = get_client(
                    host=host,
                    port=port,
                    username=user,
                    password=password,
                    database=database
                )
                
                # Check connection with a simple query
                client.command("SELECT 1")
                logger.info("Successfully connected to ClickHouse.")
                cls._client = client
                return cls._client
                
            except Exception as e:
                logger.warning(f"Connection failed: {str(e)}")
                if attempt < retries:
                    logger.info(f"Retrying in {delay_secs} seconds...")
                    time.sleep(delay_secs)
                else:
                    logger.error("Exhausted all retries connecting to ClickHouse.")
                    raise ConnectionError("Failed to connect to ClickHouse.") from e
