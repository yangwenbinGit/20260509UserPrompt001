from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date, datetime

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class CategoryCreate(BaseModel):
    name: str
    type: str

class CategoryResponse(BaseModel):
    id: int
    name: str
    type: str
    is_default: bool
    created_at: datetime

    class Config:
        from_attributes = True

class TransactionCreate(BaseModel):
    type: str
    amount: float
    category_id: int
    category_name: str
    date: date
    note: Optional[str] = ""

class TransactionResponse(BaseModel):
    id: int
    type: str
    amount: float
    category_id: int
    category_name: str
    date: date
    note: Optional[str] = ""
    created_at: datetime

    class Config:
        from_attributes = True

class MonthlyStats(BaseModel):
    month: str
    income: float
    expense: float

class CategoryStats(BaseModel):
    category_name: str
    total: float
    percentage: float

class AdminUserStats(BaseModel):
    user_id: int
    username: str
    email: str
    total_income: float
    total_expense: float
    transaction_count: int

class AdminTransactionResponse(TransactionResponse):
    username: str

    class Config:
        from_attributes = True
