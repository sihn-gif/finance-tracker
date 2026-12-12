"""Data model: User, Category, Transaction, Budget.

Money is stored as an integer number of VND (no float rounding errors).
Each User owns isolated Transaction, Budget, and custom Category rows.
Default categories have user_id = None and are shared read-only across accounts.
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)


class Category(db.Model):
    __table_args__ = (db.UniqueConstraint("user_id", "name"),)

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    type = db.Column(db.String(10), nullable=False)  # "income" or "expense"
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)


class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Integer, nullable=False)  # always > 0
    date = db.Column(db.Date, nullable=False)
    note = db.Column(db.String(200), default="")
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    category = db.relationship("Category")


class Budget(db.Model):
    __table_args__ = (db.UniqueConstraint("user_id", "category_id", "month"),)

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=False)
    month = db.Column(db.String(7), nullable=False)  # "YYYY-MM"
    limit_amount = db.Column(db.Integer, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    category = db.relationship("Category")


class PiggySaving(db.Model):
    """Quỹ Heo Bích — khoản tiền tiết kiệm tích luỹ riêng của từng tài khoản."""
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date, nullable=False)
    note = db.Column(db.String(120), default="")
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)

