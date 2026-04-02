from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import models
import schemas
from dependencies import get_db, require_roles
from models import UserRole

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "",
    response_model=schemas.UserOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Create a new user (Admin only).
    
    Args:
        payload: User creation data (name, email, role, is_active).
        db: Database session.
    
    Returns:
        Created user with assigned ID.
    
    Raises:
        409: Email already exists.
        403: Insufficient permissions.
    """
    user = models.User(**payload.model_dump())
    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists.",
        )

    return user


@router.get(
    "",
    response_model=list[schemas.UserOut],
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def list_users(db: Session = Depends(get_db)):
    """
    List all users (Admin only).
    
    Returns:
        List of all users ordered by ID.
    
    Raises:
        403: Insufficient permissions.
    """
    return db.query(models.User).order_by(models.User.id.asc()).all()


@router.get(
    "/{user_id}",
    response_model=schemas.UserOut,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a specific user by ID (Admin only).
    
    Args:
        user_id: The ID of the user to retrieve.
        db: Database session.
    
    Returns:
        User object with the specified ID.
    
    Raises:
        404: User with given ID not found.
        403: Insufficient permissions.
    """
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    return user


@router.put(
    "/{user_id}",
    response_model=schemas.UserOut,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def update_user(user_id: int, payload: schemas.UserUpdate, db: Session = Depends(get_db)):
    """
    Update an existing user (Admin only).
    
    Args:
        user_id: The ID of the user to update.
        payload: Partial user data to update (only set fields are updated).
        db: Database session.
    
    Returns:
        Updated user object.
    
    Raises:
        404: User not found.
        409: Email already exists.
        403: Insufficient permissions.
    """
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(user, key, value)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists.",
        )

    return user


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """
    Delete a user (Admin only).
    
    Args:
        user_id: The ID of the user to delete.
        db: Database session.
    
    Returns:
        204 No Content on success.
    
    Raises:
        404: User not found.
        403: Insufficient permissions.
    """
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    db.delete(user)
    db.commit()
    return None
