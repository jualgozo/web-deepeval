from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class LLMConfigBase(BaseModel):
    provider: str = Field(..., description="LLM provider: openai, anthropic, ollama, or gemini")
    model_name: str = Field(..., description="Model name, e.g. gpt-4o, claude-3-opus")


class LLMConfigCreate(LLMConfigBase):
    api_key: Optional[str] = Field(None, description="API key (nullable for local providers like ollama)")
    base_url: Optional[str] = Field(None, description="Custom base URL for proxy or ollama")
    is_default: bool = False


class LLMConfigUpdate(BaseModel):
    provider: Optional[str] = None
    model_name: Optional[str] = None
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    is_default: Optional[bool] = None


class LLMConfigResponse(LLMConfigBase):
    id: int
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    is_default: bool
    created_at: datetime

    model_config = {"from_attributes": True}