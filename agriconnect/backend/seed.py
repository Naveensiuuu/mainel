"""
AgriConnect — Synthetic Data Seeder
Generates realistic Karnataka farm data for demo purposes.
Run: python seed.py (from agriconnect/backend/)
"""

import asyncio
import random
import json
import uuid
from datetime import datetime, timedelta

# ── ensure app is importable ────────────────────────────────────────────────
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.database import init_db, AsyncSessionLocal
from app.models.farm import Farm
from app.models.alert import Alert
from app.models.advisory import Advisory

# ── Tumkur / Benche Village data ────────────────────────────────
DISTRICTS = {
    "Tumkur": ["Tumkur"],
}

FARMER_NAMES = [
    ("Rajesh Kumar", "ರಾಜೇಶ್ ಕುಮಾರ್"),
    ("Suresh Gowda", "ಸುರೇಶ್ ಗೌಡ"),
    ("Manjunath Reddy", "ಮಂಜುನಾಥ ರೆಡ್ಡಿ"),
    ("Vijayalakshmi", "ವಿಜಯಲಕ್ಷ್ಮಿ"),
    ("Shankar Patil", "ಶಂಕರ ಪಾಟೀಲ"),
    ("Lakshmi Devi", "ಲಕ್ಷ್ಮಿ ದೇವಿ"),
    ("Narasimha Murthy", "ನರಸಿಂಹ ಮೂರ್ತಿ"),
    ("Savitha Bai", "ಸಾವಿತ್ರಿ ಬಾಯಿ"),
    ("Basavanna", "ಬಸವಣ್ಣ"),
    ("Kamala Devi", "ಕಮಲ ದೇವಿ"),
    ("Raju Naik", "ರಾಜು ನಾಯ್ಕ"),
    ("Siddappa", "ಸಿದ್ದಪ್ಪ"),
    ("Thimmaiah", "ತಿಮ್ಮಯ್ಯ"),
    ("Devamma", "ದೇವಮ್ಮ"),
    ("Hanumanthaiah", "ಹನುಮಂತಯ್ಯ"),
]

CROPS = [
    ("tomato", "ಟೊಮೇಟೊ"),
    ("rice", "ಭತ್ತ"),
    ("cotton", "ಹತ್ತಿ"),
    ("sugarcane", "ಕಬ್ಬು"),
    ("ragi", "ರಾಗಿ"),
]

DISEASES = [
    ("Tomato Late Blight", "ಟೊಮೇಟೊ ತಡ ರೋಗ", "tomato"),
    ("Tomato Early Blight", "ಟೊಮೇಟೊ ಆರಂಭಿಕ ರೋಗ", "tomato"),
    ("Rice Blast", "ಭತ್ತದ ಶಿಲೀಂಧ್ರ ರೋಗ", "rice"),
    ("Rice Brown Planthopper", "ಭತ್ತ ಕಂದು ಜಿಗಿ ಹುಳ", "rice"),
    ("Cotton Bollworm", "ಹತ್ತಿ ಕಾಯಿ ಕೊರೆಯುವ ಹುಳ", "cotton"),
    ("Sugarcane Red Rot", "ಕಬ್ಬಿನ ಕೆಂಪು ಕೊಳೆ", "sugarcane"),
    ("Ragi Blast", "ರಾಗಿ ಶಿಲೀಂಧ್ರ", "ragi"),
    ("Aphid Infestation", "ಹೇನು ಮುತ್ತಿಕೊಳ್ಳುವಿಕೆ", "tomato"),
    ("Whitefly", "ಬಿಳಿ ನೊಣ", "tomato"),
    ("Stem Borer", "ಕಾಂಡ ಕೊರೆಯುವ ಹುಳ", "rice"),
]

ADVISORIES_TEMPLATES = [
    {
        "title": "Immediate Fungicide Application Required",
        "summary": "High-confidence detection of fungal pathogen. Immediate intervention required to prevent spread to neighboring farms.",
        "summary_kannada": "ಶಿಲೀಂಧ್ರ ರೋಗಕಾರಕ ಪತ್ತೆಯಾಗಿದೆ. ನೆರೆಯ ಜಮೀನುಗಳಿಗೆ ಹರಡುವುದನ್ನು ತಡೆಗಟ್ಟಲು ತಕ್ಷಣ ಕ್ರಮ ತೆಗೆದುಕೊಳ್ಳಿ.",
        "actions": json.dumps([
            "Apply Mancozeb 75% WP at 2.5g/litre immediately",
            "Remove and destroy infected plant parts",
            "Avoid overhead irrigation for 7 days",
            "Monitor neighboring farms for symptoms"
        ]),
        "urgency_level": "critical",
    },
    {
        "title": "Preventive Pest Control Advisory",
        "summary": "Early signs of pest activity detected. Preventive measures recommended to protect yield.",
        "summary_kannada": "ಕೀಟ ಚಟುವಟಿಕೆಯ ಆರಂಭಿಕ ಚಿಹ್ನೆಗಳು ಪತ್ತೆಯಾಗಿವೆ. ಇಳುವರಿ ರಕ್ಷಿಸಲು ತಡೆಗಟ್ಟುವ ಕ್ರಮಗಳನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗಿದೆ.",
        "actions": json.dumps([
            "Install yellow sticky traps at 5 per acre",
            "Apply neem oil spray (5ml/litre) every 7 days",
            "Introduce natural predators if available",
            "Report to district agriculture officer"
        ]),
        "urgency_level": "medium",
    },
    {
        "title": "Water Management Advisory",
        "summary": "Soil moisture analysis indicates stress conditions. Adjust irrigation schedule to maintain optimal crop health.",
        "summary_kannada": "ಮಣ್ಣಿನ ತೇವಾಂಶ ವಿಶ್ಲೇಷಣೆ ಒತ್ತಡದ ಪರಿಸ್ಥಿತಿಗಳನ್ನು ಸೂಚಿಸುತ್ತದೆ.",
        "actions": json.dumps([
            "Reduce irrigation frequency by 30%",
            "Apply mulch to retain soil moisture",
            "Check for waterlogging in low-lying areas",
            "Schedule next inspection in 5 days"
        ]),
        "urgency_level": "low",
    },
    {
        "title": "High-Risk Disease Outbreak Warning",
        "summary": "GNN propagation model predicts 78% probability of outbreak spreading to 3+ neighboring farms within 48 hours.",
        "summary_kannada": "GNN ಮಾದರಿ 48 ಗಂಟೆಗಳಲ್ಲಿ 3+ ನೆರೆಯ ಜಮೀನುಗಳಿಗೆ ಹರಡುವ 78% ಸಂಭಾವ್ಯತೆ ಊಹಿಸುತ್ತದೆ.",
        "actions": json.dumps([
            "Quarantine affected area immediately",
            "Notify district agriculture extension officer",
            "Apply systemic fungicide within 6 hours",
            "Do not transport harvested produce until cleared"
        ]),
        "urgency_level": "critical",
    },
]

VILLAGES = [
    "Benche",
]


def random_karnataka_latlon(district: str) -> tuple[float, float]:
    """Tight bounding box for Benche village area in Tumkur."""
    bounds = {
        "Tumkur": (13.30, 13.38, 77.06, 77.16),
    }
    lat_min, lat_max, lon_min, lon_max = bounds.get(district, (13.30, 13.38, 77.06, 77.16))
    return (
        round(random.uniform(lat_min, lat_max), 6),
        round(random.uniform(lon_min, lon_max), 6),
    )


async def seed():
    await init_db()

    async with AsyncSessionLocal() as session:
        # Clear existing data
        await session.execute(Advisory.__table__.delete())
        await session.execute(Alert.__table__.delete())
        await session.execute(Farm.__table__.delete())
        await session.commit()

        # ── Farms ────────────────────────────────────────────────────────────
        farms = []
        farm_counter = 1
        for district, taluks in DISTRICTS.items():
            for _ in range(50):  # Simulate 50 dense farms in Benche village
                name_en, name_kn = random.choice(FARMER_NAMES)
                crop_en, crop_kn = random.choice(CROPS)
                lat, lon = random_karnataka_latlon(district)
                health = random.choices(
                    ["healthy", "at_risk", "infected"],
                    weights=[0.55, 0.30, 0.15]
                )[0]
                risk = (
                    round(random.uniform(0.0, 0.25), 3) if health == "healthy" else
                    round(random.uniform(0.35, 0.70), 3) if health == "at_risk" else
                    round(random.uniform(0.65, 0.99), 3)
                )
                farm = Farm(
                    id=uuid.uuid4(),
                    farm_id=f"FARM-{farm_counter:03d}",
                    farmer_name=name_en,
                    farmer_name_kannada=name_kn,
                    phone=f"9{random.randint(100000000, 999999999)}",
                    district=district,
                    taluk=random.choice(taluks),
                    village=random.choice(VILLAGES),
                    lat=lat,
                    lon=lon,
                    crop_primary=crop_en,
                    crop_primary_kannada=crop_kn,
                    farm_size_acres=round(random.uniform(1.0, 12.0), 1),
                    soil_type=random.choice(["red", "black", "laterite"]),
                    irrigation=random.choice(["rainfed", "borewell", "canal"]),
                    health_status=health,
                    risk_score=risk,
                    last_inspection_date=datetime.utcnow() - timedelta(days=random.randint(0, 30)),
                    fl_participant=random.choice([True, True, True, False]),
                    fl_last_round=random.randint(0, 5),
                )
                session.add(farm)
                farms.append(farm)
                farm_counter += 1

        await session.commit()
        print(f"✅ Seeded {len(farms)} farms")

        # ── Alerts ───────────────────────────────────────────────────────────
        alerts = []
        infected_farms = [f for f in farms if f.health_status in ("infected", "at_risk")]
        random.shuffle(infected_farms)
        target_farms = infected_farms[:min(40, len(infected_farms))]

        for farm in target_farms:
            # For the simulation, force an outbreak of Tomato Late Blight / Whitefly on Tomato crops if available
            if farm.crop_primary == "tomato":
                disease_en, disease_kn, crop = random.choice([
                    ("Tomato Late Blight", "ಟೊಮೇಟೊ ತಡ ರೋಗ", "tomato"),
                    ("Whitefly", "ಬಿಳಿ ನೊಣ", "tomato")
                ])
                severity = "critical" if farm.health_status == "infected" else "high"
            else:
                matching = [d for d in DISEASES if d[2] == farm.crop_primary]
                disease_en, disease_kn, crop = random.choice(matching or DISEASES)
                severity = random.choices(
                    ["low", "medium", "high", "critical"],
                    weights=[0.15, 0.35, 0.35, 0.15]
                )[0]

            days_ago = random.randint(0, 3) # Very recent outbreak simulation
            alert = Alert(
                id=uuid.uuid4(),
                farm_id=farm.id,
                disease_name=disease_en,
                disease_name_kannada=disease_kn,
                crop_affected=farm.crop_primary,
                confidence_score=round(random.uniform(0.85, 0.99), 3),
                risk_score=farm.risk_score,
                severity=severity,
                affected_area_acres=round(random.uniform(0.5, farm.farm_size_acres), 1),
                detection_source=random.choice(["gnn", "cnn"]),
                nearby_infected_count=random.randint(3, 8), # High cluster value
                status=random.choices(["pending", "reviewed"], weights=[0.8, 0.2])[0],
                created_at=datetime.utcnow() - timedelta(days=days_ago, hours=random.randint(0, 23)),
                weather_context=json.dumps({
                    "temp_c": round(random.uniform(28, 32), 1),
                    "humidity_pct": random.randint(75, 95),
                    "rainfall_mm": round(random.uniform(5, 25), 1),
                }),
            )
            session.add(alert)
            alerts.append(alert)

        await session.commit()
        print(f"✅ Seeded {len(alerts)} alerts")

        # ── Advisories ───────────────────────────────────────────────────────
        advisory_count = 0
        for alert in alerts[:20]:
            template = random.choice(ADVISORIES_TEMPLATES)
            advisory = Advisory(
                id=uuid.uuid4(),
                farm_id=alert.farm_id,
                alert_id=alert.id,
                title=template["title"],
                summary=template["summary"],
                summary_kannada=template["summary_kannada"],
                actions=template["actions"],
                urgency_level=template["urgency_level"],
                pesticide_recommendation=json.dumps({
                    "organic": ["Neem oil 5ml/L", "Trichoderma viride 4g/L"],
                    "chemical": ["Mancozeb 75% WP 2.5g/L", "Carbendazim 50% WP 1g/L"],
                }),
                whatsapp_message_en=f"🚨 AgriConnect Alert: {template['title']}. Please follow advisory steps immediately.",
                whatsapp_message_kn=f"🚨 ಕೃಷಿಸಂಪರ್ಕ ಎಚ್ಚರಿಕೆ: {template['summary_kannada'][:60]}...",
                review_status=random.choices(
                    ["pending", "approved", "rejected"],
                    weights=[0.5, 0.4, 0.1]
                )[0],
                reviewed_by=random.choice([None, "Dr. Ramesh Naik", "Ms. Savitha Rao", None]),
                delivered_to_farmer=random.choice([True, False, False]),
                model_version="v1.0",
                generation_time_ms=random.randint(800, 2400),
                created_at=alert.created_at + timedelta(minutes=random.randint(5, 60)),
            )
            session.add(advisory)
            advisory_count += 1

        await session.commit()
        print(f"✅ Seeded {advisory_count} advisories")
        print("\n🌱 Seeding complete! Run: uvicorn app.main:app --reload --port 8000")


if __name__ == "__main__":
    asyncio.run(seed())
