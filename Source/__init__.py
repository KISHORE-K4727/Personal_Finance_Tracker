import os
from flask import Flask, redirect, url_for, jsonify, request
from Source.config import config_by_name
from Source.extensions import db, login_manager, csrf
from Source.scheduler import start_scheduler

def create_app(config_name="dev"):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Initialize Flask-SQLAlchemy
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
        # Register Blueprints
    from Source.routes.auth import auth_bp
    from Source.routes.transactions import transactions_bp
    from Source.routes.budget import budget_bp
    from Source.routes.api import api_bp
    from Source.routes.dashboard import dashboard_bp
    from Source.routes.files import files_bp
    from Source.routes.health import health_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(budget_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(files_bp)
    app.register_blueprint(health_bp)

        # Exempt JSON REST API from HTML form CSRF checks
    csrf.exempt(api_bp)
    csrf.exempt(health_bp)
      # Creates the new 'users' table in MySQL if it doesn't exist yet
    with app.app_context():
     from Source import db_models  
     db.create_all()
    if not app.testing and (not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true"):
      start_scheduler(app)

    # Global Error Handlers
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"error": "Bad Request", "details": str(error)}), 400

    @app.errorhandler(404)
    def not_found(error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "API endpoint or resource not found"}), 404
        return "404 - Page Not Found", 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"error": "HTTP method not allowed for this endpoint"}), 405

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({"error": "Internal server error"}), 500

    @app.route("/")
    def home():
        return redirect(url_for("transactions.list_transactions"))

    return app
