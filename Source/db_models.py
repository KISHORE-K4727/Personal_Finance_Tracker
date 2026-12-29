from sqlalchemy import Column, Integer, Float, String, Date, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from Source.extensions import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from Source.extensions import db, login_manager

class UserDB(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, plain_password: str):
        """Hash and store the user's password securely."""
        self.password_hash = generate_password_hash(plain_password)

    def check_password(self, plain_password: str) -> bool:
        """Verify a plain password against the stored hash."""
        return check_password_hash(self.password_hash, plain_password)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(UserDB, int(user_id))

class CategoryDB(db.Model):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    category_type = Column(String(20), nullable=False)
    description = Column(String(255))
# Cascade deletes: deleting a category deletes its transactions & budgets
    transactions = relationship(
        "TransactionDB",
        backref="category",
        cascade="all, delete-orphan"
    )
    budgets = relationship(
        "BudgetDB",
        backref="category",
        cascade="all, delete-orphan"
    )

    """Links back to all transactions in this category"""
    """transactions = relationship("TransactionDB", back_populates="category")"""


class TransactionDB(db.Model):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    amount = Column(Float, nullable=False)
    
    """ForeignKey pointing to categories.id (replaces the plain String column)"""

    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    
    transaction_type = Column(String(20), nullable=False)
    description = Column(String(255))
    transaction_date = Column(Date, nullable=False)
    def amount_in_usd(self, usd_rate: float) -> float:
        """Map live exchange rate onto this transaction's INR amount."""
        return round(self.amount * usd_rate, 2)
    """ORM relationship so you can access tx.category.name directly"""
    
    """category = relationship("CategoryDB", back_populates="transactions")"""

class BudgetDB(db.Model):
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="CASCADE"), nullable=True)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    limit_amount = Column(Float, nullable=False)

   

    # Ensures only ONE budget limit per category per month
    __table_args__ = (
        UniqueConstraint("category_id", "year", "month", name="uq_category_month_budget"),
    )