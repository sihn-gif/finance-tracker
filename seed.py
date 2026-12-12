"""Tạo 1 tài khoản demo mới với dữ liệu thu chi 1 năm (12 tháng): python seed.py
Mỗi lần chạy lệnh sẽ tự động tạo thêm 1 tài khoản mới (demo1, demo2, ...), mật khẩu: 1234.
"""
import random
from datetime import date, timedelta

from app import create_app, services
from app.models import Category, User

app = create_app()


def _next_demo_username():
    idx = 1
    while User.query.filter_by(username=f"demo{idx}").first() is not None:
        idx += 1
    return f"demo{idx}"


with app.app_context():
    username = _next_demo_username()
    password = "1234"
    user = services.register_user(username, password)

    cats = {c.name: c.id for c in Category.query.filter_by(user_id=None).all()}
    today = date.today()

    expense_pool = [
        ("Ăn uống", 30_000, 250_000, "Ăn uống hằng ngày"),
        ("Giải trí", 50_000, 400_000, "Xem phim, cà phê"),
        ("Học tập", 40_000, 350_000, "Sách, tài liệu"),
        ("Hoá đơn", 120_000, 600_000, "Điện, nước, internet"),
        ("Đi lại", 20_000, 200_000, "Xăng xe, Grab"),
        ("Khác", 30_000, 300_000, "Chi tiêu phát sinh"),
    ]

    for months_ago in range(12):
        # Lùi theo từng tháng trong 1 năm
        y = today.year
        m = today.month - months_ago
        while m <= 0:
            m += 12
            y -= 1
        first = date(y, m, 1)
        nxt = date(y + 1, 1, 1) if m == 12 else date(y, m + 1, 1)
        days_in_m = (nxt - first).days

        # Thu nhập: Lương + Tiền được thưởng + Thu nhập khác
        salary = random.randrange(10_000_000, 16_000_000, 500_000)
        services.add_transaction(salary, first.isoformat(), cats["Lương"], "Lương tháng", user_id=user.id)

        if random.random() < 0.7:
            bonus = random.randrange(1_000_000, 4_000_000, 500_000)
            b_day = min(first + timedelta(days=random.randint(5, 20)), today)
            services.add_transaction(bonus, b_day.isoformat(), cats["Tiền được thưởng"], "Thưởng dự án / KPI", user_id=user.id)

        if random.random() < 0.6:
            extra = random.randrange(300_000, 2_000_000, 100_000)
            e_day = min(first + timedelta(days=random.randint(2, days_in_m - 1)), today)
            services.add_transaction(extra, e_day.isoformat(), cats["Thu nhập khác"], "Thu nhập thêm", user_id=user.id)

        # Chi tiêu cố định & hằng ngày
        services.add_transaction(3_000_000, first.isoformat(), cats["Nhà ở"], "Tiền phòng", user_id=user.id)
        for _ in range(random.randint(15, 25)):
            name, lo, hi, note = random.choice(expense_pool)
            amount = random.randrange(lo, hi + 1, 10_000)
            day = first + timedelta(days=random.randint(0, days_in_m - 1))
            if day <= today:
                services.add_transaction(amount, day.isoformat(), cats[name], note, user_id=user.id)

        # Bỏ ống Quỹ Heo Bích mỗi tháng
        piggy_amt = random.randrange(500_000, 2_000_000, 100_000)
        p_day = min(first + timedelta(days=random.randint(1, days_in_m - 1)), today)
        services.add_piggy_saving(piggy_amt, p_day.isoformat(), "Tiết kiệm tháng", user_id=user.id)

    print(f"Đã tạo tài khoản demo 1 năm: {username} / mật khẩu: {password}")
