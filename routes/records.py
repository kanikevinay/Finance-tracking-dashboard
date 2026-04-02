from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

import models
import schemas
from dependencies import get_db, require_roles
from models import RecordType, UserRole

router = APIRouter(prefix="/records", tags=["Records"])


@router.post(
    "",
    response_model=schemas.RecordOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def create_record(payload: schemas.RecordCreate, db: Session = Depends(get_db)):
    """
    Create a new financial record (Admin only).
    
    Args:
        payload: Record data (amount, type, category, date, description).
        db: Database session.
    
    Returns:
        Created record with assigned ID.
    
    Raises:
        422: Validation error (invalid amount, date format, etc.).
        403: Insufficient permissions.
    """
    record = models.FinancialRecord(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get(
    "",
    response_model=list[schemas.RecordOut],
    dependencies=[Depends(require_roles(UserRole.ANALYST, UserRole.ADMIN))],
)
def list_records(
    record_type: RecordType | None = Query(default=None, alias="type"),
    category: str | None = Query(default=None),
    record_date: date | None = Query(default=None, alias="date"),
    db: Session = Depends(get_db),
):
    """
    List financial records with optional filtering (Analyst, Admin only).
    
    Query Parameters:
        type: Filter by record type (income/expense).
        category: Filter by category (case-insensitive substring match).
        date: Filter by exact date (ISO format YYYY-MM-DD).
    
    Returns:
        List of records sorted by date (newest first).
    
    Raises:
        403: Insufficient permissions (Viewer cannot access).
    """
    query = db.query(models.FinancialRecord)

    if record_type:
        query = query.filter(models.FinancialRecord.type == record_type)
    if category:
        query = query.filter(models.FinancialRecord.category.ilike(f"%{category}%"))
    if record_date:
        query = query.filter(models.FinancialRecord.date == record_date)

    return query.order_by(models.FinancialRecord.date.desc(), models.FinancialRecord.id.desc()).all()


@router.put(
    "/{record_id}",
    response_model=schemas.RecordOut,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def update_record(record_id: int, payload: schemas.RecordUpdate, db: Session = Depends(get_db)):
    """
    Update an existing financial record (Admin only).
    
    Args:
        record_id: The ID of the record to update.
        payload: Partial record data to update (only set fields are updated).
        db: Database session.
    
    Returns:
        Updated record object.
    
    Raises:
        404: Record not found.
        422: Validation error.
        403: Insufficient permissions.
    """
    record = db.query(models.FinancialRecord).filter(models.FinancialRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(record, key, value)

    db.commit()
    db.refresh(record)
    return record


@router.delete(
    "/{record_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def delete_record(record_id: int, db: Session = Depends(get_db)):
    """
    Delete a financial record (Admin only).
    
    Args:
        record_id: The ID of the record to delete.
        db: Database session.
    
    Returns:
        204 No Content on success.
    
    Raises:
        404: Record not found.
        403: Insufficient permissions.
    """
    record = db.query(models.FinancialRecord).filter(models.FinancialRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")

    db.delete(record)
    db.commit()
    return None
