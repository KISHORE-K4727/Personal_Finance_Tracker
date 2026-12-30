from datetime import date
from sqlalchemy import func
from Source.db_models import TransactionDB, CategoryDB


def category_summary(session,user_id, year, month):

    # Calculate the first day of the selected month
    start_date = date(year, month, 1)

    # Calculate the first day of the next month
    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)

    # Retrieve category-wise spending
    results = (
        session.query(
            CategoryDB.name,
            func.sum(TransactionDB.amount).label("total_spend"),
            func.avg(TransactionDB.amount).label("avg_spend") 
        )
        .join(CategoryDB)
        .filter(
            TransactionDB.user_id == user_id,
            TransactionDB.transaction_type == "Expense",
            TransactionDB.transaction_date >= start_date,
            TransactionDB.transaction_date < end_date
        )
        .group_by(CategoryDB.id, CategoryDB.name)
        .order_by(
            func.sum(TransactionDB.amount).desc()
        )
        .limit(3)
        .all()
    )

    # Convert database results into a sorted list
    summary = []

    for category_name, total_spend, avg_spend in results:
        summary.append({
            "category": category_name,
            "total_spend": float(total_spend),
            "avg_spend": round(float(avg_spend), 2) 
        })

    return summary

"""Visualize the category summary"""

import matplotlib.pyplot as plt


def plot_category_summary(summary):

    if not summary:
        print("No spending data available.")
        return

    categories = [
        item["category"] for item in summary
    ]

    amounts = [
        item["total_spend"] for item in summary
    ]

    plt.figure(figsize=(8, 5))

    plt.bar(categories, amounts)

    plt.title("Top 3 Spending Categories")

    plt.xlabel("Categories")

    plt.ylabel("Total Spending (₹)")

    plt.tight_layout()

    plt.show()
