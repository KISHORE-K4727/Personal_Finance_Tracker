from flask import Flask, redirect, url_for
from Source.config import config_by_name
from Source.extensions import db

def create_app(config_name="dev"):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Initialize Flask-SQLAlchemy
    db.init_app(app)

    # Register Blueprints
    from Source.routes.transactions import transactions_bp
    from Source.routes.budget import budget_bp
    app.register_blueprint(transactions_bp)
    app.register_blueprint(budget_bp)

    @app.route("/")
    def home():
        return redirect(url_for("transactions.list_transactions"))

    return app
