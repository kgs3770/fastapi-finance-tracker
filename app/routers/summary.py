"""Monthly summary: totals, balance and per-category breakdown."""

from calendar import monthrange
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from .. import models, schemas
from ..auth import get_current_user
from ..database import get_db

router = APIRouter(prefix="/summary", tags=["summary"])


@router.get("/monthly", response_model=schemas.MonthlySummary)
def monthly_summary(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if not 1 <= month <= 12:
        from fastapi import HTTPException

        raise HTTPException(status_code=422, detail="month must be between 1 and 12")
    start = date(year, month, 1)
    end = date(year, month, monthrange(year, month)[1])

    base = db.query(models.Transaction).filter(
        models.Transaction.user_id == current_user.id,
        models.Transaction.date >= start,
        models.Transaction.date <= end,
    )
    total_income = (
        base.filter(models.Transaction.kind == "income")
        .with_entities(func.coalesce(func.sum(models.Transaction.amount), 0))
        .scalar()
    )
    total_expense = (
        base.filter(models.Transaction.kind == "expense")
        .with_entities(func.coalesce(func.sum(models.Transaction.amount), 0))
        .scalar()
    )
    count = base.count()

    rows = (
        db.query(
            models.Transaction.category_id,
            models.Category.name,
            func.coalesce(func.sum(models.Transaction.amount), 0).label("total"),
            func.count(models.Transaction.id).label("count"),
        )
        .outerjoin(models.Category, models.Transaction.category_id == models.Category.id)
        .filter(
            models.Transaction.user_id == current_user.id,
            models.Transaction.date >= start,
            models.Transaction.date <= end,
        )
        .group_by(models.Transaction.category_id, models.Category.name)
        .order_by(func.sum(models.Transaction.amount).desc())
        .all()
    )
    by_category = [
        schemas.CategorySummary(
            category_id=row[0],
            category_name=row[1],
            total=Decimal(str(row[2])),
            count=row[3],
        )
        for row in rows
    ]
    income = Decimal(str(total_income))
    expense = Decimal(str(total_expense))
    return schemas.MonthlySummary(
        year=year,
        month=month,
        total_income=income,
        total_expense=expense,
        balance=income - expense,
        transaction_count=count,
        by_category=by_category,
    )
