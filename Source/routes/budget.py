from flask import Blueprint, render_template
from flask_login import login_required
from Source.db_models import BudgetDB

budget_bp = Blueprint("budget", __name__, url_prefix="/budget")

@budget_bp.route("/")
#@login_required
def view_budgets():
    all_budgets = BudgetDB.query.all()
    return render_template("budget.html", budgets=all_budgets)
