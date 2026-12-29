import time
from datetime import datetime, timezone
from flask import Blueprint, jsonify
from Source.scheduler import scheduler

health_bp = Blueprint("health", __name__, url_prefix="/api")
START_TIME = time.time()

@health_bp.route("/health", methods=["GET"])
def health_check():
    uptime_seconds = round(time.time() - START_TIME, 2)
    return jsonify({
        "status": "healthy",
        "uptime_seconds": uptime_seconds,
        "scheduler_running": scheduler.running,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }), 200
