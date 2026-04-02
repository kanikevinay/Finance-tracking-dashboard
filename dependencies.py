from typing import Callable

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from database import SessionLocal
from models import UserRole


ROLE_VALUES = {role.value for role in UserRole}


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_role(x_user_role: str = Header(default=None, alias="X-User-Role")) -> UserRole:
    if not x_user_role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User-Role header. Allowed values: Viewer, Analyst, Admin.",
        )

    normalized = x_user_role.strip().title()
    if normalized not in ROLE_VALUES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role. Allowed values: Viewer, Analyst, Admin.",
        )

    return UserRole(normalized)


def require_roles(*allowed_roles: UserRole) -> Callable[[UserRole], UserRole]:
    def role_checker(role: UserRole = Depends(get_current_role)) -> UserRole:
        if role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )
        return role

    return role_checker
