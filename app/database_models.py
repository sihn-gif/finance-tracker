"""Cấu trúc bảng dữ liệu SQLite: User (Tài khoản), Category (Danh mục), Transaction (Giao dịch).

Tiền tệ luôn lưu ở dạng số nguyên VNĐ (Integer > 0) để không bị sai số thập phân.
Mỗi tài khoản (User) sở hữu dữ liệu giao dịch và danh mục tự thêm hoàn toàn riêng biệt.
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
    type = db.Column(db.String(10), nullable=False)  # "income" hoặc "expense"
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)


class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date, nullable=False)
    note = db.Column(db.String(200), default="")
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    category = db.relationship("Category")
