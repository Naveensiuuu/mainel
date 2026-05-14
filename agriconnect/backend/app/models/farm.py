"""
AgriConnect — Farm Model
Represents a smallholder farm node in the Karnataka farm network graph.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, DateTime, Enum, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class CropType(str, enum.Enum):
    TOMATO = "tomato"
    RICE = "rice"
    COTTON = "cotton"
    SUGARCANE = "sugarcane"
    RAGI = "ragi"


class HealthStatus(str, enum.Enum):
    HEALTHY = "healthy"
    AT_RISK = "at_risk"
    INFECTED = "infected"


class SoilType(str, enum.Enum):
    RED = "red"
    BLACK = "black"
    LATERITE = "laterite"


class IrrigationType(str, enum.Enum):
    RAINFED = "rainfed"
    BOREWELL = "borewell"
    CANAL = "canal"


class Farm(Base):
    __tablename__ = "farms"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    farm_id = Column(String(20), unique=True, nullable=False, index=True)

    # Farmer info
    farmer_name = Column(String(100), nullable=False)
    farmer_name_kannada = Column(String(100))
    phone = Column(String(15), nullable=False)

    # Location
    district = Column(String(50), nullable=False, index=True)
    taluk = Column(String(50), nullable=False)
    village = Column(String(100), nullable=False)
    lat = Column(Float, nullable=False)
    lon = Column(Float, nullable=False)

    # Farm details
    crop_primary = Column(String(50), nullable=False)
    crop_primary_kannada = Column(String(50))
    crop_secondary = Column(String(50))
    farm_size_acres = Column(Float, nullable=False)
    soil_type = Column(String(20), nullable=False, default="red")
    irrigation = Column(String(20), nullable=False, default="rainfed")

    # Health & monitoring
    health_status = Column(String(20), nullable=False, default="healthy", index=True)
    risk_score = Column(Float, default=0.0)  # 0.0 – 1.0
    last_inspection_date = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # FL participation
    fl_participant = Column(Boolean, default=True)
    fl_last_round = Column(Integer, default=0)

    # Relationships
    alerts = relationship("Alert", back_populates="farm", cascade="all, delete-orphan")
    advisories = relationship("Advisory", back_populates="farm", cascade="all, delete-orphan")

    def to_geojson_feature(self) -> dict:
        """Return farm as a GeoJSON Feature for Leaflet map."""
        return {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [self.lon, self.lat]
            },
            "properties": {
                "id": str(self.id),
                "farm_id": self.farm_id,
                "farmer_name": self.farmer_name,
                "farmer_name_kannada": self.farmer_name_kannada,
                "district": self.district,
                "taluk": self.taluk,
                "village": self.village,
                "crop_primary": self.crop_primary,
                "crop_primary_kannada": self.crop_primary_kannada,
                "farm_size_acres": self.farm_size_acres,
                "soil_type": self.soil_type,
                "irrigation": self.irrigation,
                "health_status": self.health_status,
                "risk_score": self.risk_score,
                "phone": self.phone,
                "last_inspection_date": self.last_inspection_date.isoformat() if self.last_inspection_date else None,
            }
        }
