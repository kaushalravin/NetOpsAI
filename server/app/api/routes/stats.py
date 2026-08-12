import logging
from fastapi import APIRouter, HTTPException, Query, status
from app.schemas.statistics import CurrentStatsResponse, TrafficHistoryResponse, ProtocolDistributionResponse, TopSourcesResponse
from app.database.repositories.flow_repository import flow_repository

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/stats", tags=["Statistics"])

@router.get("/current", response_model=CurrentStatsResponse)
def get_current_stats():
    try:
        stats = flow_repository.get_current_stats()
        return stats
    except Exception as e:
        logger.error(f"Error fetching current stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve current dashboard statistics"
        )

@router.get("/traffic", response_model=TrafficHistoryResponse)
def get_traffic_history(duration: str = Query("1h")):
    valid_durations = {"5m", "15m", "1h", "6h", "24h"}
    if duration not in valid_durations:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid duration. Must be one of {valid_durations}"
        )
    try:
        data = flow_repository.get_traffic_history(duration)
        return TrafficHistoryResponse(duration=duration, data=data)
    except Exception as e:
        logger.error(f"Error fetching traffic history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve traffic history"
        )

@router.get("/protocols", response_model=ProtocolDistributionResponse)
def get_protocol_distribution():
    try:
        dist = flow_repository.get_protocol_distribution()
        return dist
    except Exception as e:
        logger.error(f"Error fetching protocol distribution: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve protocol distribution"
        )

@router.get("/top-sources", response_model=TopSourcesResponse)
def get_top_sources(limit: int = Query(10)):
    if limit <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Limit parameter must be positive"
        )
    try:
        sources = flow_repository.get_top_sources(limit)
        return TopSourcesResponse(sources=sources)
    except Exception as e:
        logger.error(f"Error fetching top sources: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve top source IPs"
        )
