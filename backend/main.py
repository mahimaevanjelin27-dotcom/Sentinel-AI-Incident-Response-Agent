import os
import re

from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, Field, field_validator

from sqlalchemy import inspect, text

from groq import Groq

from database import engine, Base, SessionLocal
import models

from ai_engine.incident_analyzer import (
    analyze_incident as analyze_with_memory
)

from ai_engine.memory.learn import learn_from_outcome


# =====================================================
# 1. ENVIRONMENT CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


GROQ_API_KEY = os.getenv("GROQ_API_KEY")


if not GROQ_API_KEY:
    raise RuntimeError(
        "GROQ_API_KEY missing. Check backend .env file."
    )


# =====================================================
# 2. FASTAPI APPLICATION
# =====================================================

app = FastAPI(
    title="Sentinel - AI Incident Response Agent",
    description=(
        "AI-powered incident response system "
        "with Groq and Hindsight memory integration."
    ),
    version="2.1"
)


# =====================================================
# 3. CORS CONFIGURATION
# =====================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# =====================================================
# 4. DATABASE INITIALIZATION
# =====================================================

Base.metadata.create_all(bind=engine)


def update_database_schema():

    """
    Add missing columns to the existing incidents table.

    Existing incident records are preserved.
    """

    inspector = inspect(engine)

    columns = {
        column["name"]
        for column in inspector.get_columns("incidents")
    }

    migrations = {

        "category": """
            ALTER TABLE incidents
            ADD COLUMN category VARCHAR DEFAULT 'Unknown'
        """,

        "source": """
            ALTER TABLE incidents
            ADD COLUMN source VARCHAR DEFAULT 'Not recorded'
        """,

        "reported_by": """
            ALTER TABLE incidents
            ADD COLUMN reported_by VARCHAR DEFAULT 'Not recorded'
        """,

        "severity": """
            ALTER TABLE incidents
            ADD COLUMN severity VARCHAR DEFAULT 'Not assessed'
        """,

        "status": """
            ALTER TABLE incidents
            ADD COLUMN status VARCHAR DEFAULT 'Open'
        """,

        "created_at": """
            ALTER TABLE incidents
            ADD COLUMN created_at DATETIME
        """

    }

    with engine.begin() as connection:

        for column_name, query in migrations.items():

            if column_name not in columns:

                connection.execute(text(query))

                print(
                    f"Database migration: Added {column_name}"
                )

        connection.execute(
            text("""
                UPDATE incidents
                SET created_at = CURRENT_TIMESTAMP
                WHERE created_at IS NULL
            """)
        )


update_database_schema()


# =====================================================
# 5. GROQ CLIENT
# =====================================================

client = Groq(
    api_key=GROQ_API_KEY
)


# =====================================================
# 6. INCIDENT REQUEST MODEL
# =====================================================

class Incident(BaseModel):

    category: str = "Unknown"

    source: str = "Not recorded"

    reported_by: str = "Not recorded"

    description: str = Field(
        ...,
        min_length=1
    )

    severity: str = "Not assessed"

    status: str = "Open"

    @field_validator("description")
    @classmethod
    def validate_description(cls, value):

        value = value.strip()

        if not value:

            raise ValueError(
                "Incident description cannot be empty."
            )

        return value


# =====================================================
# 7. INCIDENT LEARNING MODEL
# =====================================================

class IncidentOutcome(BaseModel):

    service: str = Field(..., min_length=3)

    symptoms: str = Field(..., min_length=5)

    root_cause: str = Field(..., min_length=10)

    resolution: str = Field(..., min_length=10)

    outcome: str = Field(..., min_length=10)

    confirmed_by: str = Field(..., min_length=2)

    engineer_confirmed: bool

    @field_validator(
        "service",
        "symptoms",
        "root_cause",
        "resolution",
        "outcome",
        "confirmed_by"
    )
    @classmethod
    def validate_actual_information(cls, value):

        value = value.strip()

        normalized = re.sub(
            r"\s+",
            " ",
            value.lower()
        )

        placeholders = {
            "unknown",
            "not known",
            "not confirmed",
            "not documented",
            "pending",
            "n/a",
            "na",
            "none",
            "null",
            "todo",
            "tbd",
            "test",
            "dummy",
            "placeholder"
        }

        if normalized in placeholders:

            raise ValueError(
                "Actual verified incident information is required."
            )

        invalid_prefixes = (
            "enter ",
            "insert ",
            "replace ",
            "todo:",
            "tbd:",
            "placeholder:"
        )

        if normalized.startswith(invalid_prefixes):

            raise ValueError(
                "Placeholder information is not allowed."
            )

        if "synthetic validation scenario" in normalized:

            raise ValueError(
                "Synthetic test information cannot be learned."
            )

        return value

    @field_validator("engineer_confirmed")
    @classmethod
    def require_engineer_confirmation(cls, value):

        if value is not True:

            raise ValueError(
                "Engineer confirmation is required."
            )

        return value


# =====================================================
# 8. HOME ENDPOINT
# =====================================================

@app.get("/")
def home():

    return {

        "message": "Sentinel Incident Response Agent is running",

        "version": "2.1",

        "groq": "Enabled",

        "hindsight": "Integrated"

    }


# =====================================================
# 9. HEALTH CHECK
# =====================================================

@app.get("/health")
def health_check():

    db = SessionLocal()

    try:

        db.execute(text("SELECT 1"))

        return {

            "status": "running",

            "application": "Sentinel",

            "database": "Connected",

            "ai_engine": "Groq + Hindsight"

        }

    finally:

        db.close()


# =====================================================
# 10. CREATE AND ANALYZE INCIDENT
# =====================================================

@app.post("/incident")
def analyze_incident(incident: Incident):

    db = SessionLocal()

    try:

        incident_context = f"""

        Incident Category:
        {incident.category}

        Incident Source:
        {incident.source}

        Reported By:
        {incident.reported_by}

        Severity:
        {incident.severity}

        Incident Description:
        {incident.description}

        """

        historical_memories = []

        memory_status = "Unavailable"

        memory_error = None

        # ---------------------------------------------
        # HINDSIGHT MEMORY + GROQ ANALYSIS
        # ---------------------------------------------

        try:

            ai_result = analyze_with_memory(
                incident_context
            )

            if not isinstance(ai_result, dict):

                raise ValueError(
                    "Unexpected AI analysis response."
                )

            analysis = ai_result.get("analysis")

            if not analysis:

                raise ValueError(
                    "AI analysis was empty."
                )

            historical_memories = ai_result.get(
                "historical_memories",
                []
            )

            memory_status = "Connected"

        except Exception as error:

            memory_status = "Unavailable"

            memory_error = str(error)

            # Groq fallback

            response = client.chat.completions.create(

                model="openai/gpt-oss-20b",

                messages=[

                    {
                        "role": "system",

                        "content": (
                            "You are an AI incident response assistant. "
                            "Analyze incidents and recommend safe "
                            "troubleshooting steps. Distinguish possible "
                            "root causes from confirmed root causes. "
                            "Recommend read-only investigation before "
                            "production changes."
                        )
                    },

                    {
                        "role": "user",

                        "content": incident_context
                    }

                ]

            )

            analysis = response.choices[0].message.content

        # ---------------------------------------------
        # SAVE INCIDENT IN DATABASE
        # ---------------------------------------------

        new_incident = models.Incident(

            category=incident.category,

            source=incident.source,

            reported_by=incident.reported_by,

            description=incident.description,

            analysis=analysis,

            severity=incident.severity,

            status=incident.status,

            created_at=datetime.utcnow()

        )

        db.add(new_incident)

        db.commit()

        db.refresh(new_incident)

        # ---------------------------------------------
        # RESPONSE
        # ---------------------------------------------

        return {

            "id": new_incident.id,

            "category": new_incident.category,

            "source": new_incident.source,

            "reported_by": new_incident.reported_by,

            "description": new_incident.description,

            "analysis": new_incident.analysis,

            "severity": new_incident.severity,

            "status": new_incident.status,

            "created_at": new_incident.created_at,

            "historical_memories": historical_memories,

            "memory_status": memory_status,

            "memory_error": memory_error

        }

    except Exception as error:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:

        db.close()


# =====================================================
# 11. GET ALL INCIDENTS
# =====================================================

@app.get("/incidents")
def get_incidents():

    db = SessionLocal()

    try:

        incidents = db.query(
            models.Incident
        ).order_by(
            models.Incident.id.desc()
        ).all()

        return [

            {

                "id": item.id,

                "category": item.category,

                "source": item.source,

                "reported_by": item.reported_by,

                "description": item.description,

                "analysis": item.analysis,

                "severity": item.severity,

                "status": item.status,

                "created_at": item.created_at

            }

            for item in incidents

        ]

    finally:

        db.close()


# =====================================================
# 12. GET SINGLE INCIDENT
# =====================================================

@app.get("/incident/{incident_id}")
def get_incident(incident_id: int):

    db = SessionLocal()

    try:

        incident = db.query(
            models.Incident
        ).filter(
            models.Incident.id == incident_id
        ).first()

        if incident is None:

            raise HTTPException(
                status_code=404,
                detail="Incident not found."
            )

        return {

            "id": incident.id,

            "category": incident.category,

            "source": incident.source,

            "reported_by": incident.reported_by,

            "description": incident.description,

            "analysis": incident.analysis,

            "severity": incident.severity,

            "status": incident.status,

            "created_at": incident.created_at

        }

    finally:

        db.close()


# =====================================================
# 13. HINDSIGHT MEMORY LEARNING
# =====================================================

@app.post("/incident/{incident_id}/learn")
def learn_incident(
    incident_id: int,
    outcome: IncidentOutcome
):

    db = SessionLocal()

    try:

        incident = db.query(
            models.Incident
        ).filter(
            models.Incident.id == incident_id
        ).first()

        if incident is None:

            raise HTTPException(
                status_code=404,
                detail="Incident not found."
            )

        # Map database ID to existing memory ID format

        memory_incident_id = f"INC-1{incident_id:05d}"

        # ---------------------------------------------
        # STORE CONFIRMED OUTCOME IN HINDSIGHT
        # ---------------------------------------------

        result = learn_from_outcome(

            incident_id=memory_incident_id,

            service=outcome.service,

            symptoms=outcome.symptoms,

            root_cause=outcome.root_cause,

            resolution=outcome.resolution,

            outcome=outcome.outcome,

            confirmed_by=outcome.confirmed_by

        )

        return {

            "message": result["message"],

            "incident_id": result["incident_id"],

            "learning_status": result["status"],

            "memory_system": "Hindsight"

        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except HTTPException:

        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Hindsight learning failed: {str(error)}"
        )

    finally:

        db.close()


# =====================================================
# 14. UPDATE INCIDENT STATUS
# =====================================================

@app.patch("/incident/{incident_id}/status")
def update_incident_status(
    incident_id: int,
    status: str
):

    allowed_statuses = {
        "Open",
        "Investigating",
        "Resolved"
    }

    if status not in allowed_statuses:

        raise HTTPException(
            status_code=400,
            detail="Invalid incident status."
        )

    db = SessionLocal()

    try:

        incident = db.query(
            models.Incident
        ).filter(
            models.Incident.id == incident_id
        ).first()

        if incident is None:

            raise HTTPException(
                status_code=404,
                detail="Incident not found."
            )

        incident.status = status

        db.commit()

        return {

            "message": "Incident status updated successfully.",

            "incident_id": incident.id,

            "status": incident.status

        }

    finally:

        db.close()


# =====================================================
# 15. END OF APPLICATION
# =====================================================