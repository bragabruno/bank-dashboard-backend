from sqlalchemy import Column, Integer, String, Numeric, Date, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Transaction(Base):
    """Transaction model matching database schema"""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    bank_id = Column(Integer, ForeignKey("banks.id"), nullable=False, index=True)
    account_number = Column(String(50), index=True)
    transaction_date = Column(Date, nullable=False, index=True)
    description = Column(Text, nullable=False)
    amount = Column(Numeric(12, 2), nullable=False, index=True)
    transaction_type = Column(String(50), index=True)
    category = Column(String(100))
    source_filename = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationship to bank
    bank = relationship("Bank", back_populates="transactions")

    # Indexes for common queries
    __table_args__ = (
        Index('idx_transaction_search', 'description'),
        Index('idx_date_amount', 'transaction_date', 'amount'),
        Index('idx_bank_date', 'bank_id', 'transaction_date'),
    )

    def __repr__(self):
        return f"<Transaction(id={self.id}, date={self.transaction_date}, amount={self.amount})>"
