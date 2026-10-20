import logging
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from app.core.config import settings

logger = logging.getLogger(__name__)

class MongoDB:
    def __init__(self):
        self.client = None
        self.db = None
        self.logs_collection = None
        self.diagnosis_collection = None

    def connect(self):
        try:
            logger.info(f"Connecting to MongoDB at {settings.MONGODB_URI}")
            self.client = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000)
            # Force a connection check
            self.client.admin.command('ping')
            self.db = self.client[settings.MONGODB_DATABASE]
            self.logs_collection = self.db[settings.MONGODB_COLLECTION]
            self.diagnosis_collection = self.db[settings.MONGODB_DIAGNOSIS_COLLECTION]
            logger.info("Connected to MongoDB successfully.")
            self.create_indexes()
        except ConnectionFailure as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise e

    def create_indexes(self):
        if self.logs_collection is not None:
            try:
                # Create standard indexes on logs
                self.logs_collection.create_index("timestamp")
                self.logs_collection.create_index("source_ip")
                self.logs_collection.create_index("destination_ip")
                self.logs_collection.create_index("protocol")
                logger.info("MongoDB logs indexes created successfully.")
            except Exception as e:
                logger.error(f"Failed to create logs indexes: {e}")

        if self.diagnosis_collection is not None:
            try:
                # Create standard indexes on diagnosis_results
                self.diagnosis_collection.create_index("diagnosis_id", unique=True)
                self.diagnosis_collection.create_index("created_at")
                logger.info("MongoDB diagnosis indexes created successfully.")
            except Exception as e:
                logger.error(f"Failed to create diagnosis indexes: {e}")

    def close(self):
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed.")

db_client = MongoDB()
