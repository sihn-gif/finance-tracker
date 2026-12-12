"""Business logic. Routes call these functions; unit tests test them directly."""
import csv
import io
import re
from datetime import date, datetime, timedelta

from sqlalchemy import func
from werkzeug.security import check_password_hash, generate_password_hash

from .models import Budget, Category, PiggySaving, Transaction, User, db

DEFAULT_CATEGORIES = [
    ("Lương", "income"),
    ("Tiền được thưởng", "income"),
    ("Thu nhập khác", "income"),
    ("Ăn uống", "expense"),
    ("Giải trí", "expense"),
    ("Học tập", "expense"),
    ("Hoá đơn", "expense"),
    ("Đi lại", "expense"),
    ("Nhà ở", "expense"),
    ("Khác", "expense"),
]

WARNING_PERCENT = 80
EXCEEDED_PERCENT = 100


# ---------- authentication ----------
def register_user(username, password, confirm_password=None):
    clean = (username or "").strip()
    if len(clean) < 3 or len(clean) > 40:
        raise ValueError("Tên đăng nhập phải từ 3 đến 40 ký tự.")
    if any(ch.isspace() for ch in clean):
        raise ValueError("Tên đăng nhập không được chứa khoảng trắng.")
    if not password or len(password) < 4:
        raise ValueError("Mật khẩu phải có ít nhất 4 ký tự.")
    if confirm_password is not None and password != confirm_password:
        raise ValueError("Mật khẩu xác nhận không khớp.")
    existing = User.query.filter(func.lower(User.username) == clean.lower()).first()
    if existing:
        raise ValueError("Tên đăng nhập đã tồn tại.")
    user = User(username=clean, password_hash=generate_password_hash(password))
    db.session.add(user)
    db.session.commit()
    return user


def authenticate_user(username, password):
    clean = (username or "").strip()
    if not clean or not password:
        raise ValueError("Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.")
    user = User.query.filter(func.lower(User.username) == clean.lower()).first()
    if user is None or not check_password_hash(user.password_hash, password):
        raise ValueError("Sai tên đăng nhập hoặc mật khẩu.")
    return user


def get_user(user_id):
    if user_id is None:
        return None
    return db.session.get(User, user_id)


# ---------- categories ----------
def ensure_default_categories():
    existing = {c.name.lower() for c in Category.query.filter_by(user_id=None).all()}
    added = False
    for name, type_ in DEFAULT_CATEGORIES:
        if name.lower() not in existing:
            db.session.add(Category(name=name, type=type_, user_id=None))
            added = True
    if added:
        db.session.commit()


def list_categories(user_id=None):
    q = Category.query
    if user_id is None:
        q = q.filter(Category.user_id.is_(None))
    else:
        q = q.filter((Category.user_id.is_(None)) | (Category.user_id == user_id))
    return q.order_by(Category.type.desc(), Category.name).all()


def _visible_category(category_id, user_id=None):
    c = db.session.get(Category, category_id)
    if c is None:
        return None
    if c.user_id is not None and c.user_id != user_id:
        return None
    return c


def add_category(name, type_, user_id=None):
    clean_name = (name or "").strip()
    if not clean_name:
        raise ValueError("Tên danh mục không được để trống.")
    if len(clean_name) > 50:
        raise ValueError("Tên danh mục tối đa 50 ký tự.")
    if type_ not in ("income", "expense"):
        raise ValueError("Loại danh mục không hợp lệ.")
    if any(c.name.lower() == clean_name.lower() for c in list_categories(user_id)):
        raise ValueError("Danh mục này đã tồn tại.")
    c = Category(name=clean_name, type=type_, user_id=user_id)
    db.session.add(c)
    db.session.commit()
    return c


def delete_category(category_id, user_id=None):
    c = _visible_category(category_id, user_id)
    if c is None:
        raise ValueError("Danh mục không tồn tại.")
    if user_id is not None and c.user_id is None:
        raise ValueError("Không thể xóa danh mục mặc định của hệ thống.")
    if Transaction.query.filter_by(category_id=category_id).first():
        raise ValueError("Không thể xóa danh mục đang có giao dịch.")
    if Budget.query.filter_by(category_id=category_id).first():
        raise ValueError("Không thể xóa danh mục đang có ngân sách.")
    db.session.delete(c)
    db.session.commit()


# ---------- validation ----------
def parse_amount(value):
    if isinstance(value, bool):
        raise ValueError("Số tiền phải là số nguyên.")
    if isinstance(value, str):
        s = value.strip()
        if re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
            value = s.replace(".", "")
    try:
        amount = int(value)
    except (TypeError, ValueError):
        raise ValueError("Số tiền phải là số nguyên.")
    if amount <= 0:
        raise ValueError("Số tiền phải lớn hơn 0.")
    return amount


def parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        raise ValueError("Ngày không hợp lệ (định dạng YYYY-MM-DD).")


def month_bounds(month):
    """'2026-11' -> (date(2026,11,1), date(2026,12,1))"""
    try:
        first = datetime.strptime(month, "%Y-%m").date()
    except (TypeError, ValueError):
        raise ValueError("Tháng không hợp lệ (định dạng YYYY-MM).")
    nxt = date(first.year + 1, 1, 1) if first.month == 12 else date(first.year, first.month + 1, 1)
    return first, nxt


def period_bounds(period, ref_date=None, month=None):
    """Return half-open [start, end) date bounds for 'day', 'week', 'month', or 'year'."""
    today = ref_date or date.today()
    if period == "day":
        return today, today + timedelta(days=1)
    if period == "week":
        monday = today - timedelta(days=today.weekday())
        return monday, monday + timedelta(days=7)
    if period == "month":
        return month_bounds(month or today.strftime("%Y-%m"))
    if period == "year":
        yr = int(month[:4]) if month else today.year
        return date(yr, 1, 1), date(yr + 1, 1, 1)
    raise ValueError("Kỳ thống kê không hợp lệ.")


# ---------- transactions ----------
def _validate_transaction_fields(amount, date_str, category_id, note="", user_id=None):
    amount = parse_amount(amount)
    day = parse_date(date_str)
    category = _visible_category(category_id, user_id)
    if category is None:
        raise ValueError("Danh mục không tồn tại.")
    return amount, day, category.id, (note or "")[:200]


def get_transaction(transaction_id, user_id=None):
    t = db.session.get(Transaction, transaction_id)
    if t is None or t.user_id != user_id:
        raise ValueError("Giao dịch không tồn tại.")
    return t


def add_transaction(amount, date_str, category_id, note="", user_id=None):
    amount, day, cid, clean_note = _validate_transaction_fields(
        amount, date_str, category_id, note, user_id=user_id
    )
    t = Transaction(amount=amount, date=day, category_id=cid, note=clean_note, user_id=user_id)
    db.session.add(t)
    db.session.commit()
    return t


def update_transaction(transaction_id, amount, date_str, category_id, note="", user_id=None):
    t = get_transaction(transaction_id, user_id=user_id)
    amount, day, cid, clean_note = _validate_transaction_fields(
        amount, date_str, category_id, note, user_id=user_id
    )
    t.amount = amount
    t.date = day
    t.category_id = cid
    t.note = clean_note
    db.session.commit()
    return t


def delete_transaction(transaction_id, user_id=None):
    t = get_transaction(transaction_id, user_id=user_id)
    db.session.delete(t)
    db.session.commit()


def list_transactions(month, user_id=None):
    first, nxt = month_bounds(month)
    return (
        Transaction.query.filter(
            Transaction.user_id == user_id,
            Transaction.date >= first,
            Transaction.date < nxt,
        )
        .order_by(Transaction.date.desc(), Transaction.id.desc())
        .all()
    )


def export_transactions_csv(month, user_id=None):
    """Xuất giao dịch trong tháng ra chuỗi CSV (UTF-8 có BOM cho Excel)."""
    transactions = list_transactions(month, user_id=user_id)
    buf = io.StringIO(newline="")
    buf.write("\ufeff")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["Ngày", "Loại", "Danh mục", "Ghi chú", "Số tiền"])
    for t in transactions:
        kind = "Thu" if t.category.type == "income" else "Chi"
        writer.writerow([t.date.isoformat(), kind, t.category.name, t.note or "", t.amount])
    return buf.getvalue()


# ---------- reports & multi-period analytics ----------
def _totals_by_category_range(start_date, end_date, type_, user_id=None):
    rows = (
        db.session.query(Category.id, Category.name, func.sum(Transaction.amount))
        .join(Transaction, Transaction.category_id == Category.id)
        .filter(
            Transaction.user_id == user_id,
            Category.type == type_,
            Transaction.date >= start_date,
            Transaction.date < end_date,
        )
        .group_by(Category.id, Category.name)
        .order_by(func.sum(Transaction.amount).desc())
        .all()
    )
    return [(cid, name, int(total)) for cid, name, total in rows]


def _totals_by_category(month, type_, user_id=None):
    first, nxt = month_bounds(month)
    return _totals_by_category_range(first, nxt, type_, user_id=user_id)


def range_summary(start_date, end_date, user_id=None):
    income = sum(total for _, _, total in _totals_by_category_range(start_date, end_date, "income", user_id=user_id))
    expense = sum(total for _, _, total in _totals_by_category_range(start_date, end_date, "expense", user_id=user_id))
    return {"income": income, "expense": expense, "balance": income - expense}


def range_spending_by_category(start_date, end_date, user_id=None):
    return [(name, total) for _, name, total in _totals_by_category_range(start_date, end_date, "expense", user_id=user_id)]


def month_summary(month, user_id=None):
    first, nxt = month_bounds(month)
    return range_summary(first, nxt, user_id=user_id)


def spending_by_category(month, user_id=None):
    first, nxt = month_bounds(month)
    return range_spending_by_category(first, nxt, user_id=user_id)


def multi_period_dashboard_data(month, today_date=None, user_id=None):
    """Build summaries & pie-chart breakdowns for Day, Week, Month, and Year."""
    today = today_date or date.today()
    monday = today - timedelta(days=today.weekday())
    sunday = monday + timedelta(days=6)
    yr = int(month[:4])

    meta = [
        ("day", f"Hôm nay ({today.strftime('%d/%m/%Y')})"),
        ("week", f"Tuần này ({monday.strftime('%d/%m')} – {sunday.strftime('%d/%m')})"),
        ("month", f"Tháng {month[5:7]}/{month[:4]}"),
        ("year", f"Năm {yr}"),
    ]

    result = {}
    for key, label in meta:
        start, end = period_bounds(key, ref_date=today, month=month)
        summ = range_summary(start, end, user_id=user_id)
        spending = range_spending_by_category(start, end, user_id=user_id)
        exp_total = summ["expense"]
        breakdown = [
            {
                "name": name,
                "amount": total,
                "share": round(total * 100 / exp_total, 1) if exp_total > 0 else 0,
            }
            for name, total in spending
        ]
        result[key] = {
            "label": label,
            "summary": summ,
            "breakdown": breakdown,
            "labels": [name for name, _ in spending],
            "values": [total for _, total in spending],
        }
    return result


def shift_month(month, delta):
    """Dịch chuỗi 'YYYY-MM' tiến hoặc lùi theo số tháng delta."""
    first, _ = month_bounds(month)
    total = first.year * 12 + (first.month - 1) + delta
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


def diff_info(curr, prev):
    """Tính chênh lệch tuyệt đối và % thay đổi (tránh chia cho 0)."""
    diff = curr - prev
    pct = round(diff * 100 / prev, 1) if prev > 0 else None
    return {"diff": diff, "pct": pct}


def dashboard_insights(month, user_id=None):
    """Tính các chỉ số phân bổ và tóm tắt nhanh cho dashboard."""
    first, nxt = month_bounds(month)
    days_in_month = (nxt - first).days
    summary = month_summary(month, user_id=user_id)
    prev_summary = month_summary(shift_month(month, -1), user_id=user_id)
    spending = spending_by_category(month, user_id=user_id)

    income = summary["income"]
    expense = summary["expense"]
    avg_daily_expense = round(expense / days_in_month) if expense > 0 else 0
    expense_ratio = round(expense * 100 / income, 1) if income > 0 else None
    saving_rate = round(summary["balance"] * 100 / income, 1) if income > 0 else None

    breakdown = []
    for name, total in spending:
        share = round(total * 100 / expense, 1) if expense > 0 else 0
        breakdown.append({"name": name, "amount": total, "share": share})

    return {
        "avg_daily_expense": avg_daily_expense,
        "expense_ratio": expense_ratio,
        "saving_rate": saving_rate,
        "top_category": breakdown[0] if breakdown else None,
        "breakdown": breakdown,
        "expense_vs_prev": diff_info(expense, prev_summary["expense"]),
        "income_vs_prev": diff_info(income, prev_summary["income"]),
    }


def month_report_data(month, user_id=None):
    """Tổng hợp dữ liệu cho trang báo cáo tháng và xu hướng 6 tháng."""
    prev_month = shift_month(month, -1)
    summary = month_summary(month, user_id=user_id)
    prev_summary = month_summary(prev_month, user_id=user_id)

    comparison = {
        "income": diff_info(summary["income"], prev_summary["income"]),
        "expense": diff_info(summary["expense"], prev_summary["expense"]),
        "balance": diff_info(summary["balance"], prev_summary["balance"]),
    }

    curr_cats = dict(spending_by_category(month, user_id=user_id))
    prev_cats = dict(spending_by_category(prev_month, user_id=user_id))
    all_names = list(curr_cats.keys()) + [n for n in prev_cats if n not in curr_cats]

    total_expense = summary["expense"]
    category_rows = []
    for name in all_names:
        curr_val = curr_cats.get(name, 0)
        prev_val = prev_cats.get(name, 0)
        category_rows.append({
            "name": name,
            "current": curr_val,
            "previous": prev_val,
            "diff": curr_val - prev_val,
            "share": round(curr_val * 100 / total_expense, 1) if total_expense > 0 else 0,
        })

    trend_months = [shift_month(month, i) for i in range(-5, 1)]
    trend_labels = [f"{m[5:7]}/{m[:4]}" for m in trend_months]
    trend_income = []
    trend_expense = []
    for m in trend_months:
        s = month_summary(m, user_id=user_id)
        trend_income.append(s["income"])
        trend_expense.append(s["expense"])

    return {
        "month": month,
        "prev_month": prev_month,
        "summary": summary,
        "prev_summary": prev_summary,
        "comparison": comparison,
        "category_rows": category_rows,
        "trend_labels": trend_labels,
        "trend_income": trend_income,
        "trend_expense": trend_expense,
    }


# ---------- budgets ----------
def budget_level(spent, limit):
    percent = spent * 100 / limit
    if percent >= EXCEEDED_PERCENT:
        return "exceeded"
    if percent >= WARNING_PERCENT:
        return "warning"
    return "ok"


def set_budget(category_id, month, limit, user_id=None):
    month_bounds(month)  # validates format
    limit = parse_amount(limit)
    category = _visible_category(category_id, user_id)
    if category is None or category.type != "expense":
        raise ValueError("Chỉ đặt ngân sách cho danh mục chi tiêu.")
    if Budget.query.filter_by(user_id=user_id, category_id=category_id, month=month).first():
        raise ValueError("Danh mục này đã có ngân sách trong tháng.")
    b = Budget(category_id=category_id, month=month, limit_amount=limit, user_id=user_id)
    db.session.add(b)
    db.session.commit()
    return b


def budget_status(month, user_id=None):
    spent_by_id = {cid: total for cid, _, total in _totals_by_category(month, "expense", user_id=user_id)}
    result = []
    for b in Budget.query.filter_by(user_id=user_id, month=month).all():
        spent = spent_by_id.get(b.category_id, 0)
        result.append({
            "category": b.category.name,
            "limit": b.limit_amount,
            "spent": spent,
            "remaining": b.limit_amount - spent,
            "percent": round(spent * 100 / b.limit_amount),
            "level": budget_level(spent, b.limit_amount),
        })
    return result


def budget_overview(month, user_id=None):
    """Tổng hợp tiến độ toàn bộ ngân sách đã đặt trong tháng."""
    items = budget_status(month, user_id=user_id)
    total_limit = sum(b["limit"] for b in items)
    total_spent = sum(b["spent"] for b in items)
    return {
        "count": len(items),
        "total_limit": total_limit,
        "total_spent": total_spent,
        "total_remaining": total_limit - total_spent,
        "percent": round(total_spent * 100 / total_limit) if total_limit > 0 else 0,
        "level": budget_level(total_spent, total_limit) if total_limit > 0 else "ok",
    }


# ---------- piggy bank (Quỹ Heo Bích) ----------
def add_piggy_saving(amount, date_str, note="", user_id=None):
    clean_amt = parse_amount(amount)
    day = parse_date(date_str)
    clean_note = (note or "").strip()[:120]
    entry = PiggySaving(amount=clean_amt, date=day, note=clean_note, user_id=user_id)
    db.session.add(entry)
    db.session.commit()
    return entry


def delete_piggy_saving(saving_id, user_id=None):
    entry = db.session.get(PiggySaving, saving_id)
    if entry is None or entry.user_id != user_id:
        raise ValueError("Khoản tiết kiệm không tồn tại.")
    db.session.delete(entry)
    db.session.commit()


def piggy_bank_summary(user_id=None):
    entries = (
        PiggySaving.query.filter(PiggySaving.user_id == user_id)
        .order_by(PiggySaving.date.desc(), PiggySaving.id.desc())
        .all()
    )
    total = sum(e.amount for e in entries)
    return {
        "total": total,
        "count": len(entries),
        "recent": entries[:5],
    }
