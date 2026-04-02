from sqlalchemy import case, func
from sqlalchemy.orm import Session

import models
import schemas
from dependencies import get_db, require_roles
from fastapi import APIRouter, Depends
from models import UserRole

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get(
    "/summary",
    response_model=schemas.DashboardSummary,
    dependencies=[Depends(require_roles(UserRole.VIEWER, UserRole.ANALYST, UserRole.ADMIN))],
)
def dashboard_summary(db: Session = Depends(get_db)):
    """
    Get dashboard summary with total income, expenses, and net balance.
    
    Available to: Viewer, Analyst, Admin
    
    Returns:
        DashboardSummary with total_income, total_expense, net_balance.
    """
    totals = (
        db.query(
            func.coalesce(
                func.sum(
                    case(
                        (models.FinancialRecord.type == models.RecordType.INCOME, models.FinancialRecord.amount),
                        else_=0,
                    )
                ),
                0,
            ).label("income"),
            func.coalesce(
                func.sum(
                    case(
                        (models.FinancialRecord.type == models.RecordType.EXPENSE, models.FinancialRecord.amount),
                        else_=0,
                    )
                ),
                0,
            ).label("expense"),
        )
        .select_from(models.FinancialRecord)
        .one()
    )

    total_income = float(totals.income or 0)
    total_expense = float(totals.expense or 0)

    return schemas.DashboardSummary(
        total_income=total_income,
        total_expense=total_expense,
        net_balance=total_income - total_expense,
    )


@router.get(
    "/category-summary",
    response_model=list[schemas.CategorySummaryItem],
    dependencies=[Depends(require_roles(UserRole.VIEWER, UserRole.ANALYST, UserRole.ADMIN))],
)
def category_summary(db: Session = Depends(get_db)):
    """
    Get category-wise breakdown of income and expenses (ordered by amount).
    
    Available to: Viewer, Analyst, Admin
    
    Returns:
        List of CategorySummaryItem with category, type, and total amount.
    """
    rows = (
        db.query(
            models.FinancialRecord.category,
            models.FinancialRecord.type,
            func.sum(models.FinancialRecord.amount).label("total"),
        )
        .group_by(models.FinancialRecord.category, models.FinancialRecord.type)
        .order_by(func.sum(models.FinancialRecord.amount).desc())
        .all()
    )

    return [
        schemas.CategorySummaryItem(category=row.category, type=row.type, total=float(row.total))
        for row in rows
    ]


@router.get(
    "/recent",
    response_model=list[schemas.RecordOut],
    dependencies=[Depends(require_roles(UserRole.VIEWER, UserRole.ANALYST, UserRole.ADMIN))],
)
def recent_records(db: Session = Depends(get_db)):
    """
    Get the 5 most recent financial records for dashboard widget.
    
    Available to: Viewer, Analyst, Admin
    
    Returns:
        List of up to 5 RecordOut objects sorted by date (newest first).
    """
    return (
        db.query(models.FinancialRecord)
        .order_by(models.FinancialRecord.date.desc(), models.FinancialRecord.id.desc())
        .limit(5)
        .all()
    )


@router.get(
    "/monthly-summary",
    response_model=list[schemas.MonthlySummaryItem],
    dependencies=[Depends(require_roles(UserRole.VIEWER, UserRole.ANALYST, UserRole.ADMIN))],
)
def monthly_summary(db: Session = Depends(get_db)):
    """
    Get monthly breakdown for trend analysis and budget planning.
    
    Available to: Viewer, Analyst, Admin
    
    Returns:
        List of MonthlySummaryItem with month, income, expense, and balance.
    """
    month_expr = func.strftime("%Y-%m", models.FinancialRecord.date)

    rows = (
        db.query(
            month_expr.label("month"),
            func.coalesce(
                func.sum(
                    case(
                        (models.FinancialRecord.type == models.RecordType.INCOME, models.FinancialRecord.amount),
                        else_=0,
                    )
                ),
                0,
            ).label("income"),
            func.coalesce(
                func.sum(
                    case(
                        (models.FinancialRecord.type == models.RecordType.EXPENSE, models.FinancialRecord.amount),
                        else_=0,
                    )
                ),
                0,
            ).label("expense"),
        )
        .group_by(month_expr)
        .order_by(month_expr.desc())
        .all()
    )

    return [
        schemas.MonthlySummaryItem(
            month=row.month,
            total_income=float(row.income),
            total_expense=float(row.expense),
            net_balance=float(row.income) - float(row.expense),
        )
        for row in rows
    ]
