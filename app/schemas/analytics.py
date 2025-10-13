from pydantic import BaseModel
from datetime import date
from decimal import Decimal
from typing import List, Dict


class OverallStats(BaseModel):
    """Overall transaction statistics"""
    total_transactions: int
    total_amount: Decimal
    total_income: Decimal
    total_expenses: Decimal
    avg_transaction_amount: Decimal
    bank_count: int
    date_range_start: date
    date_range_end: date


class MonthlySummary(BaseModel):
    """Monthly transaction summary"""
    year: int
    month: int
    month_name: str
    transaction_count: int
    total_amount: Decimal
    income: Decimal
    expenses: Decimal
    net_amount: Decimal


class BankSummary(BaseModel):
    """Bank-wise transaction summary"""
    bank_id: int
    bank_name: str
    transaction_count: int
    total_amount: Decimal
    income: Decimal
    expenses: Decimal
    avg_transaction: Decimal
    first_transaction_date: date
    last_transaction_date: date


class DateRangeAnalysis(BaseModel):
    """Date range analysis"""
    start_date: date
    end_date: date
    transaction_count: int
    total_amount: Decimal
    daily_average: Decimal
    by_bank: List[Dict[str, any]]


class AmountDistribution(BaseModel):
    """Amount range distribution"""
    range_label: str
    min_amount: Decimal
    max_amount: Decimal
    transaction_count: int
    total_amount: Decimal
    percentage: float
