"""Database initialization script"""

from sqlalchemy.orm import Session

from src.app.database import SessionLocal, init_db
from src.app.models.user import User
from src.app.services.auth_service import AuthService


def create_admin_user(db: Session):
    """Create default admin user"""
    admin_username = "admswon"
    admin_email = "admin@example.com"
    admin_password = "123456"

    # Check if admin already exists
    existing_admin = db.query(User).filter(User.username == admin_username).first()
    if existing_admin:
        print(f"✓ Admin user '{admin_username}' already exists")
        return

    # Create admin user
    hashed_password = AuthService.hash_password(admin_password)
    admin_user = User(
        username=admin_username,
        email=admin_email,
        hashed_password=hashed_password,
        is_active=True,
    )

    db.add(admin_user)
    db.commit()
    print(f"✓ Admin user created: {admin_username} / {admin_password}")


def init_database():
    """Initialize database with tables and default data"""
    print("Initializing database...")

    # Create tables
    init_db()
    print("✓ Database tables created")

    # Create admin user
    db = SessionLocal()
    try:
        create_admin_user(db)
    finally:
        db.close()

    print("✓ Database initialization complete")


if __name__ == "__main__":
    init_database()
