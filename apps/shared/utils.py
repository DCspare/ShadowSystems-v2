# /apps/shared/utils.py
import re
import os

def get_masked_url(url: str) -> str:
    """
    Masks the password in a connection URL for safe logging.
    e.g., 'mongodb://user:pass@host/db' -> 'mongodb://user:***@host/db'
    """
    if not url:
        return ""
    # Regex to find common credential patterns in URLs, e.g., user:password@
    return re.sub(r":([^/]+?)@", ":***@", url, 1)

# You can add other universally useful utility functions here in the future