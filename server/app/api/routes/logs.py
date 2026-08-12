import logging
from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional
from app.schemas.flow import FlowListResponse, FlowResponse
from app.database.repositories.flow_repository import flow_repository

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/logs", tags=["Logs"])

@router.get("", response_model=FlowListResponse)
def get_logs(
    limit: int = Query(50),
    skip: int = Query(0),
    protocol: Optional[str] = Query(None),
    source_ip: Optional[str] = Query(None),
    destination_ip: Optional[str] = Query(None)
):
    if limit < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Limit parameter must be non-negative"
        )
    if skip < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skip parameter must be non-negative"
        )

    try:
        logs = flow_repository.get_recent(
            limit=limit,
            skip=skip,
            protocol=protocol,
            source_ip=source_ip,
            destination_ip=destination_ip
        )
        total = flow_repository.count(
            protocol=protocol,
            source_ip=source_ip,
            destination_ip=destination_ip
        )
        return FlowListResponse(logs=logs, total=total, limit=limit, skip=skip)
    except Exception as e:
        logger.error(f"Error fetching logs: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve network logs"
        )

@router.get("/{id}", response_model=FlowResponse)
def get_log_by_id(id: str):
    try:
        log = flow_repository.get_by_id(id)
        if not log:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Log with ID {id} not found"
            )
        return log
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching log by ID {id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve log details"
        )
