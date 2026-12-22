from datetime import date
from sqlalchemy import func
from Source.database import engine, SessionLocal, Base
from Source.db_models import CategoryDB, TransactionDB, BudgetDB
from Source.budget import check_budget
from Source.exceptions import BudgetExceededError

def get_or_create_category(session, name, category_type, description):
    cat = session.query(CategoryDB).filter_by(name=name).first()
    if not cat:
        cat = CategoryDB(name=name, category_type=category_type, description=description)
        session.add(cat)
        session.flush()
    return cat

def seed_demo_data():
    Base.metadata.create_all(bind=engine)

    session = SessionLocal()
    try:
        # 1. Fetch existing categories or create if missing
        food = get_or_create_category(session, "Food", "Expense", "Meals & dining")
        rent = get_or_create_category(session, "Rent", "Expense", "Monthly house rent")
        shopping = get_or_create_category(session, "Shopping", "Expense", "Clothes & gadgets")

        # 2. Set December 2026 budgets if not already set
        demo_budgets = [
            (food.id, 2000),
            (rent.id, 2000),
            (shopping.id, 2000),
        ]
        for cat_id, limit in demo_budgets:
            exists = session.query(BudgetDB).filter_by(category_id=cat_id, year=2026, month=12).first()
            if not exists:
                session.add(BudgetDB(category_id=cat_id, year=2026, month=12, limit_amount=limit))

        # 3. Add demo transactions only if the table is empty
        if session.query(TransactionDB):
            session.add_all([
               
                TransactionDB(amount=15000, category_id=rent.id, transaction_type="Expense", description="December rent", transaction_date=date(2026, 12, 1)),
                TransactionDB(amount=1000000, category_id=shopping.id, transaction_type="Expense", description="Electronics", transaction_date=date(2026, 12, 10)),
                TransactionDB(amount=1000000, category_id=shopping.id, transaction_type="Expense", description="Electronics", transaction_date=date(2026, 12, 10))
                
            ])

        session.commit()

        # 4. Query MySQL totals and run your exact budget check loop
        budgets = session.query(BudgetDB).filter_by(year=2026, month=12).all()
        for b in budgets:
            total_spent = (
                session.query(func.coalesce(func.sum(TransactionDB.amount), 0))
                .filter(
                    TransactionDB.category_id == b.category_id,
                    TransactionDB.transaction_type == "Expense",
                    TransactionDB.transaction_date >= date(2026, 12, 1),
                    TransactionDB.transaction_date < date(2027, 1, 1),
                )
                .scalar()
            )

            # Cast whole numbers cleanly so ₹2500 prints without .0
            spent_val = int(total_spent) if float(total_spent).is_integer() else round(float(total_spent), 2)
            limit_val = int(b.limit_amount) if float(b.limit_amount).is_integer() else round(float(b.limit_amount), 2)

            try:
                check_budget(spent_val, limit_val)
            except BudgetExceededError as e:
                print(e)

    finally:
        session.close()

if __name__ == "__main__":
    seed_demo_data()
