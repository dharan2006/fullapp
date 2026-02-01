from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from pathlib import Path
import os
from config.settings import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)

# Determine database URL based on environment
def get_database_url():
    """Get database URL based on environment"""
    env = getattr(settings, 'APP_ENV', 'development')
    
    # Check for explicit database URL in environment
    explicit_url = os.getenv('DATABASE_URL')
    if explicit_url:
        logger.info(f"📦 Using explicit DATABASE_URL")
        return explicit_url
    
    # Production: Use PostgreSQL
    if env == 'production':
        postgres_url = settings.SQLALCHEMY_DATABASE_URI
        logger.info(f"📦 Using PostgreSQL for production")
        return postgres_url
    
    # Development/Default: Use SQLite
    DB_DIR = Path(__file__).parent.parent / "data" / "db"
    DB_DIR.mkdir(parents=True, exist_ok=True)
    sqlite_url = f"sqlite:///{DB_DIR}/meetings.db"
    logger.info(f"📦 Using SQLite for development: {DB_DIR}/meetings.db")
    return sqlite_url


# Get appropriate database URL
SQLALCHEMY_DATABASE_URL = get_database_url()

# Create engine with appropriate settings
if SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL, 
        connect_args={"check_same_thread": False},
        echo=False  # Set to True for SQL query logging
    )
else:
    # PostgreSQL settings
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,  # Verify connections before using
        pool_recycle=3600,   # Recycle connections after 1 hour
        echo=False
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables initialized successfully")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        raise


def check_db_connection():
    """Check if database connection is working"""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logger.error(f"❌ Database connection check failed: {e}")
        return False


def get_db_info():
    """Get database information for health checks"""
    db_type = "SQLite" if SQLALCHEMY_DATABASE_URL.startswith("sqlite") else "PostgreSQL"
    return {
        "type": db_type,
        "url": SQLALCHEMY_DATABASE_URL.split("@")[-1] if "@" in SQLALCHEMY_DATABASE_URL else SQLALCHEMY_DATABASE_URL,
        "connected": check_db_connection()
    }
