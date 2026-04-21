"""Configuration schemas"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class AccountConfig(BaseModel):
    """AWS Account configuration"""

    id: str
    name: str
    email: str
    organizational_unit: str
    description: Optional[str] = None
    budget_limit: Optional[float] = None
    subnets: List[Dict[str, Any]] = []


class ConfigCreate(BaseModel):
    """Configuration creation schema"""

    organization_name: str
    project_name: str
    primary_region: str
    secondary_region: Optional[str] = None
    accounts: List[AccountConfig] = []


class ConfigUpdate(BaseModel):
    """Configuration update schema"""

    organization_name: Optional[str] = None
    project_name: Optional[str] = None
    primary_region: Optional[str] = None
    secondary_region: Optional[str] = None
    accounts: Optional[List[AccountConfig]] = None


class ConfigResponse(BaseModel):
    """Configuration response schema"""

    id: str
    username: str
    organization_name: str
    project_name: str
    waf_score: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
