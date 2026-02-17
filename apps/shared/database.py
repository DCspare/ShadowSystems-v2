# /apps/shared/database.py

from motor.motor_asyncio import AsyncIOMotorClient
import asyncio
# Update imports to reference shared config and utils
from shared.config import settings
from shared.utils import get_masked_url
import pymongo
from typing import Optional

class DatabaseService:
    """
    Handles MongoDB connection and provides methods for database operations.
    Moved to /apps/shared for access by Manager, Workers, etc.
    """
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.db: Optional[pymongo.database.Database] = None
        self._is_connected: bool = False # Internal flag to track true connection status

    async def connect(self):
        """Establishes connection to MongoDB Atlas and initializes the database."""
        try:
            print(f"Connecting to MongoDB: {get_masked_url(settings.MONGO_URL)}")
            self.client = AsyncIOMotorClient(settings.MONGO_URL, serverSelectionTimeoutMS=5000)
            
            await self.client.admin.command('ismaster') 

            try:
                self.db = self.client.get_default_database()
                if self.db.name == 'admin' and "appName" not in settings.MONGO_URL and "shadow_dev" not in settings.MONGO_URL:
                    raise ValueError("No specific database named in connection string, or a generic 'admin' database was returned.")
            except Exception:
                fallback_db_name = "shadow_systems_dev"
                self.db = self.client[fallback_db_name]
                print(f"⚠️ No specific database specified in URI or a generic one was picked. Using '{fallback_db_name}' as fallback.")
            
            await self.db.command("ping")
            self._is_connected = True
            print("✅ Successfully connected to MongoDB.")

        except (pymongo.errors.ServerSelectionTimeoutError, pymongo.errors.ConnectionFailure) as e:
            print(f"🔥 MongoDB server selection/connection failed: {e}")
            self.client = None
            self.db = None
            self._is_connected = False
        except Exception as e:
            print(f"🔥 An unexpected error occurred during MongoDB connection: {e}")
            self.client = None
            self.db = None
            self._is_connected = False

    async def disconnect(self):
        """Closes the MongoDB connection."""
        if self.client:
            self.client.close()
            self._is_connected = False
            print("👋 Disconnected from MongoDB.")

    def is_connected(self) -> bool:
        """Returns the current connection status of the MongoDB client."""
        return self._is_connected and (self.client is not None)

    async def create_indexes(self):
        """
        Creates essential MongoDB indexes if they don't already exist.
        """
        if self.db is None or not self.is_connected(): 
            print("❌ Cannot create indexes: MongoDB not connected or database instance is None.")
            return

        print("🔄 Checking/Creating MongoDB indexes...")
        try:
            await self.db.library.create_index(
                [("title", "text"), ("author", "text")],
                name="unified_text_search",
                background=True
            )
            await self.db.library.create_index(
                [("short_id", 1)],
                name="short_id_unique",
                unique=True,
                background=True,
                partialFilterExpression={'short_id': {'$exists': True}}
            )
            await self.db.users.create_index(
                [("security.auth_token_secret", 1)],
                name="auth_token_secret_lookup",
                unique=True,
                sparse=True,
                background=True
            )
            await self.db.users.create_index(
                [("referral.code", 1)],
                name="referral_code_unique",
                unique=True,
                sparse=True,
                background=True
            )
            print("✅ MongoDB indexes checked/created.")
        except Exception as e:
            print(f"🔥 Error creating indexes: {e}")

# Global instance for easy import and reuse across services
db_service = DatabaseService()