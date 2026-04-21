"""Configuration management service"""

import json
import uuid
from typing import Optional

from sqlalchemy.orm import Session

from src.app.models.config import ConfigModel
from src.app.schemas.config import ConfigCreate, ConfigUpdate


class ConfigService:
    """Service for managing Landing Zone configurations"""

    @staticmethod
    def create_config(db: Session, username: str, config: ConfigCreate) -> ConfigModel:
        """Create a new configuration"""
        config_id = str(uuid.uuid4())
        config_data = config.model_dump_json()

        db_config = ConfigModel(
            id=config_id,
            username=username,
            organization_name=config.organization_name,
            project_name=config.project_name,
            config_data=config_data,
            waf_score=0,
        )
        db.add(db_config)
        db.commit()
        db.refresh(db_config)
        return db_config

    @staticmethod
    def get_config(db: Session, config_id: str, username: str) -> Optional[ConfigModel]:
        """Get configuration by ID (with ownership check)"""
        return db.query(ConfigModel).filter(
            ConfigModel.id == config_id, ConfigModel.username == username
        ).first()

    @staticmethod
    def list_configs(db: Session, username: str) -> list[ConfigModel]:
        """List all configurations for a user"""
        return db.query(ConfigModel).filter(ConfigModel.username == username).all()

    @staticmethod
    def update_config(
        db: Session, config_id: str, username: str, config_update: ConfigUpdate
    ) -> Optional[ConfigModel]:
        """Update a configuration"""
        db_config = ConfigService.get_config(db, config_id, username)
        if not db_config:
            return None

        # Load existing config
        existing_data = json.loads(db_config.config_data)

        # Update with new data
        update_data = config_update.model_dump(exclude_unset=True)
        existing_data.update(update_data)

        db_config.config_data = json.dumps(existing_data)
        if config_update.organization_name:
            db_config.organization_name = config_update.organization_name
        if config_update.project_name:
            db_config.project_name = config_update.project_name

        db.commit()
        db.refresh(db_config)
        return db_config

    @staticmethod
    def delete_config(db: Session, config_id: str, username: str) -> bool:
        """Delete a configuration"""
        db_config = ConfigService.get_config(db, config_id, username)
        if not db_config:
            return False

        db.delete(db_config)
        db.commit()
        return True

    @staticmethod
    def get_config_data(db: Session, config_id: str, username: str) -> Optional[dict]:
        """Get parsed configuration data"""
        db_config = ConfigService.get_config(db, config_id, username)
        if not db_config:
            return None
        return json.loads(db_config.config_data)
