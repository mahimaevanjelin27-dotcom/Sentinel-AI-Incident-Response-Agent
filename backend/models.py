from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime
from database import Base


class Incident(Base):

    __tablename__ = "incidents"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    category = Column(
        String,
        nullable=False,
        default="Unknown"
    )

    source = Column(
        String,
        nullable=False,
        default="Not recorded"
    )

    reported_by = Column(
        String,
        nullable=False,
        default="Not recorded"
    )

    description = Column(
        Text,
        nullable=False
    )

    analysis = Column(
        Text,
        nullable=False
    )

    severity = Column(
        String,
        default="Not assessed"
    )

    status = Column(
        String,
        default="Open"
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )