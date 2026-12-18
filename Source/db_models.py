from sqlalchemy import Column, Integer, Float, String, Date, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from Source.extensions import db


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

    """ORM relationship so you can access tx.category.name directly"""
    
    """category = relationship("CategoryDB", back_populates="transactions")"""

class BudgetDB(db.Model):
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="CASCADE"), nullable=False)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    limit_amount = Column(Float, nullable=False)

    # Ensures only ONE budget limit per category per month
    __table_args__ = (
        UniqueConstraint("category_id", "year", "month", name="uq_category_month_budget"),
    )