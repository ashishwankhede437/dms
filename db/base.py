# python
# File: `db/base.py`

from typing import Generator
from decouple import config
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


SQLALCHEMY_DATABASE_URL = (
    f"postgresql+psycopg2://{config("POSTGRES_USER")}:{config("POSTGRES_PASSWORD")}"
    f"@{config("POSTGRES_HOST")}:{ int(config("POSTGRES_PORT"))}/{config("POSTGRES_DB")}"
)

engine = create_engine(SQLALCHEMY_DATABASE_URL,
                           pool_size=10,  # number of persistent connections
                           max_overflow=20,  # extra connections when pool is full
                           pool_timeout=30,  # seconds to wait before giving up
                           pool_recycle=1800,  # recycle connections (important for MySQL)
                           pool_pre_ping=True,  # validate connection before using
                           echo=False,
                       )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()