"""WAF (Well-Architected Framework) schemas"""

from pydantic import BaseModel
from typing import Optional, Dict


class WAFFinding(BaseModel):
    """WAF finding/insight"""

    id: str
    pillar: str  # OE, SEC, REL, PERF, COST, SUS
    severity: str  # PASS, WARN, FAIL, INFO
    title: str
    detail: str
    fix_available: bool = False


class WAFScores(BaseModel):
    """WAF scores for all pillars"""

    oe: int  # Operational Excellence
    sec: int  # Security
    rel: int  # Reliability
    perf: int  # Performance Efficiency
    cost: int  # Cost Optimization
    sus: int  # Sustainability
    total: int

    class Config:
        from_attributes = True
