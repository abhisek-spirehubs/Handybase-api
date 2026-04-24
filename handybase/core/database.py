"""
MongoDB connection using MongoEngine.
Initialize in apps.py ready() hook.
"""

import os
import logging
import mongoengine

logger = logging.getLogger(__name__)


def connect_mongodb():
    """
    Connect to MongoDB using MongoEngine.
    Call this in your AppConfig.ready() method.
    """
    uri = os.environ.get("MONGO_URI", "")
    db_name = os.environ.get("DATABASE_NAME", "handybase-django")
    
    if not uri:
        raise RuntimeError(
            "MONGO_URI is not set in your .env file. "
            "Set it with: MONGO_URI=mongodb+srv://user:pass@host/dbname"
        )
    
    mongoengine.connect(db=db_name, host=uri)
    logger.info("✓ MongoDB connected — db: %s", db_name)
