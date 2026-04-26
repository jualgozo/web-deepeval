from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DatasetBase(BaseModel):
    name: str = Field(..., description="Dataset name")
    description: Optional[str] = Field(None, description="Dataset description")


class DatasetCreate(DatasetBase):
    type: str = Field(..., description="Dataset type: upload, golden, or trace")
    file_path: str = Field(..., description="Path to the dataset file on disk")


class DatasetUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None


class DatasetResponse(DatasetBase):
    id: int
    type: str
    file_path: str
    created_at: datetime

    model_config = {"from_attributes": True}