import pandas as pd
from pathlib import Path

def export_to_csv(filepath: str = "data/processed/kpi_dashboard.csv") -> str:
    """Export latest KPIs to CSV for Power BI consumption."""
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(query_latest_kpis())
    df.to_csv(filepath, index=False)
    return filepath
from sqlalchemy import create_engine, Column, String, Float, Integer, DateTime, text
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
from src.config import Config
from src.extraction import KPIRecord



Base = declarative_base()

class KPIMetric(Base):
    __tablename__ = "kpi_metrics"
    
    id = Column(String, primary_key=True)  # Composite key: filename + date
    report_date = Column(String, nullable=False)
    revenue_usd = Column(Float, nullable=False)
    churn_rate_pct = Column(Float, nullable=False)
    nps_score = Column(Integer, nullable=False)
    source_file = Column(String, nullable=False)
    ingested_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<KPIMetric({self.source_file} | {self.report_date})>"

def init_db():
    """Initialize database and create tables."""
    engine = create_engine(Config.DATABASE_URL)
    Base.metadata.create_all(engine)
    return engine

def save_kpi(record: KPIRecord) -> bool:
    """Upsert KPI record (idempotent: safe to run multiple times)."""
    engine = init_db()
    Session = sessionmaker(bind=engine)
    
    # Composite ID: filename + date to prevent duplicates
    record_id = f"{record.source_file}_{record.report_date}"
    
    with Session() as session:
        existing = session.query(KPIMetric).filter_by(id=record_id).first()
        if existing:
            # Update existing record
            existing.revenue_usd = record.revenue_usd
            existing.churn_rate_pct = record.churn_rate_pct
            existing.nps_score = record.nps_score
            existing.ingested_at = datetime.utcnow()
            print(f"🔄 Updated: {record.source_file} | {record.report_date}")
        else:
            # Insert new record
            new_record = KPIMetric(
                id=record_id,
                report_date=record.report_date,
                revenue_usd=record.revenue_usd,
                churn_rate_pct=record.churn_rate_pct,
                nps_score=record.nps_score,
                source_file=record.source_file,
                ingested_at=datetime.utcnow()
            )
            session.add(new_record)
            print(f"➕ Inserted: {record.source_file} | {record.report_date}")
        session.commit()
        return True

def query_latest_kpis(limit: int = 10) -> list[dict]:
    """Fetch latest KPI records for dashboard/API."""
    engine = init_db()
    Session = sessionmaker(bind=engine)
    
    with Session() as session:
        results = session.query(KPIMetric).order_by(KPIMetric.ingested_at.desc()).limit(limit).all()
        return [
            {
                "source_file": r.source_file,
                "report_date": r.report_date,
                "revenue_usd": r.revenue_usd,
                "churn_rate_pct": r.churn_rate_pct,
                "nps_score": r.nps_score,
                "ingested_at": r.ingested_at.isoformat()
            }
            for r in results
        ]
    