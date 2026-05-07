"""
Database connection and configuration for MongoDB.
"""

import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "debugging_partner")


class Database:
    """Singleton database connection manager."""

    client: AsyncIOMotorClient = None
    db = None

    @classmethod
    async def connect(cls):
        """Create database connection."""
        cls.client = AsyncIOMotorClient(MONGODB_URI)
        cls.db = cls.client[DATABASE_NAME]
        # Verify connection
        try:
            await cls.client.admin.command("ping")
            print(f"[OK] Connected to MongoDB: {DATABASE_NAME}")
        except Exception as e:
            print(f"[ERROR] Failed to connect to MongoDB: {e}")
            raise

    @classmethod
    async def disconnect(cls):
        """Close database connection."""
        if cls.client:
            cls.client.close()
            print("[INFO] Disconnected from MongoDB")

    @classmethod
    def get_collection(cls, name: str):
        """Get a collection from the database."""
        return cls.db[name]
