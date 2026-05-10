import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///data/kpi_metrics.db")
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
    RAW_DATA_DIR = Path("data/raw")