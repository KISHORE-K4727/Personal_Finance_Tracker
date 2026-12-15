from sqlalchemy import Column, Integer, Float, String, Date, ForeignKey
from .database import Base


class TransactionDB(Base):

    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)

    amount = Column(Float, nullable=False)

    category = Column(String(100), nullable=False)

    transaction_type = Column(String(20), nullable=False)

    description = Column(String(255))

    transaction_date = Column(Date, nullable=False)