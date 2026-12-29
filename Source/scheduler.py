import os
import smtplib
import ssl
from datetime import date, datetime
from email.message import EmailMessage
from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy import func

from Source.extensions import db
from Source.db_models import BudgetDB, TransactionDB

load_dotenv()

scheduler = BackgroundScheduler()

def send_budget_alert_email(to_email: str, label_name: str, spent: float, limit: float, period_label: str) -> bool:
    """Send a real budget alert email via SMTP with TLS encryption."""
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    smtp_user = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")

    if not smtp_user or not smtp_password:
        print("[EMAIL WARNING] SMTP_USERNAME or SMTP_PASSWORD missing in .env. Skipping real email send.")
        return False

    over_by = spent - limit

    msg = EmailMessage()
    msg["Subject"] = f"[Budget Alert] {label_name} exceeded limit ({period_label})"
    msg["From"] = smtp_user
    msg["To"] = to_email

    # Plain-text version
    msg.set_content(
        f"Hello,\n\n"
        f"Your '{label_name}' spending for {period_label} has reached Rs.{spent:,.2f}, "
        f"exceeding your budget limit of Rs.{limit:,.2f} by Rs.{over_by:,.2f}.\n\n"
        f"- Personal Finance Tracker"
    )

    # Clean HTML version
    msg.add_alternative(f"""\
    <html>
      <body style="font-family: Arial, sans-serif; color: #1e293b;">
        <h3 style="color: #dc2626;">Budget Limit Exceeded Alert</h3>
        <p>Your spending for <strong>{label_name}</strong> ({period_label}) has crossed your configured limit:</p>
        <ul>
          <li><strong>Total Spent:</strong> Rs.{spent:,.2f}</li>
          <li><strong>Budget Limit:</strong> Rs.{limit:,.2f}</li>
          <li><strong>Over By:</strong> <span style="color: #dc2626;">Rs.{over_by:,.2f}</span></li>
        </ul>
        <p style="font-size: 12px; color: #64748b;">Sent automatically by Personal Finance Tracker</p>
      </body>
    </html>
    """, subtype="html")

    try:
        context = ssl.create_default_context()
        if smtp_port == 465:
            # Direct SSL connection (often works when port 587 is blocked by Wi-Fi/firewall)
            with smtplib.SMTP_SSL(smtp_server, smtp_port, context=context, timeout=15) as server:
                server.login(smtp_user, smtp_password)
                server.send_message(msg)
        else:
            # Standard TLS connection on port 587
            with smtplib.SMTP(smtp_server, smtp_port, timeout=15) as server:
                server.ehlo()
                server.starttls(context=context)
                server.ehlo()
                server.login(smtp_user, smtp_password)
                server.send_message(msg)

        print(f"[EMAIL SENT] Alert delivered to {to_email} for '{label_name}' ({period_label}).")
        return True

    except smtplib.SMTPAuthenticationError:
        print("[EMAIL ERROR] SMTP Authentication failed. Check SMTP_USERNAME and App Password in .env.")
    except Exception as e:
        print(f"[EMAIL ERROR] Failed to send alert email: {e}")

    return False


def run_daily_budget_summary(app):
    """Background job: check all Overall and Category budgets and email alerts if exceeded."""
    with app.app_context():
        today = date.today()
        year, month = today.year, today.month
        recipient = os.getenv("ALERT_RECIPIENT_EMAIL") or os.getenv("SMTP_USERNAME")

        budgets = BudgetDB.query.filter(
            BudgetDB.year == year,
            BudgetDB.month.in_([month, 0])  # Checks both current month & full-year budgets
        ).all()

        print(f"\n[SCHEDULER - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Daily Budget Check:")
        if not budgets:
            print("  No budgets configured for this period.\n")
            return

        for b in budgets:
            if b.month == 0:
                start_date = date(year, 1, 1)
                end_date = date(year + 1, 1, 1)
                period_label = f"{year} (Full Year)"
            else:
                start_date = date(year, month, 1)
                end_date = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
                period_label = f"{year}-{month:02d}"

            query = db.session.query(func.coalesce(func.sum(TransactionDB.amount), 0.0)).filter(
                TransactionDB.transaction_type == "Expense",
                TransactionDB.transaction_date >= start_date,
                TransactionDB.transaction_date < end_date,
            )

            if b.category_id is not None:
                query = query.filter(TransactionDB.category_id == b.category_id)
                label_name = b.category.name
            else:
                label_name = "Overall Budget"

            spent_val = float(query.scalar())
            status = "OVER BUDGET" if spent_val > b.limit_amount else "OK"
            print(f"  - {label_name} ({period_label}): Rs.{spent_val:,.2f} / Rs.{b.limit_amount:,.2f} [{status}]")

            if spent_val > b.limit_amount and recipient:
                send_budget_alert_email(
                    to_email=recipient,
                    label_name=label_name,
                    spent=spent_val,
                    limit=b.limit_amount,
                    period_label=period_label,
                )


def start_scheduler(app):
    """Start APScheduler on Flask startup without duplicating jobs in debug reloader."""
    if not scheduler.running:
        scheduler.add_job(
            func=run_daily_budget_summary,
            trigger="cron",
            hour=9,
            minute=0,
            args=[app],
            id="daily_budget_summary",
            replace_existing=True,
        )
        scheduler.start()
        print("[SCHEDULER] APScheduler started on startup (Daily Budget Summary scheduled).")
        run_daily_budget_summary(app)
