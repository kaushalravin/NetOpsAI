# This file represents database models if using an ODM, otherwise it documents flow helper types or mapping functions.
from typing import Dict, Any
from bson import ObjectId

def serialize_mongo_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Helper to convert MongoDB document _id to string id."""
    if not doc:
        return doc
    doc_copy = doc.copy()
    if "_id" in doc_copy:
        doc_copy["id"] = str(doc_copy["_id"])
        del doc_copy["_id"]
    return doc_copy
