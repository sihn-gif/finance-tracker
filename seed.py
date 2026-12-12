"""Tạo dữ liệu mẫu cho tài khoản demo (demo / 1234): python seed.py"""
import random
from datetime import date, timedelta

from app import create_app, services
from app.models import Category, Transaction, User, db

random.seed(42)
app = create_app()

with app.app_context():
    demo_user = User.query.filter_by(username="demo").first()
    if demo_user is None:
        demo_user = services.register_user("demo", "1234")
    Transaction.query.filter_by(user_id=demo_user.id).delete()
    db.session.commit()

    cats = {c.name: c.id for c in Category.query.filter_by(user_id=None).all()}
    today = date.today()
    for months_ago in range(3):
        first = (today.replace(day=1) - timedelta(days=30 * months_ago)).replace(day=1)
        services.add_transaction(12_000_000, first.isoformat(), cats["Lương"], "Lương tháng", user_id=demo_user.id)
        for _ in range(random.randint(25, 35)):
            name = random.choice(["Ăn uống"] * 5 + ["Đi lại"] * 3 + ["Giải trí", "Học tập", "Khác"])
            amount = random.randrange(20_000, 300_000, 5_000)
            day = first + timedelta(days=random.randint(0, 27))
            if day <= today:
                services.add_transaction(amount, day.isoformat(), cats[name], "Dữ liệu mẫu", user_id=demo_user.id)
        services.add_transaction(3_000_000, first.isoformat(), cats["Nhà ở"], "Tiền phòng", user_id=demo_user.id)
    print("Đã tạo dữ liệu mẫu cho tài khoản: demo / mật khẩu: 1234")
