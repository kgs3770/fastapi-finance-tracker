"""Pydantic schemas for request validation and responses."""

from __future__ import annotations

from datetime import date as DateType
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------------------------------------------------------------- auth
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    email: str | None = None


# ------------------------------------------------------------ categories
class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    user_id: int


# ---------------------------------------------------------- transactions
class TransactionCreate(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    kind: str = Field(pattern="^(income|expense)$")
    date: DateType
    description: str | None = Field(default=None, max_length=500)
    category_id: int | None = None


class TransactionUpdate(BaseModel):
    amount: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    kind: str | None = Field(default=None, pattern="^(income|expense)$")
    date: DateType | None = None
    description: str | None = Field(default=None, max_length=500)
    category_id: int | None = None


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    amount: Decimal
    kind: str
    date: DateType
    description: str | None
    category_id: int | None
    user_id: int


# -------------------------------------------------------------- summary
class CategorySummary(BaseModel):
    category_id: int | None
    category_name: str | None
    total: Decimal
    count: int


class MonthlySummary(BaseModel):
    year: int
    month: int
    total_income: Decimal
    total_expense: Decimal
    balance: Decimal
    transaction_count: int
    by_category: list[CategorySummary]
