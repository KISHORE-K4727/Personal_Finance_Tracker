
from sqlalchemy import Column, Integer, Float, String, Date, ForeignKey, UniqueConstraint
from Source.extensions import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


# =========================
# USER MODEL
# =========================
class UserDB(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    transactions = db.relationship(
        "TransactionDB",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    budgets = db.relationship(
        "BudgetDB",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    def set_password(self, plain_password: str):
        self.password_hash = generate_password_hash(plain_password)

    def check_password(self, plain_password: str) -> bool:
        return check_password_hash(self.password_hash, plain_password)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(UserDB, int(user_id))


# =========================
# CATEGORY MODEL
# =========================
class CategoryDB(db.Model):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    category_type = Column(String(20), nullable=False)
    description = Column(String(255))

    transactions = db.relationship(
        "TransactionDB",
        back_populates="category"
    )

    budgets = db.relationship(
        "BudgetDB",
        back_populates="category"
    )


# =========================
# TRANSACTION MODEL
# =========================
class TransactionDB(db.Model):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True
    )

    amount = Column(Float, nullable=False)

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=False
    )

    transaction_type = Column(String(20), nullable=False)
    description = Column(String(255))
    transaction_date = Column(Date, nullable=False)

    user = db.relationship(
        "UserDB",
        back_populates="transactions"
    )

    category = db.relationship(
        "CategoryDB",
        back_populates="transactions"
    )

    def amount_in_usd(self, usd_rate: float) -> float:
        return round(self.amount * usd_rate, 2)


# =========================
# BUDGET MODEL
# =========================
class BudgetDB(db.Model):
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True
    )

    category_id = Column(
        Integer,
        ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=True
    )
    alert_sent = db.Column(db.Boolean, nullable=False, default=False)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    limit_amount = Column(Float, nullable=False)
    
    user = db.relationship(
        "UserDB",
        back_populates="budgets"
    )

    category = db.relationship(
        "CategoryDB",
        back_populates="budgets"
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "category_id",
            "year",
            "month",
            name="uq_category_month_budget"
        ),
    )
