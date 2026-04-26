from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime


class RunBase(BaseModel):
    dataset_id: int = Field(..., description="ID of the dataset to evaluate")
    config_id: int = Field(..., description="ID of the LLM config to use")
    metrics_used: list[str] = Field(
        default_factory=list,
        description="List of DeepEval metric names to run",
    )


class RunCreate(RunBase):
    pass


class RunUpdate(BaseModel):
    status: Optional[str] = None
    overall_score: Optional[float] = None
    metrics_used: Optional[list[str]] = None
    detailed_results: Optional[Any] = None
    error_log: Optional[str] = None
    completed_at: Optional[datetime] = None


class RunResponse(RunBase):
    id: int
    status: str
    overall_score: Optional[float] = None
    metrics_used: Optional[list[str]] = None
    detailed_results: Optional[Any] = None
    error_log: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}