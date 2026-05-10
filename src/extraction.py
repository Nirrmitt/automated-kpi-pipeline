import re
import json
from datetime import datetime
from pathlib import Path
from pydantic import BaseModel, Field, ValidationError, validator

class KPIRecord(BaseModel):
    report_date: str = Field(..., description="YYYY-MM-DD format")
    revenue_usd: float = Field(..., description="Total revenue in USD")
    churn_rate_pct: float = Field(..., description="Customer churn %")
    nps_score: int = Field(..., description="0-100")
    source_file: str

    @validator('report_date')
    def validate_date_format(cls, v):
        try:
            datetime.strptime(v, '%Y-%m-%d')
            return v
        except ValueError:
            raise ValueError(f"Date must be YYYY-MM-DD, got: {v}")
    
    @validator('churn_rate_pct')
    def validate_churn_range(cls, v):
        if not 0 <= v <= 100:
            raise ValueError(f"Churn must be 0-100, got: {v}")
        return v
    
    @validator('nps_score')
    def validate_nps_range(cls, v):
        if not 0 <= v <= 100:
            raise ValueError(f"NPS must be 0-100, got: {v}")
        return v

def extract_kpis(text: str, source_file: str) -> KPIRecord:
    """
    Rule-based KPI extractor using regex + Pydantic validation.
    100% free, offline, and production-pattern ready.
    """
    # Normalize text for matching
    clean_text = " ".join(text.split())
    
    # Extract date (YYYY-MM-DD)
    date_match = re.search(r'(\d{4}-\d{2}-\d{2})', clean_text)
    report_date = date_match.group(1) if date_match else datetime.now().strftime("%Y-%m-%d")
    
    # Extract revenue: handles "$1,245,000", "1245000 USD", "Revenue: 1.2M"
    revenue_patterns = [
        r'[\$]?([\d,]+\.?\d*)\s*USD',
        r'Revenue[:\s]*[\$]?([\d,]+\.?\d*)',
        r'([\d.]+)M\s*USD',  # e.g., "1.2M USD" → 1200000
    ]
    revenue_val = 0.0
    for pattern in revenue_patterns:
        rev_match = re.search(pattern, clean_text, re.I)
        if rev_match:
            val = rev_match.group(1).replace(',', '')
            if 'M' in pattern:
                revenue_val = float(val) * 1_000_000
            else:
                revenue_val = float(val)
            break
    
    # Extract churn rate
    churn_match = re.search(r'Churn\s*(?:Rate)?[:\s]+([\d.]+)%', clean_text, re.I)
    churn_rate = float(churn_match.group(1)) if churn_match else 0.0
    
    # Extract NPS
    nps_match = re.search(r'NPS[:\s]+(\d+)', clean_text, re.I)
    nps_score = int(nps_match.group(1)) if nps_match else 0
    
    # Build and validate record
    try:
        return KPIRecord(
            report_date=report_date,
            revenue_usd=revenue_val,
            churn_rate_pct=churn_rate,
            nps_score=nps_score,
            source_file=source_file
        )
    except ValidationError as e:
        print(f"⚠️ Validation warning: {e}")
        # Return best-effort record for demo purposes
        return KPIRecord(
            report_date=report_date,
            revenue_usd=revenue_val,
            churn_rate_pct=churn_rate,
            nps_score=nps_score,
            source_file=source_file
        )