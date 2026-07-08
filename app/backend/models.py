"""
Data models for the Personal Finance Tracker.

We use Pydantic models for validation (matches what FastAPI expects
for request/response bodies) and plain JSON files on disk for storage
-- no database needed for this project's scope.
"""
from datetime import date
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class TransactionType(str, Enum):
    EXPENSE = "expense"
    INCOME = "income"


class Category(str, Enum):
    GROCERIES = "Groceries"
    RENT = "Rent"
    TRANSPORT = "Transport"
    ENTERTAINMENT = "Entertainment"
    HEALTH = "Health"
    SALARY = "Salary"
    OTHER = "Other"


class TransactionCreate(BaseModel):
    """What the client sends when creating a transaction."""
    amount: float = Field(..., gt=0, description="Always positive; sign is derived from type")
    type: TransactionType
    category: Category
    merchant: str = Field(..., min_length=1, max_length=100)
    note: Optional[str] = Field(None, max_length=280)
    txn_date: date


class Transaction(TransactionCreate):
    """A stored transaction, including its generated id."""
    id: str


class BudgetCreate(BaseModel):
    category: Category
    monthly_limit: float = Field(..., gt=0)


class Budget(BudgetCreate):
    id: str
