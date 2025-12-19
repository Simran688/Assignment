from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class UserProfileMemory(Base):
    __tablename__ = "user_profile_memory"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, nullable=False, index=True)
    memory_text = Column(Text, nullable=False)
    last_updated = Column(DateTime, default=datetime.utcnow)
