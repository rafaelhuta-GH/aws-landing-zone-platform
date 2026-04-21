"""Generation model for template generation history"""

from sqlalchemy import Column, String, Text, DateTime, Integer
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Generation(Base):
    """Template generation history"""

    __tablename__ = "generations"

    id = Column(String(36), primary_key=True, index=True)
    username = Column(String(50), index=True)
    config_id = Column(String(36), index=True)
    status = Column(String(20), default="pending")  # pending, running, completed, failed
    templates_count = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Generation(id={self.id}, status={self.status})>"
