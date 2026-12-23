
"""from flask_sqlalchemy import SQLAlchemy

from .database import Base

# Reuse the existing SQLAlchemy declarative base
db = SQLAlchemy(model_class=Base)"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()

# Redirects unauthenticated users to the login page automatically
login_manager.login_view = "auth.login"
#login_manager.login_message = "Please log in to access your finance tracker."
login_manager.login_message_category = "warning"

from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect()