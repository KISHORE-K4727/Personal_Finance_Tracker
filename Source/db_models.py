from sqlalchemy import Column, Integer, Float, String, Date, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base


class CategoryDB(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    category_type = Column(String(20), nullable=False)
    description = Column(String(255))

    """Links back to all transactions in this category"""
    transactions = relationship("TransactionDB", back_populates="category")


class TransactionDB(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    amount = Column(Float, nullable=False)
    
    """ForeignKey pointing to categories.id (replaces the plain String column)"""

    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    
    transaction_type = Column(String(20), nullable=False)
    description = Column(String(255))
    transaction_date = Column(Date, nullable=False)

    """ORM relationship so you can access tx.category.name directly"""
    
    category = relationship("CategoryDB", back_populates="transactions")
