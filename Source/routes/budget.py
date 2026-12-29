from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from sqlalchemy import func
from Source.extensions import db
from Source.db_models import CategoryDB, TransactionDB, BudgetDB

budget_bp = Blueprint("budget", __name__, url_prefix="/budget")

def _calculate_spent(year: int, month: int, category_id: int | None = None) -> float:
    """Calculate total Expense spend for a month (1-12) or whole year (month=0), optionally filtered by category."""
    if month == 0:
        start_date = date(year, 1, 1)
        end_date = date(year + 1, 1, 1)
    else:
        start_date = date(year, month, 1)
        end_date = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)

    query = db.session.query(func.coalesce(func.sum(TransactionDB.amount), 0.0)).filter(
        TransactionDB.transaction_type == "Expense",
        TransactionDB.transaction_date >= start_date,
        TransactionDB.transaction_date < end_date,
    )
    if category_id is not None:
        query = query.filter(TransactionDB.category_id == category_id)

    return round(float(query.scalar()), 2)

@budget_bp.route("/", methods=["GET"])
@login_required
def view_budgets():
    today = date.today()
    expense_categories = CategoryDB.query.filter_by(category_type="Expense").order_by(CategoryDB.name).all()

    # 1. Overall Budgets (category_id IS NULL)
    overall_rows = (
        BudgetDB.query
        .filter(BudgetDB.category_id.is_(None))
        .order_by(BudgetDB.year.desc(), BudgetDB.month.desc())
        .all()
    )
    overall_budgets = []
    for b in overall_rows:
        spent = _calculate_spent(b.year, b.month, category_id=None)
        percent = round((spent / b.limit_amount) * 100, 1) if b.limit_amount > 0 else 0
        overall_budgets.append({
            "id": b.id,
            "period_type": "Yearly" if b.month == 0 else "Monthly",
            "period_label": f"{b.year} (Full Year)" if b.month == 0 else f"{b.year}-{b.month:02d}",
            "year": b.year,
            "month": b.month,
            "limit": b.limit_amount,
            "spent": spent,
            "remaining": round(b.limit_amount - spent, 2),
            "percent": min(percent, 100),
            "raw_percent": percent,
            "is_over": spent > b.limit_amount,
        })

    # 2. Category-wise Monthly Budgets (category_id IS NOT NULL)
    category_rows = (
        BudgetDB.query
        .filter(BudgetDB.category_id.isnot(None))
        .order_by(BudgetDB.year.desc(), BudgetDB.month.desc())
        .all()
    )
    category_budgets = []
    for b in category_rows:
        spent = _calculate_spent(b.year, b.month, category_id=b.category_id)
        percent = round((spent / b.limit_amount) * 100, 1) if b.limit_amount > 0 else 0
        category_budgets.append({
            "id": b.id,
            "category_id": b.category_id,
            "category_name": b.category.name,
            "period_label": f"{b.year}-{b.month:02d}",
            "year": b.year,
            "month": b.month,
            "limit": b.limit_amount,
            "spent": spent,
            "remaining": round(b.limit_amount - spent, 2),
            "percent": min(percent, 100),
            "raw_percent": percent,
            "is_over": spent > b.limit_amount,
        })

    return render_template(
        "budget.html",
        overall_budgets=overall_budgets,
        category_budgets=category_budgets,
        categories=expense_categories,
        default_year=today.year,
        default_month=today.month,
    )

# ADD Overall Monthly/Yearly Budget
@budget_bp.route("/add-total", methods=["POST"])
@login_required
def add_total_budget():
    period_type = request.form.get("period_type", "monthly")
    year = request.form.get("year", type=int)
    month = 0 if period_type == "yearly" else request.form.get("month", type=int)
    limit_amount = request.form.get("limit_amount", type=float)

    if not year or limit_amount is None or limit_amount <= 0 or (period_type == "monthly" and not (1 <= (month or 0) <= 12)):
        flash("Please enter valid year, month, and positive budget limit.", "danger")
        return redirect(url_for("budget.view_budgets"))

    existing = BudgetDB.query.filter(
        BudgetDB.category_id.is_(None),
        BudgetDB.year == year,
        BudgetDB.month == month
    ).first()

    if existing:
        existing.limit_amount = limit_amount
        flash("Existing overall budget updated!", "info")
    else:
        db.session.add(BudgetDB(category_id=None, year=year, month=month, limit_amount=limit_amount))
        flash("Overall budget added successfully!", "success")

    db.session.commit()
    return redirect(url_for("budget.view_budgets"))

# ADD Category-wise Monthly Budget
@budget_bp.route("/add-category", methods=["POST"])
@login_required
def add_category_budget():
    category_id = request.form.get("category_id", type=int)
    year = request.form.get("year", type=int)
    month = request.form.get("month", type=int)
    limit_amount = request.form.get("limit_amount", type=float)

    if not category_id or not year or not (1 <= (month or 0) <= 12) or not limit_amount or limit_amount <= 0:
        flash("Please select a category and enter valid year, month, and positive limit.", "danger")
        return redirect(url_for("budget.view_budgets"))

    existing = BudgetDB.query.filter_by(category_id=category_id, year=year, month=month).first()
    if existing:
        existing.limit_amount = limit_amount
        flash("Existing category budget updated!", "info")
    else:
        db.session.add(BudgetDB(category_id=category_id, year=year, month=month, limit_amount=limit_amount))
        flash("Category budget added successfully!", "success")

    db.session.commit()
    return redirect(url_for("budget.view_budgets"))

# EDIT Budget Limit (Works for both Overall and Category budgets)
@budget_bp.route("/edit/<int:budget_id>", methods=["POST"])
@login_required
def edit_budget(budget_id):
    budget = db.session.get(BudgetDB, budget_id)
    new_limit = request.form.get("limit_amount", type=float)

    if not budget or not new_limit or new_limit <= 0:
        flash("Invalid budget or limit amount.", "danger")
        return redirect(url_for("budget.view_budgets"))

    budget.limit_amount = new_limit
    db.session.commit()
    flash("Budget limit updated successfully!", "success")
    return redirect(url_for("budget.view_budgets"))

# DELETE Budget (Works for both Overall and Category budgets)
@budget_bp.route("/delete/<int:budget_id>", methods=["POST"])
@login_required
def delete_budget(budget_id):
    budget = db.session.get(BudgetDB, budget_id)
    if budget:
        db.session.delete(budget)
        db.session.commit()
        flash("Budget deleted.", "info")
    return redirect(url_for("budget.view_budgets"))
