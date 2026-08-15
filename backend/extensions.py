"""
Shared Flask extensions.
"""

from flask_sqlalchemy import SQLAlchemy

# Single SQLAlchemy instance shared across the app.
db = SQLAlchemy()
