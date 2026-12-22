from flask import Blueprint, render_template
from flask_login import login_required
from Source.db_models import TransactionDB

transactions_bp = Blueprint("transactions", __name__, url_prefix="/transactions")

@transactions_bp.route("/")
@login_required
def list_transactions():
    # Fetch all real DB rows ordered newest first
    all_transactions = (
        TransactionDB.query
        .order_by(TransactionDB.transaction_date.desc(), TransactionDB.id.desc())
        .all()
    )
    return render_template("transactions.html", transactions=all_transactions)
