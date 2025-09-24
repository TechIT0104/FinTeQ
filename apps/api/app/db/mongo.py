import os
from typing import Optional

_mongo_client = None
_mongo_db = None

def get_mongo():
    global _mongo_client, _mongo_db
    uri = os.getenv("MONGODB_URI")
    dbname = os.getenv("MONGODB_DB", "investorpulse")
    if not uri:
        return None, None
    if _mongo_client is None:
        try:
            from pymongo import MongoClient
            _mongo_client = MongoClient(uri)
            _mongo_db = _mongo_client[dbname]
            # Basic ping to validate connection/creds
            _mongo_db.command({"ping": 1})
        except Exception as e:  # pymongo missing or unable to connect
            try:
                # Avoid crashing the app; log to console and fallback to SQLAlchemy
                import sys
                print(f"[Mongo] Disabled: {e}", file=sys.stderr)
            except Exception:
                pass
            _mongo_client = None
            _mongo_db = None
            return None, None
    return _mongo_client, _mongo_db
