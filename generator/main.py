import logging
from generator.clickhouse_connection_client import ClickHouseConnectionManager
from generator.datasets import D2WinDataset, AnimeEcomDataset

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    logger.info("Initializing Data Generation Process...")
    
    # 1. Connect
    # Connection manager will block/retry until CH is up.
    client = ClickHouseConnectionManager.get_client()
    
    # Safe fallback if database property isn't cleanly accessible depending on clickhouse_connect version
    db_name = getattr(client, 'database', "default")
    if not db_name:
        db_name = "default"
    
    # 2. Run D2Win Generation
    logger.info("Starting D2Win Dataset Setup.")
    d2win = D2WinDataset(client, database_name=db_name)
    d2win.create_tables_if_not_exists()
    d2win.generate_insert_data(force=False)
    
    # 3. Run Anime Ecom Generation
    logger.info("Starting Anime Ecom Dataset Setup.")
    anime = AnimeEcomDataset(client, database_name=db_name)
    anime.create_tables_if_not_exists()
    anime.generate_insert_data(force=False)
    
    logger.info("Awesome! Data Generation Process Complete.")

if __name__ == "__main__":
    main()
