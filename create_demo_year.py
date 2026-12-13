"""Tạo thêm 1 tài khoản demo mới với 12 tháng dữ liệu thu chi: python create_demo_year.py
Mỗi lần chạy sẽ tạo tiếp demo1, demo2, demo3... (mật khẩu: 1234).
"""
import random
from datetime import date, timedelta

from app import create_app, finance_service
from app.database_models import User

app = create_app()


def _next_demo_username():
    idx = 1
    while User.query.filter_by(username=f"demo{idx}").first() is not None:
        idx += 1
    return f"demo{idx}"


with app.app_context():
    username = _next_demo_username()
    password = "1234"
    user = finance_service.register_user(username, password)

    extra_inc = finance_service.add_category("Dạy Thêm", "income", user_id=user.id)
    extra_exp = finance_service.add_category("Mua Sắm", "expense", user_id=user.id)

    cats = {c.name: c.id for c in finance_service.list_categories(user_id=user.id)}
    today = date.today()

    expense_pool = [
        ("Ăn Uống", 35_000, 250_000, "Bữa trưa, cà phê"),
        ("Đi Lại", 20_000, 180_000, "Xăng xe, đặt xe"),
        ("Giải Trí", 60_000, 400_000, "Xem phim, cuối tuần"),
        ("Hoá Đơn", 150_000, 800_000, "Điện, nước, mạng"),
        ("Học Tập", 50_000, 500_000, "Sách, khoá học"),
        ("Mua Sắm", 80_000, 600_000, "Đồ dùng cá nhân"),
    ]

    for months_ago in range(12):
        y, m = today.year, today.month - months_ago
        while m <= 0:
            m += 12
            y -= 1
        first = date(y, m, 1)
        nxt = date(y + 1, 1, 1) if m == 12 else date(y, m + 1, 1)
        days_in_m = (nxt - first).days

        salary = random.randrange(10_000_000, 16_000_000, 500_000)
        finance_service.add_transaction(salary, first.isoformat(), cats["Tiền Lương"], "", user_id=user.id)

        if random.random() < 0.7:
            bonus = random.randrange(1_000_000, 4_000_000, 500_000)
            b_day = min(first + timedelta(days=random.randint(4, 18)), today)
            finance_service.add_transaction(bonus, b_day.isoformat(), cats["Tiền Thưởng"], "KPI", user_id=user.id)

        if random.random() < 0.65:
            tutor = random.randrange(300_000, 1_500_000, 100_000)
            t_day = min(first + timedelta(days=random.randint(1, days_in_m - 1)), today)
            finance_service.add_transaction(tutor, t_day.isoformat(), extra_inc.id, "", user_id=user.id)

        for _ in range(random.randint(16, 26)):
            name, lo, hi, note = random.choice(expense_pool)
            amount = random.randrange(lo, hi + 1, 5_000)
            day = first + timedelta(days=random.randint(0, days_in_m - 1))
            if day <= today:
                finance_service.add_transaction(amount, day.isoformat(), cats[name], note if random.random() < 0.35 else "", user_id=user.id)

    print(f"Đã tạo tài khoản demo 1 năm: {username} / mật khẩu: {password}")
