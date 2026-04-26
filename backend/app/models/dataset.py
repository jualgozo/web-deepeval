from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from backend.app.database import Base


class Dataset(Base):
    """Stores information about an uploaded or generated dataset."""

    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    type = Column(String, nullable=False)  # upload, golden, trace
    file_path = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    runs = relationship("Run", back_populates="dataset", cascade="all, delete-orphan")
    golden_generation = relationship(
        "GoldenGeneration", back_populates="dataset", uselist=False, cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Dataset(id={self.id}, name='{self.name}', type='{self.type}')>"