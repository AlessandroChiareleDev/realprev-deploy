from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from typing import Optional

# ============================================================================
# SQLite Configuration (existing)
# ============================================================================

SQLALCHEMY_DATABASE_URL = "sqlite:///./s2501.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False, "timeout": 60}
)

# Enable WAL mode for better concurrency
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


# ============================================================================
# MongoDB Configuration (new - for SERPRO cache and S-2500 drafts)
# ============================================================================

# MongoDB connection - lazy initialization
_mongo_client = None
_mongo_db = None

def get_mongo_url() -> str:
    """Get MongoDB connection URL from environment"""
    return os.environ.get('MONGO_URL', 'mongodb://localhost:27017')

def get_mongo_db_name() -> str:
    """Get MongoDB database name from environment"""
    return os.environ.get('MONGO_DB_NAME', 'esocial_s2501')

def get_mongo_client():
    """Get MongoDB client (lazy initialization)"""
    global _mongo_client
    if _mongo_client is None:
        try:
            from motor.motor_asyncio import AsyncIOMotorClient
            _mongo_client = AsyncIOMotorClient(get_mongo_url())
        except ImportError:
            # motor not installed, return None
            return None
    return _mongo_client

def get_mongo_db():
    """Get MongoDB database instance"""
    global _mongo_db
    if _mongo_db is None:
        client = get_mongo_client()
        if client:
            _mongo_db = client[get_mongo_db_name()]
    return _mongo_db

async def init_mongodb():
    """Initialize MongoDB collections and indexes"""
    db = get_mongo_db()
    if db is None:
        print("⚠️ MongoDB not available - SERPRO cache disabled")
        return False
    
    try:
        # Create indexes for serpro_cache collection
        await db.serpro_cache.create_index("cnpj", unique=True, sparse=True)
        await db.serpro_cache.create_index("cpf", unique=True, sparse=True)
        await db.serpro_cache.create_index("expires_at")
        
        # Create indexes for s2500_drafts collection
        await db.s2500_drafts.create_index("event_id", unique=True)
        await db.s2500_drafts.create_index("user_id")
        await db.s2500_drafts.create_index("status")
        await db.s2500_drafts.create_index([("ideEmpregador.nrInsc", 1)])
        await db.s2500_drafts.create_index([("ideTrab.cpfTrab", 1)])
        
        print("✅ MongoDB initialized successfully")
        return True
    except Exception as e:
        print(f"⚠️ MongoDB initialization error: {e}")
        return False

async def close_mongodb():
    """Close MongoDB connection"""
    global _mongo_client, _mongo_db
    if _mongo_client:
        _mongo_client.close()
        _mongo_client = None
        _mongo_db = None

