"""Configuration model for Landing Zone"""

from sqlalchemy import Column, String, Text, DateTime, Integer
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class ConfigModel(Base):
    """Landing Zone configuration storage"""

    __tablename__ = "configurations"

    id = Column(String(36), primary_key=True, index=True)
    username = Column(String(50), index=True)
    organization_name = Column(String(255))
    project_name = Column(String(255))
    config_data = Column(Text)  # JSON string
    waf_score = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<ConfigModel(id={self.id}, organization={self.organization_name})>"
