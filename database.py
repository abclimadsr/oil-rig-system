from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

MYSQL_URL = os.getenv("DATABASE_URL")

if not MYSQL_URL:
    raise ValueError("DATABASE_URL tidak ditemukan di .env")

engine = create_async_engine(MYSQL_URL, echo=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

MONGO_URL = os.getenv("MONGO_URL")

if not MONGO_URL:
    raise ValueError("MONGO_URL tidak ditemukan di .env")

mongo_client = AsyncIOMotorClient(MONGO_URL)
mongo_db = mongo_client["oil_rig_db"]

def get_mongo():
    return mongo_db