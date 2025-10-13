from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.bank import Bank
from app.schemas.bank import Bank as BankSchema

router = APIRouter()


@router.get("/", response_model=List[BankSchema])
async def get_banks(db: Session = Depends(get_db)):
    """
    Get list of all banks

    Returns all available banks in the system
    """
    return db.query(Bank).all()


@router.get("/{bank_id}", response_model=BankSchema)
async def get_bank(bank_id: int, db: Session = Depends(get_db)):
    """Get a single bank by ID"""
    return db.query(Bank).filter(Bank.id == bank_id).first()
