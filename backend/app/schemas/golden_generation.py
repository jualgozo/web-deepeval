from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class GoldenGenerationBase(BaseModel):
    source_file: str = Field(..., description="Path to the source document file")


class GoldenGenerationCreate(GoldenGenerationBase):
    llm_config_id: int = Field(..., description="ID of the LLM config to use for generation")
    dataset_id: Optional[int] = Field(None, description="ID of the resulting dataset, if already created")


class GoldenGenerationUpdate(BaseModel):
    status: Optional[str] = None
    sample_count: Optional[int] = None
    dataset_id: Optional[int] = None


class GoldenGenerationResponse(GoldenGenerationBase):
    id: int
    status: str
    sample_count: int
    llm_config_id: Optional[int] = None
    dataset_id: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}