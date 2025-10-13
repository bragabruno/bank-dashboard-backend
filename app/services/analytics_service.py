from sqlalchemy.orm import Session
from sqlalchemy import func, extract, case
from app.models.transaction import Transaction
from app.models.bank import Bank
from app.schemas.analytics import (
    OverallStats,
    MonthlySummary,
    BankSummary,
    DateRangeAnalysis,
    AmountDistribution
)
from datetime import date
from decimal import Decimal
from typing import List
import calendar


class AnalyticsService:
    """Service for analytics and reporting"""

    @staticmethod
    def get_overall_stats(db: Session) -> OverallStats:
        """Get overall transaction statistics"""
        stats = db.query(
            func.count(Transaction.id).label('total_transactions'),
            func.sum(Transaction.amount).label('total_amount'),
            func.sum(case((Transaction.amount > 0, Transaction.amount), else_=0)).label('total_income'),
            func.sum(case((Transaction.amount < 0, Transaction.amount), else_=0)).label('total_expenses'),
            func.avg(Transaction.amount).label('avg_amount'),
            func.min(Transaction.transaction_date).label('min_date'),
            func.max(Transaction.transaction_date).label('max_date')
        ).first()

        bank_count = db.query(func.count(func.distinct(Transaction.bank_id))).scalar()

        return OverallStats(
            total_transactions=stats.total_transactions or 0,
            total_amount=stats.total_amount or Decimal(0),
            total_income=stats.total_income or Decimal(0),
            total_expenses=abs(stats.total_expenses or Decimal(0)),
            avg_transaction_amount=stats.avg_amount or Decimal(0),
            bank_count=bank_count or 0,
            date_range_start=stats.min_date or date.today(),
            date_range_end=stats.max_date or date.today()
        )

    @staticmethod
    def get_monthly_summary(db: Session, year: int) -> List[MonthlySummary]:
        """Get monthly transaction summaries for a year"""
        results = db.query(
            extract('month', Transaction.transaction_date).label('month'),
            func.count(Transaction.id).label('transaction_count'),
            func.sum(Transaction.amount).label('total_amount'),
            func.sum(case((Transaction.amount > 0, Transaction.amount), else_=0)).label('income'),
            func.sum(case((Transaction.amount < 0, Transaction.amount), else_=0)).label('expenses')
        ).filter(
            extract('year', Transaction.transaction_date) == year
        ).group_by(
            extract('month', Transaction.transaction_date)
        ).order_by(
            extract('month', Transaction.transaction_date)
        ).all()

        summaries = []
        for row in results:
            month_num = int(row.month)
            income = row.income or Decimal(0)
            expenses = abs(row.expenses or Decimal(0))
            summaries.append(
                MonthlySummary(
                    year=year,
                    month=month_num,
                    month_name=calendar.month_name[month_num],
                    transaction_count=row.transaction_count,
                    total_amount=row.total_amount or Decimal(0),
                    income=income,
                    expenses=expenses,
                    net_amount=income - expenses
                )
            )

        return summaries

    @staticmethod
    def get_bank_summary(db: Session) -> List[BankSummary]:
        """Get transaction summaries by bank"""
        results = db.query(
            Bank.id,
            Bank.display_name,
            func.count(Transaction.id).label('transaction_count'),
            func.sum(Transaction.amount).label('total_amount'),
            func.sum(case((Transaction.amount > 0, Transaction.amount), else_=0)).label('income'),
            func.sum(case((Transaction.amount < 0, Transaction.amount), else_=0)).label('expenses'),
            func.avg(Transaction.amount).label('avg_transaction'),
            func.min(Transaction.transaction_date).label('first_date'),
            func.max(Transaction.transaction_date).label('last_date')
        ).join(
            Transaction, Bank.id == Transaction.bank_id
        ).group_by(
            Bank.id, Bank.display_name
        ).all()

        summaries = []
        for row in results:
            summaries.append(
                BankSummary(
                    bank_id=row.id,
                    bank_name=row.display_name or "Unknown",
                    transaction_count=row.transaction_count,
                    total_amount=row.total_amount or Decimal(0),
                    income=row.income or Decimal(0),
                    expenses=abs(row.expenses or Decimal(0)),
                    avg_transaction=row.avg_transaction or Decimal(0),
                    first_transaction_date=row.first_date,
                    last_transaction_date=row.last_date
                )
            )

        return summaries

    @staticmethod
    def get_date_range_analysis(
        db: Session,
        start_date: date,
        end_date: date
    ) -> DateRangeAnalysis:
        """Get analysis for a specific date range"""
        # Overall stats for date range
        stats = db.query(
            func.count(Transaction.id).label('count'),
            func.sum(Transaction.amount).label('total')
        ).filter(
            Transaction.transaction_date.between(start_date, end_date)
        ).first()

        # By bank breakdown
        by_bank = db.query(
            Bank.display_name,
            func.count(Transaction.id).label('count'),
            func.sum(Transaction.amount).label('total')
        ).join(
            Transaction, Bank.id == Transaction.bank_id
        ).filter(
            Transaction.transaction_date.between(start_date, end_date)
        ).group_by(
            Bank.display_name
        ).all()

        days_in_range = (end_date - start_date).days + 1
        daily_avg = (stats.total or Decimal(0)) / days_in_range if days_in_range > 0 else Decimal(0)

        return DateRangeAnalysis(
            start_date=start_date,
            end_date=end_date,
            transaction_count=stats.count or 0,
            total_amount=stats.total or Decimal(0),
            daily_average=daily_avg,
            by_bank=[
                {
                    'bank_name': row.display_name,
                    'transaction_count': row.count,
                    'total_amount': float(row.total or 0)
                }
                for row in by_bank
            ]
        )

    @staticmethod
    def get_amount_distribution(db: Session) -> List[AmountDistribution]:
        """Get transaction distribution by amount ranges"""
        ranges = [
            ("Under $10", 0, 10),
            ("$10 - $50", 10, 50),
            ("$50 - $100", 50, 100),
            ("$100 - $500", 100, 500),
            ("$500 - $1000", 500, 1000),
            ("Over $1000", 1000, float('inf'))
        ]

        total_transactions = db.query(func.count(Transaction.id)).scalar()
        distributions = []

        for label, min_amt, max_amt in ranges:
            query = db.query(
                func.count(Transaction.id).label('count'),
                func.sum(Transaction.amount).label('total')
            ).filter(
                Transaction.amount >= min_amt
            )

            if max_amt != float('inf'):
                query = query.filter(Transaction.amount < max_amt)

            result = query.first()

            count = result.count or 0
            percentage = (count / total_transactions * 100) if total_transactions > 0 else 0

            distributions.append(
                AmountDistribution(
                    range_label=label,
                    min_amount=Decimal(min_amt),
                    max_amount=Decimal(max_amt) if max_amt != float('inf') else Decimal(999999),
                    transaction_count=count,
                    total_amount=result.total or Decimal(0),
                    percentage=round(percentage, 2)
                )
            )

        return distributions
