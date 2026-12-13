"""Tạo dữ liệu demo thu chi: python create_demo_year.py
- Mặc định: tạo thêm 1 tài khoản mới (demo1, demo2...) với dữ liệu 12 tháng gần nhất (mật khẩu: 1234).
- Tuỳ chọn: python create_demo_year.py --user 123456 --from 2022 --to 2026
"""
import argparse
import random
from datetime import date

from app import create_app, finance_service
from app.database_models import Category, Transaction, User, db

app = create_app()


def _next_demo_username():
    idx = 1
    while User.query.filter_by(username=f"demo{idx}").first() is not None:
        idx += 1
    return f"demo{idx}"


def _month_range_list(year_from, year_to):
    return [(y, m) for y in range(year_from, year_to + 1) for m in range(1, 13)]


def seed_account(username=None, password="1234", year_from=None, year_to=None):
    with app.app_context():
        if username:
            user = User.query.filter_by(username=username).first()
            if user is None:
                user = finance_service.register_user(username, password)
            else:
                Transaction.query.filter_by(user_id=user.id).delete()
                db.session.commit()
        else:
            username = _next_demo_username()
            user = finance_service.register_user(username, password)

        # Đảm bảo có đủ 2 mục tuỳ biến đa dạng cho bản demo
        existing_names = {c.name.lower(): c for c in finance_service.list_categories(user_id=user.id)}
        extra_inc = existing_names.get("dạy thêm") or finance_service.add_category("Dạy Thêm", "income", user_id=user.id)
        if "mua sắm" not in existing_names:
            finance_service.add_category("Mua Sắm", "expense", user_id=user.id)

        cats = {c.name: c.id for c in finance_service.list_categories(user_id=user.id)}
        today = date.today()

        if year_from and year_to:
            months = _month_range_list(year_from, year_to)
        else:
            months = []
            for ago in range(12):
                y, m = today.year, today.month - ago
                while m <= 0:
                    m += 12
                    y -= 1
                months.append((y, m))

        expense_pool = [
            ("Ăn Uống", 35_000, 250_000, "Bữa trưa, cà phê"),
            ("Đi Lại", 20_000, 180_000, "Xăng xe, đặt xe"),
            ("Giải Trí", 60_000, 400_000, "Xem phim, cuối tuần"),
            ("Hoá Đơn", 150_000, 800_000, "Điện, nước, mạng"),
            ("Học Tập", 50_000, 500_000, "Sách, khoá học"),
            ("Mua Sắm", 80_000, 600_000, "Đồ dùng cá nhân"),
        ]

        total_tx = 0
        for y, m in months:
            first = date(y, m, 1)
            nxt = date(y + 1, 1, 1) if m == 12 else date(y, m + 1, 1)
            days_in_m = (nxt - first).days

            # Ngày 1 luôn có Tiền Lương
            salary = random.randrange(12_000_000, 20_000_000, 500_000)
            db.session.add(Transaction(amount=salary, date=first, category_id=cats["Tiền Lương"], note=f"Lương {m:02d}/{y}", user_id=user.id))
            total_tx += 1

            for d in range(1, days_in_m + 1):
                cur_d = date(y, m, d)
                if d in (10, 20) and random.random() < 0.7:
                    bonus = random.randrange(1_000_000, 4_000_000, 500_000)
                    db.session.add(Transaction(amount=bonus, date=cur_d, category_id=cats["Tiền Thưởng"], note="Thưởng KPI", user_id=user.id))
                    total_tx += 1
                if d in (5, 15, 25) and random.random() < 0.65:
                    extra = random.randrange(400_000, 1_800_000, 100_000)
                    db.session.add(Transaction(amount=extra, date=cur_d, category_id=extra_inc.id, note="", user_id=user.id))
                    total_tx += 1

                # Mỗi ngày có 1-2 giao dịch chi tiêu
                for name, lo, hi, note in random.sample(expense_pool, k=random.randint(1, 2)):
                    amount = random.randrange(lo, hi + 1, 5_000)
                    db.session.add(Transaction(amount=amount, date=cur_d, category_id=cats[name], note=note if random.random() < 0.35 else "", user_id=user.id))
                    total_tx += 1

        db.session.commit()
        print(f"Đã tạo dữ liệu cho tài khoản '{username}': {len(months)} tháng, {total_tx} giao dịch.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", help="Tên tài khoản có sẵn hoặc tạo mới")
    parser.add_argument("--password", default="123456", help="Mật khẩu nếu tạo mới")
    parser.add_argument("--from", dest="year_from", type=int, help="Năm bắt đầu (VD: 2022)")
    parser.add_argument("--to", dest="year_to", type=int, help="Năm kết thúc (VD: 2026)")
    args = parser.parse_args()
    seed_account(args.user, args.password, args.year_from, args.year_to)
