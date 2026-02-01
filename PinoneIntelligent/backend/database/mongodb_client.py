from pymongo import MongoClient
from pymongo.database import Database
import os
import logging

logger = logging.getLogger(__name__)

class MongoDBClient:
    """MongoDB connection client"""
    
    _instance = None
    _client = None
    _db = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            self._connect()
    
    def _connect(self):
        """Establish MongoDB connection"""
        mongo_uri = os.getenv("MONGO_URI", "mongodb://admin:password123@localhost:27017/")
        db_name = os.getenv("MONGO_DB", "pinone")
        
        try:
            self._client = MongoClient(mongo_uri)
            self._db = self._client[db_name]
            # Test connection
            self._client.admin.command('ping')
            logger.info(f"Connected to MongoDB database: {db_name}")
        except Exception as e:
            logger.error(f"MongoDB connection failed: {e}")
            raise
    
    @property
    def db(self) -> Database:
        """Get database instance"""
        return self._db
    
    @property
    def documents(self):
        """Get documents collection"""
        return self._db.documents
    
    def close(self):
        """Close connection"""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
