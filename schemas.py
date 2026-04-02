import datetime
import re
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from models import RecordType, UserRole


class UserBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    role: UserRole = UserRole.VIEWER
    is_active: bool = True


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class UserOut(UserBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class RecordBase(BaseModel):
    amount: float = Field(..., gt=0)
    type: RecordType
    category: str = Field(..., min_length=2, max_length=100)
    date: datetime.date
    description: Optional[str] = Field(default=None, max_length=500)

    @field_validator("date", mode="before")
    @classmethod
    def validate_date_iso(cls, value):
        if isinstance(value, str) and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            raise ValueError("Invalid date format. Use ISO format YYYY-MM-DD.")
        return value


class RecordCreate(RecordBase):
    pass


class RecordUpdate(BaseModel):
    amount: Optional[float] = Field(default=None, gt=0)
    type: Optional[RecordType] = None
    category: Optional[str] = Field(default=None, min_length=2, max_length=100)
    date: Optional[datetime.date] = None
    description: Optional[str] = Field(default=None, max_length=500)

    @field_validator("date", mode="before")
    @classmethod
    def validate_date_iso(cls, value):
        if value is None:
            return value
        if isinstance(value, str) and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            raise ValueError("Invalid date format. Use ISO format YYYY-MM-DD.")
        return value


class RecordOut(RecordBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class DashboardSummary(BaseModel):
    total_income: float
    total_expense: float
    net_balance: float


class CategorySummaryItem(BaseModel):
    category: str
    type: RecordType
    total: float


class MonthlySummaryItem(BaseModel):
    month: str
    total_income: float
    total_expense: float
    net_balance: float
