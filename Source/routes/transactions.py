
from datetime import date

from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required

from Source.extensions import db
from Source.db_models import CategoryDB, TransactionDB
from Source.forms import TransactionForm
from Source.currency_service import get_inr_to_usd_rate

transactions_bp = Blueprint(
    "transactions",
    __name__,
    url_prefix="/transactions"
)


@transactions_bp.route("/", methods=["GET", "POST"])
@login_required
def list_transactions():
 
    form = TransactionForm()

    # 1. Retrieve categories from database
    categories = CategoryDB.query.order_by(CategoryDB.name).all()

    # 2. Populate dropdown
    form.category_id.choices = [
        (0, "Select Category")
    ] + [
        (cat.id, f"{cat.name} ({cat.category_type})")
        for cat in categories
    ]

    # 3. Set today's date on initial page load
    if not form.is_submitted() and not form.date.data:
        form.date.data = date.today()

    # 4. Validate submitted form
    if form.validate_on_submit():

        selected_cat = db.session.get(
            CategoryDB,
            form.category_id.data
        )

        # 5. Check category and transaction type
        if selected_cat is None:
            flash("Please select a valid category.", "danger")

        elif selected_cat.category_type != form.transaction_type.data:

            flash(
                f"Category '{selected_cat.name}' is for "
                f"{selected_cat.category_type}, not "
                f"{form.transaction_type.data}.",
                "danger"
            )

        else:

            # 6. Create transaction
            new_tx = TransactionDB(
                amount=float(form.amount.data),
                category_id=form.category_id.data,
                transaction_type=form.transaction_type.data,
                description=(
                    form.description.data.strip()
                    if form.description.data else ""
                ),
                transaction_date=form.date.data
            )

            # 7. Save to database
            db.session.add(new_tx)
            db.session.commit()

            # 8. Success message
            flash("Transaction saved successfully!", "success")

            # 9. Redirect
            return redirect(
                url_for("transactions.list_transactions")
            )

    # 10. Retrieve transactions
    all_transactions = (
        TransactionDB.query
        .order_by(
            TransactionDB.transaction_date.desc(),
            TransactionDB.id.desc()
        )
        .all()
    )



    all_transactions = (
        TransactionDB.query
        .order_by(TransactionDB.transaction_date.desc(), TransactionDB.id.desc())
        .all()
    )

    rate_info = get_inr_to_usd_rate()
    usd_rate = rate_info["rate"]

    total_expense_inr = sum(tx.amount for tx in all_transactions if tx.transaction_type == "Expense")
    total_income_inr = sum(tx.amount for tx in all_transactions if tx.transaction_type == "Income")

    totals = {
        "expense_inr": total_expense_inr,
        "expense_usd": round(total_expense_inr * usd_rate, 2),
        "income_inr": total_income_inr,
        "income_usd": round(total_income_inr * usd_rate, 2),
    }

    return render_template(
        "transactions.html",
        transactions=all_transactions,
        form=form,
        rate_info=rate_info,
        totals=totals,
    )

    

@transactions_bp.route("/delete/<int:tx_id>", methods=["POST"])
@login_required
def delete_transaction(tx_id):

    # Find transaction using its ID
    transaction = db.session.get(TransactionDB, tx_id)

    # Check whether transaction exists
    if transaction is None:
        flash("Transaction not found.", "danger")
        return redirect(url_for("transactions.list_transactions"))

    # Delete transaction
    db.session.delete(transaction)
    db.session.commit()

    # Display success message
    flash("Transaction deleted successfully!", "success")

    # Redirect to transaction list
    return redirect(url_for("transactions.list_transactions"))
