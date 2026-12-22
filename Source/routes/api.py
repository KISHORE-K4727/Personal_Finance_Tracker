from datetime import date
from flask import Blueprint, jsonify, request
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

# 1. GET /api/transactions -> Fetch all transactions (Status 200)
@api_bp.route("", methods=["GET"])
@api_bp.route("/", methods=["GET"])
def get_transactions():
    transactions = (
        TransactionDB.query
        .order_by(TransactionDB.transaction_date.desc(), TransactionDB.id.desc())
        .all()
    )
    return jsonify([_serialize_transaction(tx) for tx in transactions]), 200

# 2. POST /api/transactions -> Create a new transaction (Status 201 or 400)
@api_bp.route("", methods=["POST"])
@api_bp.route("/", methods=["POST"])
def create_transaction():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    # Check required fields
    required_fields = ["amount", "category", "transaction_type"]
    missing = [field for field in required_fields if field not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    # Validate amount
    amount = data.get("amount")
    if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
        return jsonify({"error": "Amount must be a positive number"}), 400

    # Validate transaction_type
    tx_type = str(data.get("transaction_type", "")).strip()
    if tx_type not in ("Income", "Expense"):
        return jsonify({"error": "transaction_type must be 'Income' or 'Expense'"}), 400

    # Validate category name
    cat_name = str(data.get("category", "")).strip()
    if not cat_name:
        return jsonify({"error": "Category name cannot be empty"}), 400

    # Validate date (defaults to today if omitted)
    raw_date = data.get("transaction_date")
    try:
        tx_date = date.fromisoformat(raw_date) if raw_date else date.today()
    except ValueError:
        return jsonify({"error": "transaction_date must be YYYY-MM-DD"}), 400

    # Find existing category or create it
    category_obj = CategoryDB.query.filter_by(name=cat_name).first()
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
            "error": f"Category '{cat_name}' is registered as '{category_obj.category_type}', not '{tx_type}'"
        }), 400

    # Insert transaction into MySQL
    new_tx = TransactionDB(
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

# 3. DELETE /api/transactions/<id> -> Delete a transaction (Status 200 or 404)
@api_bp.route("/<int:tx_id>", methods=["DELETE"])
def delete_transaction(tx_id):
    tx = db.session.get(TransactionDB, tx_id)
    if not tx:
        return jsonify({"error": f"Transaction with id {tx_id} not found"}), 404

    db.session.delete(tx)
    db.session.commit()
    return jsonify({"message": f"Transaction {tx_id} deleted successfully"}), 200


