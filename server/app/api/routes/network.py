import logging
import psutil
from fastapi import APIRouter, HTTPException, status
from app.schemas.network import InterfaceResponse, InterfaceItem, MonitoringStatusResponse, StartMonitoringRequest
from app.services.monitoring_service import monitoring_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/network", tags=["Network"])

@router.get("/interfaces", response_model=InterfaceResponse)
def get_interfaces():
    try:
        interfaces = []
        addrs = psutil.net_if_addrs()
        for name in addrs.keys():
            interfaces.append(InterfaceItem(name=name, description=f"Interface {name}"))
        
        # If no interfaces are found (e.g. environment issue), provide a fallback
        if not interfaces:
            interfaces.append(InterfaceItem(name="loopback", description="Loopback Interface"))
            
        return InterfaceResponse(interfaces=interfaces)
    except Exception as e:
        logger.error(f"Error retrieving interfaces: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not retrieve network interfaces"
        )

@router.get("/status", response_model=MonitoringStatusResponse)
def get_status():
    return MonitoringStatusResponse(**monitoring_service.get_status())

@router.post("/start")
def start_monitoring(req: StartMonitoringRequest):
    try:
        # Check if the interface exists
        addrs = psutil.net_if_addrs()
        if req.interface not in addrs and req.interface != "loopback":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Interface '{req.interface}' not found on host"
            )

        res = monitoring_service.start_monitoring(req.interface)
        return res
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting monitoring: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start monitoring"
        )

@router.post("/stop")
def stop_monitoring():
    try:
        res = monitoring_service.stop_monitoring()
        return res
    except Exception as e:
        logger.error(f"Error stopping monitoring: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to stop monitoring"
        )
