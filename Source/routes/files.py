import csv
import io
import os
from datetime import date, datetime
from pathlib import Path
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, session
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from Source.extensions import db
from Source.db_models import CategoryDB, TransactionDB

files_bp = Blueprint("files", __name__)

ALLOWED_EXTENSIONS = {"csv"}
UPLOAD_FOLDER = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)

def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def _parse_csv_rows(file_path: Path) -> tuple[list[dict], list[str]]:
    """Read and validate CSV rows into clean dictionaries + list of skipped row errors."""
    valid_rows = []
    errors = []

    with file_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, start=2):
            try:
                amount = float(row["amount"])
                if amount <= 0:
                    raise ValueError("Amount must be greater than 0")

                category = row["category"].strip()
                if not category:
                    raise ValueError("Category cannot be empty")

                tx_type = row["transaction_type"].strip()
                if tx_type not in ("Income", "Expense"):
                    raise ValueError(f"Invalid type '{tx_type}'")

                raw_date = row.get("date", "").strip()
                tx_date = date.fromisoformat(raw_date) if raw_date else date.today()

                valid_rows.append({
                    "amount": round(amount, 2),
                    "category": category,
                    "transaction_type": tx_type,
                    "description": row.get("description", "").strip(),
                    "date": tx_date.isoformat(),
                })
            except Exception as e:
                errors.append(f"Row {row_num}: {e}")

    return valid_rows, errors

# 1. GET/POST /import -> Upload CSV & Preview First 5 Rows
@files_bp.route("/import", methods=["GET", "POST"])
@login_required
def import_page():
    if request.method == "POST":
        uploaded_file = request.files.get("file")

        if not uploaded_file or uploaded_file.filename == "":
            flash("Please select a CSV file to upload.", "danger")
            return redirect(url_for("files.import_page"))

        if not _allowed_file(uploaded_file.filename):
            flash("Invalid file type. Only .csv files are allowed.", "danger")
            return redirect(url_for("files.import_page"))

        # Save securely using secure_filename
        safe_name = secure_filename(uploaded_file.filename)
        saved_path = UPLOAD_FOLDER / safe_name
        uploaded_file.save(saved_path)

        valid_rows, errors = _parse_csv_rows(saved_path)
        if not valid_rows:
            flash("No valid transactions found in the uploaded CSV.", "warning")
            return redirect(url_for("files.import_page"))

        # Store saved filename in session for the Confirm Import step
        session["pending_csv_file"] = safe_name

        return render_template(
            "import.html",
            preview_rows=valid_rows[:5],        # First 5 rows preview
            total_valid=len(valid_rows),
            skipped_errors=errors,
            filename=safe_name,
        )

    return render_template("import.html", preview_rows=None)

# 2.1 POST /import/confirm -> Save Validated Rows Into MySQL
@files_bp.route("/import/confirm", methods=["POST"])
@login_required
def confirm_import():
    safe_name = session.pop("pending_csv_file", None)
    if not safe_name:
        flash("No pending CSV upload found. Please upload again.", "warning")
        return redirect(url_for("files.import_page"))

    saved_path = UPLOAD_FOLDER / safe_name
    if not saved_path.exists():
        flash("Uploaded file expired. Please upload again.", "danger")
        return redirect(url_for("files.import_page"))

    valid_rows, _ = _parse_csv_rows(saved_path)
    inserted = 0

    for item in valid_rows:
        cat_obj = CategoryDB.query.filter_by(name=item["category"]).first()
        if not cat_obj:
            cat_obj = CategoryDB(
                name=item["category"],
                category_type=item["transaction_type"],
                description=f"{item['category']} {item['transaction_type'].lower()} category",
            )
            db.session.add(cat_obj)
            db.session.flush()
        elif cat_obj.category_type != item["transaction_type"]:
            continue  # Skip type mismatch

        db.session.add(TransactionDB(
             user_id=current_user.id,
            amount=item["amount"],
            category_id=cat_obj.id,
            transaction_type=item["transaction_type"],
            description=item["description"],
            transaction_date=date.fromisoformat(item["date"]),
        ))
        inserted += 1

    db.session.commit()
    saved_path.unlink(missing_ok=True)  # Clean up temp upload

    flash(f"Successfully imported {inserted} transactions into the database!", "success")
    return redirect(url_for("transactions.list_transactions"))

# Helper: Query filtered transactions for CSV & PDF exports
def _get_filtered_transactions():
    tx_type = request.args.get("type", "").strip()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    query = TransactionDB.query.filter_by(user_id=current_user.id).order_by(TransactionDB.transaction_date.desc())

    if tx_type in ("Income", "Expense"):
        query = query.filter(TransactionDB.transaction_type == tx_type)
    if start_date:
        query = query.filter(TransactionDB.transaction_date >= date.fromisoformat(start_date))
    if end_date:
        query = query.filter(TransactionDB.transaction_date <= date.fromisoformat(end_date))

    return query.all()
# 3. GET /export -> Export Options Page
@files_bp.route("/export", methods=["GET"])
@login_required
def export_page():
    return render_template("export.html")

# 3.1 GET /export/csv -> Filtered CSV Download
@files_bp.route("/export/csv", methods=["GET"])
@login_required
def export_csv():
    transactions = _get_filtered_transactions()

    text_buffer = io.StringIO()
    writer = csv.DictWriter(
        text_buffer,
        fieldnames=["id", "date", "category", "transaction_type", "amount", "description"],
    )
    writer.writeheader()
    for tx in transactions:
        writer.writerow({
            "id": tx.id,
            "date": tx.transaction_date.isoformat(),
            "category": tx.category.name,
            "transaction_type": tx.transaction_type,
            "amount": f"{tx.amount:.2f}",
            "description": tx.description or "",
        })

    byte_buffer = io.BytesIO(text_buffer.getvalue().encode("utf-8"))
    byte_buffer.seek(0)

    return send_file(
        byte_buffer,
        mimetype="text/csv",
        as_attachment=True,
        download_name=f"transactions_export_{date.today().isoformat()}.csv",
    )

# 3.2 GET /export/pdf -> Bonus ReportLab PDF Summary Report
@files_bp.route("/export/pdf", methods=["GET"])
@login_required
def export_pdf():
    transactions = _get_filtered_transactions()

    pdf_buffer = io.BytesIO()
    c = canvas.Canvas(pdf_buffer, pagesize=letter)
    width, height = letter

    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "Personal Finance Tracker - Transaction Report")
    c.setFont("Helvetica", 10)
    c.drawString(50, height - 68, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')} | Total Records: {len(transactions)}")

    # Table Column Headers
    y = height - 105
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Date")
    c.drawString(130, y, "Category")
    c.drawString(240, y, "Type")
    c.drawString(320, y, "Amount (Rs.)")
    c.drawString(410, y, "Description")
    c.line(50, y - 5, 560, y - 5)

    # Rows
    y -= 22
    c.setFont("Helvetica", 9)
    total_income = 0.0
    total_expense = 0.0

    for tx in transactions:
        if y < 70:  # Start new page if near bottom
            c.showPage()
            y = height - 50
            c.setFont("Helvetica", 9)

        if tx.transaction_type == "Income":
            total_income += tx.amount
        else:
            total_expense += tx.amount

        c.drawString(50, y, tx.transaction_date.isoformat())
        c.drawString(130, y, tx.category.name[:16])
        c.drawString(240, y, tx.transaction_type)
        c.drawString(320, y, f"{tx.amount:,.2f}")
        c.drawString(410, y, (tx.description or "-")[:25])
        y -= 18

    # Totals Footer
    y -= 12
    c.line(50, y + 8, 560, y + 8)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y - 8, f"Total Income: Rs.{total_income:,.2f}   |   Total Expense: Rs.{total_expense:,.2f}   |   Net: Rs.{total_income - total_expense:,.2f}")

    c.save()
    pdf_buffer.seek(0)

    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"finance_report_{date.today().isoformat()}.pdf",
    )
