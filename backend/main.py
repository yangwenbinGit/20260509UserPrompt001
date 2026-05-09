from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Optional
from datetime import date, datetime, timedelta
from jose import JWTError, jwt
import hashlib
import models
import schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

SECRET_KEY = "your-secret-key-change-in-production-2024"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7
PASSWORD_SALT = "account-book-salt-2024"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

app = FastAPI(title="个人记账本 API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DEFAULT_CATEGORIES = [
    {"name": "吃饭", "type": "expense", "is_default": True},
    {"name": "打车", "type": "expense", "is_default": True},
    {"name": "购物", "type": "expense", "is_default": True},
    {"name": "娱乐", "type": "expense", "is_default": True},
    {"name": "工资", "type": "income", "is_default": True},
    {"name": "奖金", "type": "income", "is_default": True},
    {"name": "理财", "type": "income", "is_default": True},
]

ADMIN_USER = {
    "username": "admin",
    "email": "admin@example.com",
    "password": "admin123",
    "is_admin": True
}

def hash_password(password: str) -> str:
    return hashlib.sha256(f"{PASSWORD_SALT}{password}".encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return hash_password(plain_password) == hashed_password

def get_password_hash(password: str) -> str:
    return hash_password(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭证",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user

def get_current_active_admin(current_user: models.User = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user

def init_default_categories_for_user(db: Session, user_id: int):
    existing = db.query(models.Category).filter(models.Category.user_id == user_id).count()
    if existing == 0:
        for cat in DEFAULT_CATEGORIES:
            db.add(models.Category(user_id=user_id, **cat))
        db.commit()

@app.on_event("startup")
def init_admin_user():
    db = next(get_db())
    try:
        admin = db.query(models.User).filter(models.User.username == ADMIN_USER["username"]).first()
        if not admin:
            admin = models.User(
                username=ADMIN_USER["username"],
                email=ADMIN_USER["email"],
                hashed_password=get_password_hash(ADMIN_USER["password"]),
                is_admin=ADMIN_USER["is_admin"]
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
            init_default_categories_for_user(db, admin.id)
    finally:
        db.close()

@app.post("/api/auth/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(
        (models.User.username == user.username) | (models.User.email == user.email)
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="用户名或邮箱已存在")
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=get_password_hash(user.password),
        is_admin=False
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    init_default_categories_for_user(db, db_user.id)
    return db_user

@app.post("/api/auth/login", response_model=schemas.Token)
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    access_token = create_access_token(data={"sub": str(db_user.id)})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": db_user
    }

@app.get("/api/auth/me", response_model=schemas.UserResponse)
def get_me(current_user: models.User = Depends(get_current_user)):
    return current_user

@app.get("/api/categories", response_model=List[schemas.CategoryResponse])
def get_categories(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(models.Category).filter(
        models.Category.user_id == current_user.id
    ).order_by(models.Category.created_at).all()

@app.post("/api/categories", response_model=schemas.CategoryResponse)
def create_category(
    category: schemas.CategoryCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if category.type not in ["income", "expense"]:
        raise HTTPException(status_code=400, detail="分类类型必须是 income 或 expense")
    existing = db.query(models.Category).filter(
        and_(
            models.Category.user_id == current_user.id,
            models.Category.name == category.name,
            models.Category.type == category.type
        )
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="该分类已存在")
    db_category = models.Category(
        user_id=current_user.id,
        name=category.name,
        type=category.type,
        is_default=False
    )
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

@app.delete("/api/categories/{category_id}")
def delete_category(
    category_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    category = db.query(models.Category).filter(
        and_(models.Category.id == category_id, models.Category.user_id == current_user.id)
    ).first()
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    db.delete(category)
    db.commit()
    return {"message": "删除成功，历史记录已保留"}

@app.get("/api/transactions", response_model=List[schemas.TransactionResponse])
def get_transactions(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    category_id: Optional[int] = None,
    type: Optional[str] = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(models.Transaction).filter(models.Transaction.user_id == current_user.id)
    if start_date:
        query = query.filter(models.Transaction.date >= start_date)
    if end_date:
        query = query.filter(models.Transaction.date <= end_date)
    if category_id:
        query = query.filter(models.Transaction.category_id == category_id)
    if type:
        query = query.filter(models.Transaction.type == type)
    return query.order_by(models.Transaction.date.desc(), models.Transaction.created_at.desc()).all()

@app.post("/api/transactions", response_model=schemas.TransactionResponse)
def create_transaction(
    transaction: schemas.TransactionCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if transaction.type not in ["income", "expense"]:
        raise HTTPException(status_code=400, detail="类型必须是 income 或 expense")
    if transaction.amount <= 0:
        raise HTTPException(status_code=400, detail="金额必须大于0")
    db_transaction = models.Transaction(
        user_id=current_user.id,
        **transaction.dict()
    )
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction

@app.delete("/api/transactions/{transaction_id}")
def delete_transaction(
    transaction_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    transaction = db.query(models.Transaction).filter(
        and_(models.Transaction.id == transaction_id, models.Transaction.user_id == current_user.id)
    ).first()
    if not transaction:
        raise HTTPException(status_code=404, detail="记录不存在")
    db.delete(transaction)
    db.commit()
    return {"message": "删除成功"}

@app.get("/api/stats/monthly", response_model=List[schemas.MonthlyStats])
def get_monthly_stats(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    results = db.query(
        func.strftime("%Y-%m", models.Transaction.date).label("month"),
        models.Transaction.type,
        func.sum(models.Transaction.amount).label("total"),
    ).filter(models.Transaction.user_id == current_user.id).group_by("month", models.Transaction.type).all()

    monthly_data = {}
    for month, t_type, total in results:
        if month not in monthly_data:
            monthly_data[month] = {"month": month, "income": 0.0, "expense": 0.0}
        if t_type == "income":
            monthly_data[month]["income"] = total
        else:
            monthly_data[month]["expense"] = total

    sorted_months = sorted(monthly_data.keys(), reverse=True)
    return [monthly_data[month] for month in sorted_months]

@app.get("/api/stats/categories")
def get_category_stats(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(
        models.Transaction.category_name,
        func.sum(models.Transaction.amount).label("total"),
    ).filter(
        models.Transaction.type == "expense",
        models.Transaction.user_id == current_user.id
    )

    if start_date:
        query = query.filter(models.Transaction.date >= start_date)
    if end_date:
        query = query.filter(models.Transaction.date <= end_date)

    results = query.group_by(models.Transaction.category_name).all()

    total_expense = sum(r.total for r in results)
    stats = []
    for category_name, total in results:
        percentage = (total / total_expense * 100) if total_expense > 0 else 0
        stats.append({
            "category_name": category_name,
            "total": total,
            "percentage": round(percentage, 2),
        })

    return sorted(stats, key=lambda x: x["total"], reverse=True)

@app.get("/api/admin/users", response_model=List[schemas.AdminUserStats])
def admin_get_users(
    search: Optional[str] = None,
    current_user: models.User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    query = db.query(models.User)
    if search:
        query = query.filter(
            (models.User.username.like(f"%{search}%")) |
            (models.User.email.like(f"%{search}%"))
        )
    users = query.all()
    
    result = []
    for user in users:
        stats = db.query(
            models.Transaction.type,
            func.sum(models.Transaction.amount).label("total"),
            func.count(models.Transaction.id).label("count"),
        ).filter(models.Transaction.user_id == user.id).group_by(models.Transaction.type).all()
        
        income = 0.0
        expense = 0.0
        total_count = 0
        for t_type, total, count in stats:
            if t_type == "income":
                income = total or 0
            else:
                expense = total or 0
            total_count += count or 0
        
        result.append({
            "user_id": user.id,
            "username": user.username,
            "email": user.email,
            "total_income": income,
            "total_expense": expense,
            "transaction_count": total_count
        })
    
    return result

@app.get("/api/admin/transactions")
def admin_get_transactions(
    user_id: Optional[int] = None,
    search_user: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: models.User = Depends(get_current_active_admin),
    db: Session = Depends(get_db)
):
    query = db.query(
        models.Transaction,
        models.User.username
    ).join(
        models.User,
        models.Transaction.user_id == models.User.id
    )
    
    if user_id:
        query = query.filter(models.Transaction.user_id == user_id)
    if search_user:
        query = query.filter(
            models.User.username.like(f"%{search_user}%")
        )
    if start_date:
        query = query.filter(models.Transaction.date >= start_date)
    if end_date:
        query = query.filter(models.Transaction.date <= end_date)
    
    results = query.order_by(
        models.Transaction.date.desc(),
        models.Transaction.created_at.desc()
    ).all()
    
    return [{
        "id": t.id,
        "user_id": t.user_id,
        "username": username,
        "type": t.type,
        "amount": t.amount,
        "category_id": t.category_id,
        "category_name": t.category_name,
        "date": t.date,
        "note": t.note,
        "created_at": t.created_at
    } for t, username in results]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
