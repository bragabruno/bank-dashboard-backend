from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class BankBase(BaseModel):
    """Base bank schema"""
    name: str
    display_name: Optional[str] = None
    description: Optional[str] = None


class BankCreate(BankBase):
    """Schema for creating a bank"""
    pass


class Bank(BankBase):
    """Bank schema with all fields"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
