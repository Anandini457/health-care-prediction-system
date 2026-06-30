"""
Utility helpers shared across the backend.
"""
from bson import ObjectId


def s(doc: dict) -> dict:
    """
    Sanitise a MongoDB document for JSON serialisation.
    Converts ObjectId fields to strings and removes internal Mongo keys.
    """
    if doc is None:
        return {}
    out = {}
    for k, v in doc.items():
        if isinstance(v, ObjectId):
            out[k] = str(v)
        elif isinstance(v, dict):
            out[k] = s(v)
        elif isinstance(v, list):
            out[k] = [s(i) if isinstance(i, dict) else (str(i) if isinstance(i, ObjectId) else i) for i in v]
        else:
            out[k] = v
    return out
