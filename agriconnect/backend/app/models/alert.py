"""
AgriConnect — Alert Model
Represents a pest/disease outbreak alert for a farm node.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    farm_id = Column(UUID(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)

    # Disease detection
    disease_name = Column(String(100), nullable=False)
    disease_name_kannada = Column(String(100))
    crop_affected = Column(String(50), nullable=False)
    confidence_score = Column(Float, nullable=False)          # CNN confidence 0–1
    risk_score = Column(Float, nullable=False, default=0.0)   # GNN propagation risk 0–1

    # Severity
    severity = Column(String(20), nullable=False, default="medium")  # low/medium/high/critical
    affected_area_acres = Column(Float, default=0.0)

    # Source of detection
    detection_source = Column(String(30), default="cnn")  # cnn / gnn / manual
    nearby_infected_count = Column(Integer, default=0)

    # Status lifecycle
    status = Column(String(20), nullable=False, default="pending")  # pending/reviewed/resolved/false_positive
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    # Extra context
    weather_context = Column(Text)   # JSON string of weather at time of alert
    notes = Column(Text)

    # Relationships
    farm = relationship("Farm", back_populates="alerts")
    advisory = relationship("Advisory", back_populates="alert", uselist=False)

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "farm_id": str(self.farm_id),
            "disease_name": self.disease_name,
            "disease_name_kannada": self.disease_name_kannada,
            "crop_affected": self.crop_affected,
            "confidence_score": self.confidence_score,
            "risk_score": self.risk_score,
            "severity": self.severity,
            "affected_area_acres": self.affected_area_acres,
            "detection_source": self.detection_source,
            "nearby_infected_count": self.nearby_infected_count,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "notes": self.notes,
        }
