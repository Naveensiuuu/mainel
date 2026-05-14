"""
AgriConnect — Advisory Model
AI-generated farm advisory, pending human agronomist review (HITL).
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Text, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class Advisory(Base):
    __tablename__ = "advisories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    farm_id = Column(UUID(as_uuid=True), ForeignKey("farms.id", ondelete="CASCADE"), nullable=False, index=True)
    alert_id = Column(UUID(as_uuid=True), ForeignKey("alerts.id", ondelete="SET NULL"), nullable=True)

    # AI-generated content
    title = Column(String(200), nullable=False)
    summary = Column(Text, nullable=False)
    summary_kannada = Column(Text)           # Kannada translation
    summary_telugu = Column(Text)            # Telugu translation
    actions = Column(Text, nullable=False)   # JSON array of action steps
    pesticide_recommendation = Column(Text)  # JSON with organic + chemical options
    urgency_level = Column(String(20), nullable=False, default="medium")  # low/medium/high/critical

    # Whatsapp-ready message
    whatsapp_message_en = Column(Text)
    whatsapp_message_kn = Column(Text)       # Kannada WhatsApp message

    # HITL review fields
    review_status = Column(String(20), nullable=False, default="pending", index=True)
    # pending / approved / rejected / edited_approved
    reviewed_by = Column(String(100))        # Agronomist name
    reviewed_at = Column(DateTime, nullable=True)
    agronomist_notes = Column(Text)
    edited_content = Column(Text)            # If agronomist edits, store modified version

    # Delivery tracking
    delivered_to_farmer = Column(Boolean, default=False)
    delivered_at = Column(DateTime, nullable=True)
    farmer_acknowledged = Column(Boolean, default=False)

    # Accuracy tracking (post-outcome)
    outcome_correct = Column(Boolean, nullable=True)   # Did the predicted disease occur?
    outcome_notes = Column(Text)

    # Metadata
    model_version = Column(String(20), default="v1.0")
    generation_time_ms = Column(Integer)     # How long LLM took
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    farm = relationship("Farm", back_populates="advisories")
    alert = relationship("Alert", back_populates="advisory")

    def to_dict(self) -> dict:
        import json
        actions = []
        try:
            actions = json.loads(self.actions) if self.actions else []
        except Exception:
            actions = [self.actions] if self.actions else []

        pesticide = {}
        try:
            pesticide = json.loads(self.pesticide_recommendation) if self.pesticide_recommendation else {}
        except Exception:
            pass

        return {
            "id": str(self.id),
            "farm_id": str(self.farm_id),
            "alert_id": str(self.alert_id) if self.alert_id else None,
            "title": self.title,
            "summary": self.summary,
            "summary_kannada": self.summary_kannada,
            "summary_telugu": self.summary_telugu,
            "actions": actions,
            "pesticide_recommendation": pesticide,
            "urgency_level": self.urgency_level,
            "whatsapp_message_en": self.whatsapp_message_en,
            "whatsapp_message_kn": self.whatsapp_message_kn,
            "review_status": self.review_status,
            "reviewed_by": self.reviewed_by,
            "reviewed_at": self.reviewed_at.isoformat() if self.reviewed_at else None,
            "agronomist_notes": self.agronomist_notes,
            "edited_content": self.edited_content,
            "delivered_to_farmer": self.delivered_to_farmer,
            "farmer_acknowledged": self.farmer_acknowledged,
            "model_version": self.model_version,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
