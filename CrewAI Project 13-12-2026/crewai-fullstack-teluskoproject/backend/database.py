from sqlalchemy import create_engine, text

from sqlalchemy.orm import (
    DeclarativeBase,
    sessionmaker
)

from config import DATABASE_URL


# =========================================
# CREATE DATABASE ENGINE
# =========================================

# Engine manages database connectivity
# and connection pooling.

engine = create_engine(

    DATABASE_URL,

    pool_pre_ping=True
)


# =========================================
# CREATE SESSION FACTORY
# =========================================

# Used to create database sessions.

SessionLocal = sessionmaker(

    bind=engine,

    autoflush=False,

    autocommit=False
)


# =========================================
# BASE CLASS FOR DATABASE MODELS
# =========================================

# All our SQLAlchemy database entities
# will extend this class.

class Base(DeclarativeBase):

    pass


# =========================================
# DATABASE DEPENDENCY FOR FASTAPI
# =========================================

def get_db():

    db = SessionLocal()

    try:

        yield db

    finally:

        # Close session after request.

        db.close()


# =========================================
# TEST DATABASE CONNECTIVITY
# =========================================

if __name__ == "__main__":

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT version()")
        )

        print(result.scalar())

        print("Database connected successfully!")