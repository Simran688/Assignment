import sqlite3
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.chat_history import Base as ChatBase
from app.models.user_profile import Base as ProfileBase

class Database:
    def __init__(self, database_path: str):
        self.database_path = database_path
        self.engine = create_engine(f"sqlite:///{database_path}")
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
    def create_tables(self):
        # Create both tables
        ChatBase.metadata.create_all(bind=self.engine)
        ProfileBase.metadata.create_all(bind=self.engine)
        
    def get_session(self):
        return self.SessionLocal()
        
    def close(self):
        self.engine.dispose()

# Dependency for FastAPI
def get_db():
    database = Database("data/astrology.db")
    session = database.get_session()
    try:
        yield session
    finally:
        session.close()
