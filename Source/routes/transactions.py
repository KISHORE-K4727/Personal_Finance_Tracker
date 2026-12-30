from datetime import date
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from Source.extensions import db
from Source.db_models import CategoryDB, TransactionDB
from Source.forms import TransactionForm
from Source.currency_service import get_inr_to_usd_rate

transactions_bp = Blueprint("transactions", __name__, url_prefix="/transactions")

@transactions_bp.route("/", methods=["GET", "POST"])
@login_required
def list_transactions():
    form = TransactionForm()

    # Populate dropdown choices for Add-Transaction form
    categories = CategoryDB.query.order_by(CategoryDB.name).all()
    form.category_id.choices = [
        (cat.id, f"{cat.name} ({cat.category_type})") for cat in categories
    ]

    

    # Handle Add-Transaction Form Submission (POST)
    if form.validate_on_submit():

        selected_cat = db.session.get(CategoryDB, form.category_id.data)
        if selected_cat.category_type != form.transaction_type.data:
            flash(
                f"Category '{selected_cat.name}' is for {selected_cat.category_type}, "
                f"not {form.transaction_type.data}.",
                "danger"
            )
        else:
            new_tx = TransactionDB(
                user_id=current_user.id,
                amount=float(form.amount.data),
                category_id=form.category_id.data,
                transaction_type=form.transaction_type.data,
                description=form.description.data.strip() if form.description.data else "",
                transaction_date=form.date.data
            )
            
            db.session.add(new_tx)
            db.session.commit()
            flash("Transaction saved successfully!", "success")
            return redirect(url_for("transactions.list_transactions"))
    
    # --- DAY 17: DYNAMIC QUERY STRING FILTERS & PAGINATION ---
    search_q = request.args.get("search", "").strip()
    selected_category = request.args.get("category", "").strip()
    selected_month = request.args.get("month", "").strip()        # e.g. "2026-12"
    start_date_str = request.args.get("start_date", "").strip()   # e.g. "2026-12-01"
    end_date_str = request.args.get("end_date", "").strip()       # e.g. "2026-12-31"
    page = request.args.get("page", 1, type=int)

    query = TransactionDB.query.join(CategoryDB).filter(TransactionDB.user_id == current_user.id)


    # 1. Search bar filter (matches description or category name)
    if search_q:
        query = query.filter(
            (TransactionDB.description.ilike(f"%{search_q}%")) |
            (CategoryDB.name.ilike(f"%{search_q}%"))
        )

    # 2. Category filter (?category=Food)
    if selected_category:
        query = query.filter(CategoryDB.name == selected_category)

    # 3. Month filter (?month=2026-12)
    if selected_month:
        try:
            year_val, month_val = map(int, selected_month.split("-"))
            month_start = date(year_val, month_val, 1)
            month_end = date(year_val + 1, 1, 1) if month_val == 12 else date(year_val, month_val + 1, 1)
            query = query.filter(
                TransactionDB.transaction_date >= month_start,
                TransactionDB.transaction_date < month_end
            )
        except ValueError:
            pass

    # 4. Date range filter (?start_date=...&end_date=...)
    if start_date_str:
        try:
            query = query.filter(TransactionDB.transaction_date >= date.fromisoformat(start_date_str))
        except ValueError:
            pass

    if end_date_str:
        try:
            query = query.filter(TransactionDB.transaction_date <= date.fromisoformat(end_date_str))
        except ValueError:
            pass

    # Order newest first and paginate (10 rows per page)
    ordered_query = query.order_by(TransactionDB.transaction_date.desc(), TransactionDB.id.desc())
    pagination = ordered_query.paginate(page=page, per_page=10, error_out=False)

    # Calculate totals across all matching filtered rows
    filtered_rows = ordered_query.all()
    rate_info = get_inr_to_usd_rate()
    usd_rate = rate_info["rate"]

    total_expense_inr = sum(tx.amount for tx in filtered_rows if tx.transaction_type == "Expense")
    total_income_inr = sum(tx.amount for tx in filtered_rows if tx.transaction_type == "Income")

    totals = {
        "expense_inr": total_expense_inr,
        "expense_usd": round(total_expense_inr * usd_rate, 2),
        "income_inr": total_income_inr,
        "income_usd": round(total_income_inr * usd_rate, 2),
    }

    # Unique category names for the filter dropdown
    unique_category_names = sorted({cat.name for cat in categories})

    filters = {
        "search": search_q,
        "category": selected_category,
        "month": selected_month,
        "start_date": start_date_str,
        "end_date": end_date_str,
    }

    current_month = date.today().strftime("%Y-%m")
    return render_template(
        "transactions.html",
        transactions=pagination.items,
        pagination=pagination,
        form=form,
        rate_info=rate_info,
        totals=totals,
        category_names=unique_category_names,
        filters=filters,
        current_month=current_month,
    )

@transactions_bp.route("/delete/<int:tx_id>", methods=["POST"])
@login_required
def delete_transaction(tx_id):
    tx = TransactionDB.query.filter_by(id=tx_id, user_id=current_user.id).first()
    if tx:
        db.session.delete(tx)
        db.session.commit()
        flash("Transaction deleted.", "info")
    else:
        flash("Transaction not found.", "warning")
    return redirect(url_for("transactions.list_transactions"))
