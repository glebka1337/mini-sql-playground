# generator/datasets/base.py
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from clickhouse_connect.driver import Client
from faker import Faker

class BaseDatasetGenerator(ABC):

    def __init__(self, client: Client, database_name: str):
        self.client = client
        self.db = database_name
        self.fake = Faker(['uk_UA', 'en_US'])
        self._ensure_database()
    
    def _ensure_database(self):
        self.client.command(f"CREATE DATABASE IF NOT EXISTS {self.db}")
    
    @abstractmethod
    def get_tables_schema(self) -> Dict[str, str]:
        pass
    
    def create_tables_if_not_exists(self):
        for table_name, ddl in self.get_tables_schema().items():
            self.client.command(f"CREATE TABLE IF NOT EXISTS {self.db}.{table_name} {ddl}")
    
    def check_data_exists(self) -> bool:
        tables = list(self.get_tables_schema().keys())
        if not tables:
            return False

        result = self.client.query(f"SELECT count() FROM {self.db}.{tables[0]}")
        return result.result_rows[0][0] > 0
    
    @abstractmethod
    def generate_insert_data(self, force: bool = False):
        pass
    
    def cleanup(self):
        for table in self.get_tables_schema().keys():
            self.client.command(f"DROP TABLE IF EXISTS {self.db}.{table} SYNC")