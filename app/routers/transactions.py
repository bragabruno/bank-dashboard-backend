from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.schemas.transaction import Transaction, TransactionFilter
from app.services.transaction_service import TransactionService

router = APIRouter()


@router.get("/", response_model=dict)
async def get_transactions(
    bank_id: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
    transaction_type: Optional[str] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Get transactions with optional filters and pagination

    - **bank_id**: Filter by bank ID
    - **start_date**: Start date (YYYY-MM-DD)
    - **end_date**: End date (YYYY-MM-DD)
    - **min_amount**: Minimum transaction amount
    - **max_amount**: Maximum transaction amount
    - **transaction_type**: Filter by transaction type
    - **search**: Search in description, account number, bank name
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 50, max: 1000)
    """
    filters = TransactionFilter(
        bank_id=bank_id,
        start_date=start_date,
        end_date=end_date,
        min_amount=min_amount,
        max_amount=max_amount,
        transaction_type=transaction_type,
        search=search,
        page=page,
        page_size=page_size
    )

    transactions, total_count = TransactionService.get_transactions(db, filters)

    return {
        "data": transactions,
        "total": total_count,
        "page": page,
        "page_size": page_size,
        "total_pages": (total_count + page_size - 1) // page_size
    }


@router.get("/search", response_model=List[Transaction])
async def search_transactions(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Search transactions by keyword

    - **q**: Search query (required)
    - **limit**: Maximum results to return (default: 100, max: 1000)
    """
    return TransactionService.search_transactions(db, q, limit)


@router.get("/{transaction_id}", response_model=Transaction)
async def get_transaction(
    transaction_id: int,
    db: Session = Depends(get_db)
):
    """Get a single transaction by ID"""
    transaction = TransactionService.get_transaction_by_id(db, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction
