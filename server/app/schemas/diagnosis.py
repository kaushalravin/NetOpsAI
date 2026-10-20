"""
Pydantic schemas for the Agentic AI network diagnosis subsystem.
"""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, model_validator, Field


class DiagnosisRequest(BaseModel):
    flow_id: Optional[str] = None
    query: Optional[str] = None

    @model_validator(mode="after")
    def check_at_least_one(self) -> "DiagnosisRequest":
        if not self.flow_id and not self.query:
            raise ValueError("At least one of 'flow_id' or 'query' must be provided.")
        if self.flow_id is not None:
            self.flow_id = self.flow_id.strip()
            if not self.flow_id:
                self.flow_id = None
        if self.query is not None:
            self.query = self.query.strip()
            if not self.query:
                self.query = None
        if not self.flow_id and not self.query:
            raise ValueError("At least one of 'flow_id' or 'query' must be non-empty.")
        return self


class FindingItem(BaseModel):
    tool: str
    result: Any


class ExecutionStepItem(BaseModel):
    step: int
    action: str
    target: Optional[str] = None
    source: Optional[str] = None


class DiagnosisResponse(BaseModel):
    diagnosis_id: str
    status: str = "completed"  # PENDING | RUNNING | COMPLETED | FAILED
    summary: Optional[str] = None
    severity: str = "UNKNOWN"  # LOW | MEDIUM | HIGH | CRITICAL | UNKNOWN
    confidence: float = 0.0
    evidence: List[str] = Field(default_factory=list)
    tools_used: List[str] = Field(default_factory=list)
    findings: List[FindingItem] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    execution_steps: List[ExecutionStepItem] = Field(default_factory=list)
    created_at: Optional[str] = None
    flow_id: Optional[str] = None
    query: Optional[str] = None
    error: Optional[str] = None


class DiagnosisListResponse(BaseModel):
    diagnoses: List[DiagnosisResponse]
    total: int
