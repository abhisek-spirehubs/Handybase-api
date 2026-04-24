"""
Accounts app configuration.
Initializes MongoDB connection in ready() hook.
"""

import os
import logging
from django.apps import AppConfig

logger = logging.getLogger(__name__)


class AccountsConfig(AppConfig):
    """Configuration for the accounts app."""
    
    name = "handybase.apps.accounts"
    verbose_name = "Accounts"

    def ready(self):
        """Initialize MongoDB connection when app is ready."""
        from handybase.core.database import connect_mongodb
        
        try:
            connect_mongodb()
        except RuntimeError as exc:
            logger.error(f"MongoDB connection failed: {exc}")
            raise
