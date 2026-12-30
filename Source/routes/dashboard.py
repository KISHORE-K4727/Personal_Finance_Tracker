from datetime import date
from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func
from Source.extensions import db
from Source.db_models import CategoryDB, TransactionDB
from Source.currency_service import get_inr_to_usd_rate
from flask_login import login_required, current_user


dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")

def _get_last_6_months() -> list[tuple[int, int, str]]:
    """Return a list of (year, month, label) for the last 6 months in chronological order."""
    today = date.today()
    months = []
    year, month = today.year, today.month

    for _ in range(6):
        label = date(year, month, 1).strftime("%b %Y")
        months.append((year, month, label))
        month -= 1
        if month == 0:
            month = 12
            year -= 1

    months.reverse()
    return months

@dashboard_bp.route("/")
@login_required
def view_dashboard():
    # 1. Spending by Category (for Doughnut Chart)
    category_rows = (
        db.session.query(
            CategoryDB.name,
            func.sum(TransactionDB.amount).label("total")
        )
        .join(TransactionDB, CategoryDB.id == TransactionDB.category_id)
        .filter(TransactionDB.user_id == current_user.id,TransactionDB.transaction_type == "Expense")
        .group_by(CategoryDB.id, CategoryDB.name)
        .order_by(func.sum(TransactionDB.amount).desc())
        .all()
    )

    category_labels = [row.name for row in category_rows]
    category_values = [round(float(row.total), 2) for row in category_rows]

    # 2. Monthly Spending Trend for Last 6 Months (for Bar + Trend Line Chart)
    last_6_months = _get_last_6_months()
    month_labels = []
    month_values = []

    for year, month, label in last_6_months:
        start_date = date(year, month, 1)
        end_date = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)

        monthly_total = (
            db.session.query(func.coalesce(func.sum(TransactionDB.amount), 0.0))
            .filter(
                TransactionDB.user_id == current_user.id,
                TransactionDB.transaction_type == "Expense",
                TransactionDB.transaction_date >= start_date,
                TransactionDB.transaction_date < end_date,
            )
            .scalar()
        )
        month_labels.append(label)
        month_values.append(round(float(monthly_total), 2))

    # 3. Overall Totals & Live USD Conversion
    rate_info = get_inr_to_usd_rate()
    total_expense_inr = sum(category_values)
    total_expense_usd = round(total_expense_inr * rate_info["rate"], 2)

    return render_template(
        "dashboard.html",
        category_labels=category_labels,
        category_values=category_values,
        month_labels=month_labels,
        month_values=month_values,
        total_expense_inr=total_expense_inr,
        total_expense_usd=total_expense_usd,
        rate_info=rate_info,
    )
