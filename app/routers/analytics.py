from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date
from typing import List
from app.database import get_db
from app.schemas.analytics import (
    OverallStats,
    MonthlySummary,
    BankSummary,
    DateRangeAnalysis,
    AmountDistribution
)
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/stats", response_model=OverallStats)
async def get_overall_stats(db: Session = Depends(get_db)):
    """
    Get overall transaction statistics

    Returns:
    - Total transactions count
    - Total amount
    - Total income
    - Total expenses
    - Average transaction amount
    - Number of banks
    - Date range covered
    """
    return AnalyticsService.get_overall_stats(db)


@router.get("/monthly", response_model=List[MonthlySummary])
async def get_monthly_summary(
    year: int = Query(..., description="Year for monthly summary"),
    db: Session = Depends(get_db)
):
    """
    Get monthly transaction summaries for a specific year

    - **year**: Year to analyze (required)

    Returns monthly breakdown with:
    - Transaction count
    - Total amount
    - Income vs expenses
    - Net amount
    """
    return AnalyticsService.get_monthly_summary(db, year)


@router.get("/by-bank", response_model=List[BankSummary])
async def get_bank_summary(db: Session = Depends(get_db)):
    """
    Get transaction summaries by bank

    Returns for each bank:
    - Transaction count
    - Total amount
    - Income vs expenses
    - Average transaction
    - Date range
    """
    return AnalyticsService.get_bank_summary(db)


@router.get("/date-range", response_model=DateRangeAnalysis)
async def get_date_range_analysis(
    start: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end: date = Query(..., description="End date (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    Get analysis for a specific date range

    - **start**: Start date (required)
    - **end**: End date (required)

    Returns:
    - Transaction count and total
    - Daily average
    - Breakdown by bank
    """
    return AnalyticsService.get_date_range_analysis(db, start, end)


@router.get("/amount-distribution", response_model=List[AmountDistribution])
async def get_amount_distribution(db: Session = Depends(get_db)):
    """
    Get transaction distribution by amount ranges

    Returns distribution across predefined amount ranges:
    - Under $10
    - $10 - $50
    - $50 - $100
    - $100 - $500
    - $500 - $1000
    - Over $1000
    """
    return AnalyticsService.get_amount_distribution(db)
