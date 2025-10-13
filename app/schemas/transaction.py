from pydantic import BaseModel, Field
from datetime import date, datetime
from decimal import Decimal
from typing import Optional


class TransactionBase(BaseModel):
    """Base transaction schema"""
    bank_id: int
    account_number: Optional[str] = None
    transaction_date: date
    description: str
    amount: Decimal = Field(decimal_places=2)
    transaction_type: Optional[str] = None
    category: Optional[str] = None
    source_filename: Optional[str] = None


class TransactionCreate(TransactionBase):
    """Schema for creating a transaction"""
    pass


class Transaction(TransactionBase):
    """Transaction schema with all fields"""
    id: int
    created_at: datetime
    updated_at: datetime

    # Include bank details
    bank_name: Optional[str] = None

    class Config:
        from_attributes = True


class TransactionFilter(BaseModel):
    """Schema for filtering transactions"""
    bank_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    min_amount: Optional[Decimal] = None
    max_amount: Optional[Decimal] = None
    transaction_type: Optional[str] = None
    search: Optional[str] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=1000)
