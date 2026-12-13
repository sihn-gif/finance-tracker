"""Nghiệp vụ cốt lõi Beta v1: Tài khoản, Danh mục động (thêm/xoá dấu X), Giao dịch, Biểu đồ ngày & Báo cáo CSV Excel."""
import csv
import io
import re
from collections import defaultdict
from datetime import date, datetime

from sqlalchemy import func
from werkzeug.security import check_password_hash, generate_password_hash

from .database_models import Category, Transaction, User, db
from .excel_exporter import build_monthly_xlsx_bytes

DEFAULT_CATEGORIES = [
    ("Tiền Lương", "income"),
    ("Tiền Thưởng", "income"),
    ("Giải Trí", "expense"),
    ("Hoá Đơn", "expense"),
    ("Học Tập", "expense"),
    ("Đi Lại", "expense"),
    ("Ăn Uống", "expense"),
]

LEGACY_CATEGORY_RENAMES = {
    "lương": "Tiền Lương",
    "tiền được thưởng": "Tiền Thưởng",
    "giải trí": "Giải Trí",
    "hoá đơn": "Hoá Đơn",
    "hóa đơn": "Hoá Đơn",
    "học tập": "Học Tập",
    "đi lại": "Đi Lại",
    "ăn uống": "Ăn Uống",
}


# ---------- tài khoản & xác thực ----------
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
    if User.query.filter(func.lower(User.username) == clean.lower()).first():
        raise ValueError("Tên đăng nhập đã tồn tại.")
    user = User(username=clean, password_hash=generate_password_hash(password), hidden_categories="")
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
    return db.session.get(User, user_id) if user_id is not None else None


def get_users_by_ids(user_ids):
    if not user_ids:
        return []
    users = {u.id: u for u in User.query.filter(User.id.in_(user_ids)).all()}
    return [users[uid] for uid in user_ids if uid in users]


def _hidden_set(user):
    if not user or not user.hidden_categories:
        return set()
    return {int(x) for x in user.hidden_categories.split(",") if x.strip().isdigit()}


def _save_hidden_set(user, id_set):
    user.hidden_categories = ",".join(str(i) for i in sorted(id_set))


# ---------- danh mục mặc định & thêm/xoá bằng dấu X ----------
def ensure_default_categories():
    sys_cats = Category.query.filter(Category.user_id.is_(None)).all()
    by_lower = {c.name.lower(): c for c in sys_cats}
    changed = False

    for old_lower, new_name in LEGACY_CATEGORY_RENAMES.items():
        if old_lower in by_lower and by_lower[old_lower].name != new_name:
            if new_name.lower() not in by_lower or old_lower == new_name.lower():
                by_lower[old_lower].name = new_name
                by_lower[new_name.lower()] = by_lower[old_lower]
                changed = True

    existing = {c.name.lower(): c for c in Category.query.filter(Category.user_id.is_(None)).all()}
    for name, type_ in DEFAULT_CATEGORIES:
        if name.lower() not in existing:
            c = Category(name=name, type=type_, user_id=None)
            db.session.add(c)
            db.session.flush()
            existing[name.lower()] = c
            changed = True

    # Dọn các danh mục cũ thừa (như "Giáo Viên Part Time...") không nằm trong 7 danh mục chuẩn
    default_lowers = {name.lower() for name, _ in DEFAULT_CATEGORIES}
    fallback_inc = existing["tiền lương"].id
    fallback_exp = existing["ăn uống"].id

    for c in Category.query.all():
        is_stray_sys = c.user_id is None and c.name.lower() not in default_lowers
        is_legacy_gv = c.name.lower().startswith("giáo viên")
        if is_stray_sys or is_legacy_gv:
            fb_id = fallback_inc if c.type == "income" else fallback_exp
            Transaction.query.filter_by(category_id=c.id).update({"category_id": fb_id})
            db.session.delete(c)
            changed = True

    if changed:
        db.session.commit()


def list_categories(user_id=None):
    order_map = {name.lower(): idx for idx, (name, _) in enumerate(DEFAULT_CATEGORIES)}
    user = get_user(user_id)
    hidden = _hidden_set(user)

    q = Category.query
    if user_id is None:
        q = q.filter(Category.user_id.is_(None))
    else:
        q = q.filter((Category.user_id.is_(None)) | (Category.user_id == user_id))

    cats = [c for c in q.all() if c.id not in hidden]
    return sorted(cats, key=lambda c: (0 if c.user_id is None else 1, order_map.get(c.name.lower(), 99), c.id))


def _visible_category(category_id, user_id=None):
    c = db.session.get(Category, category_id)
    if c is None or (c.user_id is not None and c.user_id != user_id):
        return None
    user = get_user(user_id)
    if c.id in _hidden_set(user):
        return None
    return c


def add_category(name, type_, user_id=None):
    clean_name = (name or "").strip()
    if not clean_name:
        raise ValueError("Tên mục mới không được để trống.")
    if len(clean_name) > 50:
        raise ValueError("Tên mục tối đa 50 ký tự.")
    if type_ not in ("income", "expense"):
        raise ValueError("Loại mục không hợp lệ.")

    # Nếu trùng tên với mục mặc định đã bị ẩn trước đó -> khôi phục lại mục đó
    user = get_user(user_id)
    if user is not None:
        hidden = _hidden_set(user)
        sys_match = Category.query.filter(
            Category.user_id.is_(None),
            Category.type == type_,
        ).all()
        for sc in sys_match:
            if sc.id in hidden and sc.name.lower() == clean_name.lower():
                hidden.remove(sc.id)
                _save_hidden_set(user, hidden)
                db.session.commit()
                return sc

    if any(c.name.lower() == clean_name.lower() for c in list_categories(user_id)):
        raise ValueError("Mục này đã tồn tại.")

    c = Category(name=clean_name, type=type_, user_id=user_id)
    db.session.add(c)
    db.session.commit()
    return c


def remove_category_for_user(category_id, user_id):
    """Xoá ô danh mục khi người dùng bấm dấu X (hỗ trợ cả mục riêng và ẩn mục mặc định)."""
    c = _visible_category(category_id, user_id)
    if c is None:
        raise ValueError("Mục không tồn tại.")

    same_type = [x for x in list_categories(user_id) if x.type == c.type and x.id != c.id]
    if not same_type:
        raise ValueError("Cần giữ lại ít nhất 1 mục để chọn.")

    if c.user_id is None:
        user = get_user(user_id)
        hidden = _hidden_set(user)
        hidden.add(c.id)
        _save_hidden_set(user, hidden)
        db.session.commit()
        return

    # Mục riêng của user: chuyển giao dịch cũ (nếu có) sang mục còn lại cùng loại rồi xoá
    fallback_id = same_type[0].id
    Transaction.query.filter_by(user_id=user_id, category_id=c.id).update({"category_id": fallback_id})
    db.session.delete(c)
    db.session.commit()


# ---------- kiểm tra dữ liệu & thời gian ----------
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
    try:
        first = datetime.strptime(month, "%Y-%m").date()
    except (TypeError, ValueError):
        raise ValueError("Tháng không hợp lệ (định dạng YYYY-MM).")
    nxt = date(first.year + 1, 1, 1) if first.month == 12 else date(first.year, first.month + 1, 1)
    return first, nxt


def shift_month(month, delta):
    first, _ = month_bounds(month)
    total = first.year * 12 + (first.month - 1) + delta
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


# ---------- giao dịch ----------
def add_transaction(amount, date_str, category_id, note="", user_id=None):
    clean_amount = parse_amount(amount)
    day = parse_date(date_str)
    category = _visible_category(category_id, user_id)
    if category is None:
        raise ValueError("Danh mục không tồn tại.")
    clean_note = (note or "").strip()[:200]
    t = Transaction(amount=clean_amount, date=day, category_id=category.id, note=clean_note, user_id=user_id)
    db.session.add(t)
    db.session.commit()
    return t


def list_transactions(month, user_id=None):
    first, nxt = month_bounds(month)
    return (
        Transaction.query.filter(
            Transaction.user_id == user_id,
            Transaction.date >= first,
            Transaction.date < nxt,
        )
        .order_by(Transaction.date.asc(), Transaction.id.asc())
        .all()
    )


# ---------- thống kê biểu đồ cột theo ngày & số dư tháng ----------
def month_summary(month, user_id=None):
    first, nxt = month_bounds(month)
    rows = (
        db.session.query(Category.type, func.sum(Transaction.amount))
        .join(Transaction, Transaction.category_id == Category.id)
        .filter(
            Transaction.user_id == user_id,
            Transaction.date >= first,
            Transaction.date < nxt,
        )
        .group_by(Category.type)
        .all()
    )
    totals = {kind: int(total) for kind, total in rows}
    income = totals.get("income", 0)
    expense = totals.get("expense", 0)
    return {"income": income, "expense": expense, "balance": income - expense}


def daily_bar_chart_data(month, user_id=None):
    first, nxt = month_bounds(month)
    num_days = (nxt - first).days

    inc_by_day = defaultdict(int)
    exp_by_day = defaultdict(int)
    for t in list_transactions(month, user_id=user_id):
        if t.category.type == "income":
            inc_by_day[t.date.day] += t.amount
        else:
            exp_by_day[t.date.day] += t.amount

    labels, full_dates, income_series, expense_series = [], [], [], []
    for d in range(1, num_days + 1):
        cur = date(first.year, first.month, d)
        labels.append(f"{d:02d}")
        full_dates.append(f"{cur.day}/{cur.month}/{cur.year}")
        income_series.append(inc_by_day[d])
        expense_series.append(exp_by_day[d])

    return {
        "labels": labels,
        "full_dates": full_dates,
        "income": income_series,
        "expense": expense_series,
        "has_data": any(income_series) or any(expense_series),
    }


# ---------- xuất báo cáo CSV mở đúng 4 cột trên mọi bản Excel Windows ----------
def _format_csv_entry(t):
    note = (t.note or "").strip()
    if note and note.lower() != t.category.name.lower():
        return f"{t.category.name} ({note}): {t.amount}"
    return f"{t.category.name}: {t.amount}"


def export_monthly_report_rows(month, user_id=None):
    """Trả về danh sách các dòng báo cáo [Ngày, Thu, Chi, Số dư]."""
    first, nxt = month_bounds(month)
    num_days = (nxt - first).days
    txs = list_transactions(month, user_id=user_id)

    inc_map = defaultdict(list)
    exp_map = defaultdict(list)
    total_inc = 0
    total_exp = 0

    for t in txs:
        line = _format_csv_entry(t)
        if t.category.type == "income":
            inc_map[t.date.day].append(line)
            total_inc += t.amount
        else:
            exp_map[t.date.day].append(line)
            total_exp += t.amount

    rows = [["Ngày", "Thu", "Chi", "Số dư"]]
    for d in range(1, num_days + 1):
        day_str = f"{d}/{first.month}/{first.year}"
        rows.append([day_str, "\n".join(inc_map[d]), "\n".join(exp_map[d]), ""])
    rows.append(["Tổng kết", str(total_inc), str(total_exp), str(total_inc - total_exp)])
    return rows


def export_monthly_report_xlsx(month, user_id=None):
    """Xuất file Excel (.xlsx) định dạng màu xen kẽ, căn giữa, gộp cột cha Thu/Chi và chia cột con từng mục."""
    first, nxt = month_bounds(month)
    num_days = (nxt - first).days
    txs = list_transactions(month, user_id=user_id)
    user = get_user(user_id)

    visible = list_categories(user_id=user_id)
    seen_ids = {c.id for c in visible}
    for t in txs:
        if t.category_id not in seen_ids:
            visible.append(t.category)
            seen_ids.add(t.category_id)

    inc_cats = [c for c in visible if c.type == "income"]
    exp_cats = [c for c in visible if c.type == "expense"]

    return build_monthly_xlsx_bytes(
        month=month,
        first_date=first,
        num_days=num_days,
        inc_categories=inc_cats,
        exp_categories=exp_cats,
        transactions=txs,
        username=user.username if user else "",
    )
