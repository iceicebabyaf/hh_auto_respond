from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy_utils import database_exists, create_database
from sqlalchemy import create_engine
from utils.config import settings
from utils.logger import logger

DATABASE_URL = (
        f"postgresql+asyncpg://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}@"
        f"{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
    )
DATABASE_URL_SYNC = (
    f"postgresql+psycopg2://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}@"
    f"{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
)

def init_database():
    try:
        sync_engine = create_engine(DATABASE_URL_SYNC)
        if not database_exists(sync_engine.url):
            logger.info(f"Database {settings.POSTGRES_DB} does not exist. Creating...")
            create_database(sync_engine.url)
            logger.info(f"Database {settings.POSTGRES_DB} created successfully.")
        else:
            logger.info(f"Database {settings.POSTGRES_DB} already exists.")
    except Exception as e:
        logger.error(f"Error checking/creating database: {e}")
        raise


engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=300,
    echo=True
)

AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

class Base(DeclarativeBase):
    pass

async def get_db():
    """зависимость для получения сессии базы данных"""
    async with AsyncSessionLocal() as session:
        try:
            logger.info("Making DB session for auth service by src/db")
            yield session
            logger.info("Committing DB session for auth service")
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error for user service: {str(e)}")
            raise
        finally:
            logger.info("Closing DB session for auth service")
            await session.close()



