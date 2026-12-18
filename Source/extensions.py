
"""from flask_sqlalchemy import SQLAlchemy

from .database import Base

# Reuse the existing SQLAlchemy declarative base
db = SQLAlchemy(model_class=Base)"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
