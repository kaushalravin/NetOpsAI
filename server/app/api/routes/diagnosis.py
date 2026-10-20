"""
Diagnosis API routes — provides on-demand agentic network troubleshooting endpoints.
POST /api/diagnosis
GET /api/diagnosis/{diagnosis_id}
GET /api/diagnosis
"""
import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.diagnosis import DiagnosisRequest, DiagnosisResponse, DiagnosisListResponse
from app.services.diagnosis_service import diagnosis_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/diagnosis", tags=["Diagnosis"])


@router.post("", response_model=DiagnosisResponse, status_code=status.HTTP_200_OK)
def run_diagnosis(request: DiagnosisRequest):
    """
    Start an on-demand Agentic AI network diagnosis session.
    Accepts either flow_id or query (or both).
    """
    try:
        result = diagnosis_service.run_diagnosis(request)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error executing diagnosis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Diagnosis execution failed: {str(e)}"
        )


@router.get("/{diagnosis_id}", response_model=DiagnosisResponse)
def get_diagnosis_by_id(diagnosis_id: str):
    """Retrieve the results of a specific diagnosis session by ID."""
    try:
        result = diagnosis_service.get_diagnosis(diagnosis_id)
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Diagnosis with ID '{diagnosis_id}' not found"
            )
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching diagnosis {diagnosis_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve diagnosis report"
        )


@router.get("", response_model=DiagnosisListResponse)
def get_diagnosis_history(limit: int = Query(20, ge=1, le=100)):
    """Retrieve recent network diagnosis history."""
    try:
        diagnoses = diagnosis_service.get_recent_diagnoses(limit=limit)
        return DiagnosisListResponse(diagnoses=diagnoses, total=len(diagnoses))
    except Exception as e:
        logger.error(f"Error fetching diagnosis history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve diagnosis history"
        )
