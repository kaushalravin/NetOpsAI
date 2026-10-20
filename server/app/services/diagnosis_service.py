"""
Diagnosis Service — orchestrates agentic network diagnosis sessions.
Manages LangGraph execution, iteration limits, error handling,
and MongoDB persistence into diagnosis_results.
"""
import uuid
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime

from app.core.config import settings
from app.agent.graph import diagnosis_graph
from app.schemas.diagnosis import DiagnosisRequest, DiagnosisResponse
from app.database.repositories.diagnosis_repository import diagnosis_repository
from app.database.repositories.flow_repository import flow_repository

logger = logging.getLogger(__name__)


class DiagnosisService:
    def run_diagnosis(self, request: DiagnosisRequest) -> DiagnosisResponse:
        """
        Run an on-demand Agentic AI diagnosis session synchronously.
        Enforces maximum steps and timeout, saves report to MongoDB.
        """
        diagnosis_id = f"diag_{uuid.uuid4().hex[:12]}"
        logger.info(f"Starting diagnosis session {diagnosis_id} (flow_id={request.flow_id}, query={request.query})")

        # Initial state
        initial_state = {
            "diagnosis_id": diagnosis_id,
            "flow_id": request.flow_id,
            "user_query": request.query,
            "tools_used": [],
            "tool_results": [],
            "findings": [],
            "evidence": [],
            "execution_steps": [],
            "iteration_count": 0,
            "status": "RUNNING",
            "severity": "UNKNOWN",
            "confidence": 0.0,
            "recommendations": []
        }

        # Save initial record in diagnosis_results
        record = {
            "diagnosis_id": diagnosis_id,
            "flow_id": request.flow_id,
            "query": request.query,
            "created_at": datetime.utcnow().isoformat() + "Z",
            "status": "RUNNING",
            "severity": "UNKNOWN",
            "confidence": 0.0,
            "summary": "Diagnosis running...",
            "evidence": [],
            "tools_used": [],
            "findings": [],
            "recommendations": [],
            "execution_steps": []
        }
        try:
            diagnosis_repository.create(record)
        except Exception as e:
            logger.warning(f"Could not persist initial diagnosis record: {e}")

        # Execute LangGraph state graph
        try:
            final_state = diagnosis_graph.invoke(initial_state)

            # Extract structured output
            findings_data = []
            for f in final_state.get("findings", []):
                findings_data.append({"tool": "analysis", "result": f})

            for tr in final_state.get("tool_results", []):
                findings_data.append({"tool": tr.get("tool", "tool"), "result": tr.get("result")})

            exec_steps_data = []
            for st in final_state.get("execution_steps", []):
                exec_steps_data.append({
                    "step": st.get("step", 1),
                    "action": st.get("action", ""),
                    "target": st.get("target"),
                    "source": st.get("source")
                })

            resp = DiagnosisResponse(
                diagnosis_id=diagnosis_id,
                status=final_state.get("status", "COMPLETED"),
                summary=final_state.get("summary"),
                severity=final_state.get("severity", "UNKNOWN"),
                confidence=final_state.get("confidence", 0.0),
                evidence=final_state.get("evidence", []),
                tools_used=final_state.get("tools_used", []),
                findings=findings_data,
                recommendations=final_state.get("recommendations", []),
                execution_steps=exec_steps_data,
                created_at=record["created_at"],
                flow_id=request.flow_id,
                query=request.query
            )

            # Persist completed diagnosis result in MongoDB
            try:
                update_payload = resp.model_dump()
                diagnosis_repository.update(diagnosis_id, update_payload)
            except Exception as e:
                logger.error(f"Failed to update diagnosis record {diagnosis_id}: {e}")

            logger.info(f"Completed diagnosis {diagnosis_id} with severity {resp.severity} (confidence={resp.confidence})")
            return resp

        except Exception as e:
            logger.error(f"Diagnosis session {diagnosis_id} failed: {e}", exc_info=True)
            failed_resp = DiagnosisResponse(
                diagnosis_id=diagnosis_id,
                status="FAILED",
                summary=f"Diagnosis failed due to an internal error: {str(e)}",
                severity="UNKNOWN",
                confidence=0.0,
                evidence=[],
                tools_used=[],
                findings=[],
                recommendations=["Check server logs and verify target reachability."],
                execution_steps=[],
                created_at=record["created_at"],
                flow_id=request.flow_id,
                query=request.query,
                error=str(e)
            )
            try:
                diagnosis_repository.update(diagnosis_id, failed_resp.model_dump())
            except Exception:
                pass
            return failed_resp

    def get_diagnosis(self, diagnosis_id: str) -> Optional[DiagnosisResponse]:
        """Retrieve stored diagnosis by its ID."""
        doc = diagnosis_repository.get_by_id(diagnosis_id)
        if not doc:
            return None
        return DiagnosisResponse(**doc)

    def get_recent_diagnoses(self, limit: int = 20) -> List[DiagnosisResponse]:
        """Retrieve recent diagnoses list."""
        docs = diagnosis_repository.get_recent(limit=limit)
        return [DiagnosisResponse(**d) for d in docs]


diagnosis_service = DiagnosisService()
