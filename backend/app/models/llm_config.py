from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from backend.app.database import Base


class LLMConfig(Base):
    """Stores configuration for an LLM provider/model."""

    __tablename__ = "llm_configs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    provider = Column(String, nullable=False)  # openai, anthropic, ollama, gemini
    model_name = Column(String, nullable=False)  # e.g. gpt-4o, claude-3-opus
    api_key = Column(String, nullable=True)  # nullable for local providers like ollama
    base_url = Column(String, nullable=True)  # nullable, for proxy or ollama
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    runs = relationship("Run", back_populates="config", cascade="all, delete-orphan")
    golden_generations = relationship(
        "GoldenGeneration", back_populates="llm_config", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<LLMConfig(id={self.id}, provider='{self.provider}', model_name='{self.model_name}')>"