
from datetime import date
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user

from Source.extensions import db
from Source.db_models import CategoryDB, TransactionDB


api_bp = Blueprint("api", __name__, url_prefix="/api/transactions")


def _serialize_transaction(tx: TransactionDB) -> dict:
    """Convert a TransactionDB row into a JSON-friendly dictionary."""
    return {
        "id": tx.id,
        "amount": tx.amount,
        "category": tx.category.name,
        "transaction_type": tx.transaction_type,
        "description": tx.description,
        "transaction_date": tx.transaction_date.isoformat(),
    }


# 1. GET /api/transactions
# Fetch only the logged-in user's transactions

@api_bp.route("", methods=["GET"])
@api_bp.route("/", methods=["GET"])
@login_required
def get_transactions():

    txs = (
        TransactionDB.query
        .filter_by(user_id=current_user.id)
        .order_by(TransactionDB.transaction_date.desc())
        .all()
    )

    return jsonify([
        _serialize_transaction(tx) for tx in txs
    ]), 200


# 2. POST /api/transactions
# Create a transaction for the logged-in user

@api_bp.route("", methods=["POST"])
@api_bp.route("/", methods=["POST"])
@login_required
def create_transaction():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    # Check required fields
    required_fields = ["amount", "category", "transaction_type"]

    missing = [
        field for field in required_fields
        if field not in data
    ]

    if missing:
        return jsonify({
            "error": f"Missing required fields: {', '.join(missing)}"
        }), 400

    # Validate amount
    amount = data.get("amount")

    if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
        return jsonify({
            "error": "Amount must be a positive number"
        }), 400

    # Validate transaction type
    tx_type = str(data.get("transaction_type", "")).strip()

    if tx_type not in ("Income", "Expense"):
        return jsonify({
            "error": "transaction_type must be 'Income' or 'Expense'"
        }), 400

    # Validate category name
    cat_name = str(data.get("category", "")).strip()

    if not cat_name:
        return jsonify({
            "error": "Category name cannot be empty"
        }), 400

    # Validate date
    raw_date = data.get("transaction_date")

    try:
        tx_date = date.fromisoformat(raw_date) if raw_date else date.today()
    except (ValueError, TypeError):
        return jsonify({
            "error": "transaction_date must be YYYY-MM-DD"
        }), 400

    if tx_date > date.today():
        return jsonify({
            "error": "Future transaction dates are not allowed"
        }), 400

    # Find existing category or create it
    category_obj = CategoryDB.query.filter_by(
        name=cat_name
    ).first()

    if not category_obj:
        category_obj = CategoryDB(
            name=cat_name,
            category_type=tx_type,
            description=f"{cat_name} {tx_type.lower()} category",
        )

        db.session.add(category_obj)
        db.session.flush()

    elif category_obj.category_type != tx_type:
        return jsonify({
            "error": (
                f"Category '{cat_name}' is registered as "
                f"'{category_obj.category_type}', not '{tx_type}'"
            )
        }), 400

    # Create transaction for current user
    new_tx = TransactionDB(
        user_id=current_user.id,
        amount=float(amount),
        category_id=category_obj.id,
        transaction_type=tx_type,
        description=str(data.get("description", "")).strip(),
        transaction_date=tx_date,
    )

    db.session.add(new_tx)
    db.session.commit()

    return jsonify({
        "message": "Transaction created successfully",
        "transaction": _serialize_transaction(new_tx),
    }), 201


# 3. DELETE /api/transactions/<id>
# Delete only the logged-in user's transaction

@api_bp.route("/<int:tx_id>", methods=["DELETE"])
@login_required
def delete_transaction(tx_id):

    tx = TransactionDB.query.filter_by(
        id=tx_id,
        user_id=current_user.id
    ).first()

    if not tx:
        return jsonify({
            "error": "Transaction not found"
        }), 404

    db.session.delete(tx)
    db.session.commit()

    return jsonify({
        "message": f"Transaction {tx_id} deleted successfully"
    }), 200
