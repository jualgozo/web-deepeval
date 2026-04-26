from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from backend.app.database import Base


class GoldenGeneration(Base):
    """Tracks a golden-set generation job from a source document."""

    __tablename__ = "golden_generations"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    source_file = Column(String, nullable=False)
    status = Column(String, default="processing")  # processing, completed, failed
    sample_count = Column(Integer, default=0)
    llm_config_id = Column(Integer, ForeignKey("llm_configs.id"), nullable=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    llm_config = relationship("LLMConfig", back_populates="golden_generations")
    dataset = relationship("Dataset", back_populates="golden_generation")

    def __repr__(self) -> str:
        return f"<GoldenGeneration(id={self.id}, status='{self.status}', sample_count={self.sample_count})>"