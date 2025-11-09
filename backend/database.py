"""
RFP Assistant - Database Module

Manages database connection, session creation, and provides utilities
for database operations.
"""

from sqlalchemy import create_engine, event, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from typing import Generator
import logging

from config import settings

# ============================================================================
# LOGGING
# ============================================================================

logger = logging.getLogger(__name__)

# ============================================================================
# DATABASE ENGINE
# ============================================================================

# Create SQLAlchemy engine with connection pooling
engine = create_engine(
    settings.database_url,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,  # Verify connections before using
    echo=settings.is_development,  # Log SQL queries in development
)

# ============================================================================
# SESSION FACTORY
# ============================================================================

# Create SessionLocal class for creating database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# ============================================================================
# BASE CLASS FOR MODELS
# ============================================================================

# Create base class for SQLAlchemy models
Base = declarative_base()

# ============================================================================
# DATABASE DEPENDENCIES
# ============================================================================

def get_db() -> Generator[Session, None, None]:
    """
    Dependency for FastAPI routes to get database sessions.
    
    Usage in FastAPI:
        @app.get("/items")
        def read_items(db: Session = Depends(get_db)):
            ...
    
    Yields:
        Session: Database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================================================================
# DATABASE UTILITIES
# ============================================================================

def init_db() -> None:
    """
    Initialize database - create all tables.
    
    Note: In production, use Alembic migrations instead.
    This is mainly for development/testing.
    """
    logger.info("Initializing database...")
    
    # Import all models to ensure they're registered
    from models import rfp, qa_library, stakeholder
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    logger.info("âœ… Database tables created successfully")


def check_db_connection() -> bool:
    """
    Check if database connection is working.
    
    Returns:
        bool: True if connection successful, False otherwise
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("âœ… Database connection successful")
        return True
    except Exception as e:
        logger.error(f"âŒ Database connection failed: {e}")
        return False


def get_db_stats() -> dict:
    """
    Get database statistics.
    
    Returns:
        dict: Database statistics
    """
    try:
        with engine.connect() as conn:
            # Get PostgreSQL version
            version_result = conn.execute(text("SELECT version();"))
            version = version_result.fetchone()[0]
            
            # Get table counts
            tables_result = conn.execute(text("""
                SELECT tablename 
                FROM pg_tables 
                WHERE schemaname = 'public' 
                ORDER BY tablename;
            """))
            tables = [row[0] for row in tables_result]
            
            # Get record counts for each table
            counts = {}
            for table in tables:
                count_result = conn.execute(text(f"SELECT COUNT(*) FROM {table};"))
                counts[table] = count_result.fetchone()[0]
            
            return {
                "version": version,
                "tables": tables,
                "counts": counts,
                "status": "connected"
            }
    except Exception as e:
        logger.error(f"Error getting database stats: {e}")
        return {
            "status": "error",
            "error": str(e)
        }


def reset_database() -> None:
    """
    Reset database - drop all tables and recreate.
    
    âš ï¸ WARNING: This will delete all data!
    Only use in development/testing.
    """
    if settings.is_production:
        raise RuntimeError("Cannot reset database in production!")
    
    logger.warning("âš ï¸  Resetting database - ALL DATA WILL BE DELETED!")
    
    # Import all models
    from models import rfp, qa_library, stakeholder
    
    # Drop all tables
    Base.metadata.drop_all(bind=engine)
    logger.info("Dropped all tables")
    
    # Recreate all tables
    Base.metadata.create_all(bind=engine)
    logger.info("âœ… Database reset complete")


# ============================================================================
# DATABASE EVENTS
# ============================================================================

@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    """
    Set PostgreSQL-specific connection parameters.
    Currently not needed for PostgreSQL, but placeholder for future use.
    """
    pass


@event.listens_for(engine, "checkout")
def receive_checkout(dbapi_conn, connection_record, connection_proxy):
    """
    Event triggered when a connection is checked out from the pool.
    Useful for logging/debugging connection pool usage.
    """
    if settings.is_development:
        logger.debug("Database connection checked out from pool")


# ============================================================================
# CONTEXT MANAGERS
# ============================================================================

class DatabaseTransaction:
    """
    Context manager for database transactions.
    
    Usage:
        with DatabaseTransaction() as db:
            db.add(new_item)
            # Auto-commits on success, auto-rollback on exception
    """
    
    def __init__(self):
        self.db = SessionLocal()
    
    def __enter__(self) -> Session:
        return self.db
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            # Exception occurred - rollback
            logger.error(f"Transaction failed: {exc_val}")
            self.db.rollback()
        else:
            # Success - commit
            self.db.commit()
        
        self.db.close()


# ============================================================================
# STARTUP CHECKS
# ============================================================================

def startup_db_checks() -> None:
    """
    Run database checks on application startup.
    """
    logger.info("Running database startup checks...")
    
    # Check connection
    if not check_db_connection():
        raise RuntimeError("Database connection failed!")
    
    # Get and log stats
    stats = get_db_stats()
    if stats["status"] == "connected":
        logger.info(f"Database tables: {', '.join(stats['tables'])}")
        logger.info(f"Record counts: {stats['counts']}")
    
    logger.info("âœ… Database startup checks complete")


# ============================================================================
# MAIN (for testing)
# ============================================================================

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    print("\n" + "="*80)
    print("DATABASE CONNECTION TEST")
    print("="*80 + "\n")
    
    # Test connection
    check_db_connection()
    
    # Get stats
    stats = get_db_stats()
    print("\nðŸ“Š Database Statistics:")
    print(f"   Version: {stats.get('version', 'Unknown')[:50]}...")
    print(f"   Tables: {stats.get('tables', [])}")
    print(f"   Counts: {stats.get('counts', {})}")
    
    print("\n" + "="*80 + "\n")
