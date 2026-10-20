"""
Diagnosis Repository — handles MongoDB persistence for Agentic AI diagnosis results.
Stores structured diagnosis reports in 'diagnosis_results' collection.
"""
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime
from bson import ObjectId
from app.database.mongodb import db_client

logger = logging.getLogger(__name__)


def serialize_doc(doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not doc:
        return None
    res = dict(doc)
    if "_id" in res:
        res["id"] = str(res["_id"])
        del res["_id"]
    return res


class DiagnosisRepository:
    @property
    def collection(self):
        return db_client.diagnosis_collection

    def create(self, diagnosis_data: Dict[str, Any]) -> str:
        """Create initial diagnosis record."""
        if self.collection is None:
            logger.warning("MongoDB diagnosis collection not connected. Skipping persist.")
            return diagnosis_data.get("diagnosis_id", "")

        if "created_at" not in diagnosis_data:
            diagnosis_data["created_at"] = datetime.utcnow().isoformat() + "Z"

        try:
            self.collection.insert_one(diagnosis_data)
        except Exception as e:
            logger.warning(f"Could not insert diagnosis record: {e}")
        return diagnosis_data["diagnosis_id"]

    def update(self, diagnosis_id: str, update_data: Dict[str, Any]) -> bool:
        """Update existing diagnosis record by diagnosis_id."""
        if self.collection is None:
            return False

        update_data["updated_at"] = datetime.utcnow().isoformat() + "Z"
        try:
            res = self.collection.update_one(
                {"diagnosis_id": diagnosis_id},
                {"$set": update_data}
            )
            count = getattr(res, "modified_count", 1)
            return bool(count > 0)
        except Exception as e:
            logger.warning(f"Could not update diagnosis record {diagnosis_id}: {e}")
            return False

    def get_by_id(self, diagnosis_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve diagnosis by diagnosis_id."""
        if self.collection is None:
            return None
        try:
            doc = self.collection.find_one({"diagnosis_id": diagnosis_id})
            return serialize_doc(doc)
        except Exception as e:
            logger.error(f"Error fetching diagnosis {diagnosis_id}: {e}")
            return None

    def get_recent(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Retrieve recent diagnoses sorted by creation time descending."""
        if self.collection is None:
            return []
        try:
            cursor = self.collection.find().sort("created_at", -1).limit(limit)
            return [serialize_doc(doc) for doc in cursor if doc]
        except Exception as e:
            logger.error(f"Error fetching recent diagnoses: {e}")
            return []


diagnosis_repository = DiagnosisRepository()
