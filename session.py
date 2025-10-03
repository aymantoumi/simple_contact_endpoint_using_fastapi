from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import DATABASE_URL

if not DATABASE_URL:
    raise ValueError("DATABASE_URL must be set")

# 🔁 Replace with async driver
async_database_url = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
# For MySQL: DATABASE_URL.replace("mysql://", "mysql+aiomysql://")

async_engine = create_async_engine(
    async_database_url,
    pool_size=10,
    max_overflow=5,
    pool_pre_ping=True,
    pool_recycle=3600,
    pool_timeout=30,
    echo=True, 
)

# Factory for async sessions
async_session_maker = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

async def get_async_session():
    async with async_session_maker() as session:
        yield session
