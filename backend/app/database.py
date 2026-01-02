import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()


class Database:
    _instance = None
    _client: Client = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            url = os.getenv("SUPABASE_URL")
            key = os.getenv("SUPABASE_SERVICE_KEY")
            if not url or not key:
                raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
            cls._client = create_client(url, key)
        return cls._instance

    @property
    def client(self) -> Client:
        return self._client


def get_db() -> Client:
    """Get Supabase client instance"""
    return Database().client
