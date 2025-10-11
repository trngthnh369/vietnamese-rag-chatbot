import sys
import os

# Add the backend directory to Python path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, backend_dir)

# Change working directory to backend folder where .env is located
os.chdir(backend_dir)

from app.core import engine, Base, SessionLocal
from app.models import User
from app.models import Conversation, Message
from app.core import get_password_hash
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_database():
    """Initialize database with tables"""
    logger.info("Creating database tables...")
    
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created successfully!")
        
        # Create a default admin user
        db = SessionLocal()
        try:
            existing_admin = db.query(User).filter(User.username == "admin").first()
            
            if not existing_admin:
                admin_user = User(
                    email="admin@chatbot.com",
                    username="admin",
                    full_name="Administrator",
                    hashed_password=get_password_hash("admin123"),
                    is_superuser=True,
                    is_active=True
                )
                db.add(admin_user)
                db.commit()
                logger.info("✅ Default admin user created!")
                logger.info("   Username: admin")
                logger.info("   Password: admin123")
                logger.info("   ⚠️  Please change the password after first login!")
            else:
                logger.info("ℹ️  Admin user already exists")
        
        finally:
            db.close()
        
        logger.info("\n✅ Database initialization completed!")
        
    except Exception as e:
        logger.error(f"Error initializing database: {e}", exc_info=True)


if __name__ == "__main__":
    init_database()