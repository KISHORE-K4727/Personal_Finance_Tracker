
import os
import smtplib
import ssl
from datetime import date, datetime
from email.message import EmailMessage

from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy import func

from Source.extensions import db
from Source.db_models import BudgetDB, TransactionDB, UserDB

load_dotenv()

scheduler = BackgroundScheduler()


def send_budget_alert_email(
    to_email: str,
    label_name: str,
    spent: float,
    limit: float,
    period_label: str
) -> bool:

    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    smtp_user = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")

    if not smtp_user or not smtp_password:
        print("[EMAIL WARNING] SMTP credentials missing.")
        return False

    over_by = spent - limit

    msg = EmailMessage()
    msg["Subject"] = (
        f"[Budget Alert] {label_name} exceeded limit ({period_label})"
    )
    msg["From"] = smtp_user
    msg["To"] = to_email

    msg.set_content(
        f"Hello,\n\n"
        f"Your '{label_name}' spending for {period_label} "
        f"has reached Rs.{spent:,.2f}, exceeding your budget "
        f"limit of Rs.{limit:,.2f} by Rs.{over_by:,.2f}.\n\n"
        f"- Personal Finance Tracker"
    )

    msg.add_alternative(f"""\
    <html>
      <body style="font-family: Arial, sans-serif; color: #1e293b;">
        <h3 style="color: #dc2626;">Budget Limit Exceeded Alert</h3>
        <p>Your spending for <strong>{label_name}</strong>
        ({period_label}) has crossed your configured limit:</p>
        <ul>
          <li><strong>Total Spent:</strong> Rs.{spent:,.2f}</li>
          <li><strong>Budget Limit:</strong> Rs.{limit:,.2f}</li>
          <li><strong>Over By:</strong> Rs.{over_by:,.2f}</li>
        </ul>
        <p style="font-size: 12px; color: #64748b;">
          Sent automatically by Personal Finance Tracker
        </p>
      </body>
    </html>
    """, subtype="html")

    try:
        context = ssl.create_default_context()

        if smtp_port == 465:
            with smtplib.SMTP_SSL(
                smtp_server, smtp_port,
                context=context, timeout=15
            ) as server:
                server.login(smtp_user, smtp_password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(
                smtp_server, smtp_port, timeout=15
            ) as server:
                server.ehlo()
                server.starttls(context=context)
                server.ehlo()
                server.login(smtp_user, smtp_password)
                server.send_message(msg)

        print(f"[EMAIL SENT] Alert delivered to {to_email}.")
        return True

    except smtplib.SMTPAuthenticationError:
        print("[EMAIL ERROR] SMTP authentication failed.")
    except Exception as e:
        print(f"[EMAIL ERROR] Failed to send alert: {e}")

    return False


def run_daily_budget_summary(app):
    """Send only one successful alert per budget record."""

    with app.app_context():

        today = date.today()
        year = today.year
        month = today.month

        users = UserDB.query.all()

        print(
            f"\n[SCHEDULER - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
            "Daily Budget Check:"
        )

        for user in users:

            print(f"\nChecking user: {user.username}")

            budgets = BudgetDB.query.filter(
                BudgetDB.user_id == user.id,
                BudgetDB.year == year,
                BudgetDB.month.in_([month, 0])
            ).all()

            for b in budgets:

                # Skip budgets that already sent an alert
                if b.alert_sent:
                    print(
                        f"  [SKIPPED] Budget ID {b.id}: "
                        "alert already sent."
                    )
                    continue

                # Determine budget period
                if b.month == 0:
                    start_date = date(year, 1, 1)
                    end_date = date(year + 1, 1, 1)
                    period_label = f"{year} (Full Year)"
                else:
                    start_date = date(year, month, 1)

                    end_date = (
                        date(year + 1, 1, 1)
                        if month == 12
                        else date(year, month + 1, 1)
                    )

                    period_label = f"{year}-{month:02d}"

                # Calculate this user's expenses
                query = db.session.query(
                    func.coalesce(
                        func.sum(TransactionDB.amount), 0.0
                    )
                ).filter(
                    TransactionDB.user_id == user.id,
                    TransactionDB.transaction_type == "Expense",
                    TransactionDB.transaction_date >= start_date,
                    TransactionDB.transaction_date < end_date,
                )

                if b.category_id is not None:
                    query = query.filter(
                        TransactionDB.category_id == b.category_id
                    )
                    label_name = b.category.name
                else:
                    label_name = "Overall Budget"

                spent_val = float(query.scalar())

                status = (
                    "OVER BUDGET"
                    if spent_val > b.limit_amount
                    else "OK"
                )

                print(
                    f"  - {label_name} ({period_label}): "
                    f"Rs.{spent_val:,.2f} / "
                    f"Rs.{b.limit_amount:,.2f} [{status}]"
                )

                # Send only if the budget is exceeded
                if spent_val > b.limit_amount and user.email:

                    email_sent = send_budget_alert_email(
                        to_email=user.email,
                        label_name=label_name,
                        spent=spent_val,
                        limit=b.limit_amount,
                        period_label=period_label,
                    )

                    # Mark as sent only after successful SMTP delivery
                    if email_sent:
                        b.alert_sent = True
                        db.session.commit()
                        print(
                            f"  [RECORDED] Alert sent for budget ID {b.id}."
                        )


def start_scheduler(app):
    """Start APScheduler without running the job immediately."""

    if not scheduler.running:

        scheduler.add_job(
            func=run_daily_budget_summary,
            trigger="cron",
            hour=9,
            minute=0,
            args=[app],
            id="daily_budget_summary",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )

        scheduler.start()
        run_daily_budget_summary(app)
        print(
            "[SCHEDULER] Started. "
            "Daily budget check scheduled for 09:00."
        )
