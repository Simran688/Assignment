import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_PATH = os.getenv("DATABASE_PATH", "data/astrology.db")
    APP_ENV = os.getenv("APP_ENV", "development")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    
    @classmethod
    def get_database_url(cls):
        return f"sqlite:///{cls.DATABASE_PATH}"
