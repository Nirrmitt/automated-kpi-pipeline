#!/usr/bin/env python3
"""
Main pipeline orchestrator: Ingest → Extract → Store → Report
Run with: python scripts/run_pipeline.py
"""
import sys
from pathlib import Path
# Add project root to sys.path so 'src' imports work from subdirectories
sys.path.insert(0, str(Path(__file__).parent.parent))

from rich.console import Console
from rich.table import Table
from src.ingestion import ingest_raw_documents
from src.extraction import extract_kpis
from src.storage import save_kpi, query_latest_kpis, export_to_csv

console = Console()

def run_pipeline():
    console.print("🚀 Starting KPI Pipeline...", style="bold blue")
    
    # Step 1: Ingest
    console.print("📥 Ingesting documents...", style="dim")
    docs = ingest_raw_documents()
    if not docs:
        console.print("⚠️ No documents found in data/raw/", style="yellow")
        return
    console.print(f"✅ Found {len(docs)} document(s)", style="green")
    
    # Step 2: Extract & Store
    console.print("🔍 Extracting KPIs...", style="dim")
    for doc in docs:
        try:
            record = extract_kpis(doc["content"], doc["filename"])
            save_kpi(record)
        except Exception as e:
            console.print(f"❌ Failed {doc['filename']}: {e}", style="red")
    
    # Step 3: Report
    console.print("\n📊 Latest KPIs in Database:", style="bold magenta")
    latest = query_latest_kpis(limit=5)
    
    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("Source", style="dim")
    table.add_column("Date")
    table.add_column("Revenue ($)", justify="right")
    table.add_column("Churn (%)", justify="right")
    table.add_column("NPS", justify="right")
    
    for row in latest:
        table.add_row(
            row["source_file"],
            row["report_date"],
            f"{row['revenue_usd']:,.0f}",
            f"{row['churn_rate_pct']:.1f}",
            str(row["nps_score"])
        )
    console.print(table)
    console.print("\n✨ Pipeline complete!", style="bold green")

if __name__ == "__main__":
    run_pipeline()

        # Export for dashboard
    csv_path = export_to_csv()
    console.print(f"📊 Dashboard data exported: {csv_path}", style="dim cyan")