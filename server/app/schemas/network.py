from pydantic import BaseModel
from typing import List, Optional

class StartMonitoringRequest(BaseModel):
    interface: str

class InterfaceItem(BaseModel):
    name: str
    description: Optional[str] = None

class InterfaceResponse(BaseModel):
    interfaces: List[InterfaceItem]

class MonitoringStatusResponse(BaseModel):
    status: str
    interface: Optional[str] = None
    started_at: Optional[str] = None
