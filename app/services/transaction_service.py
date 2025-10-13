from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func
from app.models.transaction import Transaction
from app.models.bank import Bank
from app.schemas.transaction import TransactionCreate, TransactionFilter
from typing import List, Tuple, Optional


class TransactionService:
    """Service for transaction operations"""

    @staticmethod
    def get_transactions(
        db: Session,
        filters: TransactionFilter
    ) -> Tuple[List[Transaction], int]:
        """Get transactions with filters and pagination"""
        query = db.query(Transaction).join(Bank)

        # Apply filters
        if filters.bank_id:
            query = query.filter(Transaction.bank_id == filters.bank_id)

        if filters.start_date:
            query = query.filter(Transaction.transaction_date >= filters.start_date)

        if filters.end_date:
            query = query.filter(Transaction.transaction_date <= filters.end_date)

        if filters.min_amount is not None:
            query = query.filter(Transaction.amount >= filters.min_amount)

        if filters.max_amount is not None:
            query = query.filter(Transaction.amount <= filters.max_amount)

        if filters.transaction_type:
            query = query.filter(Transaction.transaction_type == filters.transaction_type)

        if filters.search:
            search_term = f"%{filters.search}%"
            query = query.filter(
                or_(
                    Transaction.description.ilike(search_term),
                    Transaction.account_number.ilike(search_term),
                    Bank.name.ilike(search_term)
                )
            )

        # Get total count
        total_count = query.count()

        # Apply pagination
        offset = (filters.page - 1) * filters.page_size
        transactions = query.order_by(
            Transaction.transaction_date.desc()
        ).offset(offset).limit(filters.page_size).all()

        return transactions, total_count

    @staticmethod
    def get_transaction_by_id(db: Session, transaction_id: int) -> Optional[Transaction]:
        """Get single transaction by ID"""
        return db.query(Transaction).filter(Transaction.id == transaction_id).first()

    @staticmethod
    def create_transaction(db: Session, transaction: TransactionCreate) -> Transaction:
        """Create new transaction"""
        db_transaction = Transaction(**transaction.model_dump())
        db.add(db_transaction)
        db.commit()
        db.refresh(db_transaction)
        return db_transaction

    @staticmethod
    def search_transactions(
        db: Session,
        search_query: str,
        limit: int = 100
    ) -> List[Transaction]:
        """Search transactions by keyword"""
        search_term = f"%{search_query}%"
        return db.query(Transaction).filter(
            Transaction.description.ilike(search_term)
        ).order_by(Transaction.transaction_date.desc()).limit(limit).all()
