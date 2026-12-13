"""Nghiệp vụ cốt lõi v0.1: Tài khoản, Danh mục động (thêm/xoá dấu X), Giao dịch, Biểu đồ ngày & Xuất Excel (.xlsx)."""
import re
from collections import defaultdict
from datetime import date, datetime

from sqlalchemy import func
from werkzeug.security import check_password_hash, generate_password_hash

from .database_models import Category, Transaction, User, db
from .excel_exporter import build_monthly_xlsx_bytes, build_multi_month_xlsx_bytes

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


# ---------- 1. Tài khoản & Xác thực (băm mật khẩu, không cần email) ----------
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


# ---------- 2. Danh mục mặc định & Thêm / Xoá bằng dấu X riêng từng tài khoản ----------
def ensure_default_categories():
    """Đồng bộ 7 mục mặc định và tự dọn sạch các mục thừa từ bản cũ."""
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

    default_lowers = {name.lower() for name, _ in DEFAULT_CATEGORIES}
    fallback_inc = existing["tiền lương"].id
    fallback_exp = existing["ăn uống"].id

    for c in Category.query.all():
        if (c.user_id is None and c.name.lower() not in default_lowers) or c.name.lower().startswith("giáo viên"):
            fb_id = fallback_inc if c.type == "income" else fallback_exp
            Transaction.query.filter_by(category_id=c.id).update({"category_id": fb_id})
            db.session.delete(c)
            changed = True

    if changed:
        db.session.commit()


def list_categories(user_id=None):
    order_map = {name.lower(): idx for idx, (name, _) in enumerate(DEFAULT_CATEGORIES)}
    hidden = _hidden_set(get_user(user_id))
    q = Category.query.filter(
        Category.user_id.is_(None) if user_id is None else ((Category.user_id.is_(None)) | (Category.user_id == user_id))
    )
    cats = [c for c in q.all() if c.id not in hidden]
    return sorted(cats, key=lambda c: (0 if c.user_id is None else 1, order_map.get(c.name.lower(), 99), c.id))


def _visible_category(category_id, user_id=None):
    c = db.session.get(Category, category_id)
    if c is None or (c.user_id is not None and c.user_id != user_id):
        return None
    if c.id in _hidden_set(get_user(user_id)):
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

    # Khôi phục mục mặc định nếu trước đó user đã bấm dấu X ẩn đi rồi nay tạo lại cùng tên
    user = get_user(user_id)
    if user is not None:
        hidden = _hidden_set(user)
        for sc in Category.query.filter(Category.user_id.is_(None), Category.type == type_).all():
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
    """Xoá mục riêng hoặc ẩn mục mặc định khi bấm dấu X (luôn giữ tối thiểu 1 mục mỗi loại)."""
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

    Transaction.query.filter_by(user_id=user_id, category_id=c.id).update({"category_id": same_type[0].id})
    db.session.delete(c)
    db.session.commit()


# ---------- 3. Kiểm tra dữ liệu đầu vào & Ranh giới tháng ----------
def parse_amount(value):
    """Chỉ nhận số nguyên VNĐ > 0; hỗ trợ chuỗi tách dấu chấm như '1.000.000'."""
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
    """Trả về nửa khoảng [ngày 1 tháng này, ngày 1 tháng kế tiếp) để không sót ngày cuối tháng."""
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


# ---------- 4. Giao dịch & Tổng hợp Biểu đồ cột theo Ngày ----------
def add_transaction(amount, date_str, category_id, note="", user_id=None):
    clean_amount = parse_amount(amount)
    day = parse_date(date_str)
    category = _visible_category(category_id, user_id)
    if category is None:
        raise ValueError("Danh mục không tồn tại.")
    t = Transaction(
        amount=clean_amount,
        date=day,
        category_id=category.id,
        note=(note or "").strip()[:200],
        user_id=user_id,
    )
    db.session.add(t)
    db.session.commit()
    return t


def get_transaction(transaction_id, user_id=None):
    t = db.session.get(Transaction, transaction_id)
    if t is None or t.user_id != user_id:
        raise ValueError("Giao dịch không tồn tại.")
    return t


def update_transaction(transaction_id, amount, date_str, category_id, note="", user_id=None):
    t = get_transaction(transaction_id, user_id=user_id)
    clean_amount = parse_amount(amount)
    day = parse_date(date_str)
    category = _visible_category(category_id, user_id)
    if category is None:
        raise ValueError("Danh mục không tồn tại.")
    t.amount = clean_amount
    t.date = day
    t.category_id = category.id
    t.note = (note or "").strip()[:200]
    db.session.commit()
    return t


def delete_transaction(transaction_id, user_id=None):
    t = get_transaction(transaction_id, user_id=user_id)
    db.session.delete(t)
    db.session.commit()


def delete_transactions(ids, user_id=None):
    """Xoá nhiều giao dịch; chỉ xoá được giao dịch của chính user_id. Trả về số dòng đã xoá."""
    clean = {int(i) for i in ids if str(i).isdigit()}
    if not clean:
        raise ValueError("Chưa chọn giao dịch nào.")
    n = Transaction.query.filter(Transaction.id.in_(clean), Transaction.user_id == user_id).delete(
        synchronize_session=False
    )
    db.session.commit()
    return n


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


def month_summary(month, user_id=None):
    first, nxt = month_bounds(month)
    rows = (
        db.session.query(Category.type, func.sum(Transaction.amount))
        .join(Transaction, Transaction.category_id == Category.id)
        .filter(Transaction.user_id == user_id, Transaction.date >= first, Transaction.date < nxt)
        .group_by(Category.type)
        .all()
    )
    totals = {kind: int(total) for kind, total in rows}
    inc, exp = totals.get("income", 0), totals.get("expense", 0)
    return {"income": inc, "expense": exp, "balance": inc - exp}


def daily_bar_chart_data(month, user_id=None):
    """Gom thu/chi từng ngày (01..cuối tháng) chỉ trong 1 truy vấn SQL cho biểu đồ và số dư."""
    first, nxt = month_bounds(month)
    num_days = (nxt - first).days

    inc_by_day, exp_by_day = defaultdict(int), defaultdict(int)
    for t in list_transactions(month, user_id=user_id):
        if t.category.type == "income":
            inc_by_day[t.date.day] += t.amount
        else:
            exp_by_day[t.date.day] += t.amount

    labels, full_dates, inc_series, exp_series = [], [], [], []
    for d in range(1, num_days + 1):
        cur = date(first.year, first.month, d)
        labels.append(f"{d:02d}")
        full_dates.append(f"{cur.day}/{cur.month}/{cur.year}")
        inc_series.append(inc_by_day[d])
        exp_series.append(exp_by_day[d])

    tot_inc, tot_exp = sum(inc_series), sum(exp_series)
    return {
        "labels": labels,
        "full_dates": full_dates,
        "income": inc_series,
        "expense": exp_series,
        "has_data": bool(tot_inc or tot_exp),
        "summary": {"income": tot_inc, "expense": tot_exp, "balance": tot_inc - tot_exp},
    }


def single_day_bar_chart_data(day_iso, user_id=None):
    """Dữ liệu biểu đồ cột cho các giao dịch trong đúng 1 ngày."""
    day = parse_date(day_iso)
    txs = (
        Transaction.query.filter(Transaction.user_id == user_id, Transaction.date == day)
        .order_by(Transaction.id.asc())
        .all()
    )
    labels, full_dates, inc_series, exp_series = [], [], [], []
    tot_inc, tot_exp = 0, 0
    for t in txs:
        lbl = t.category.name if not t.note else f"{t.category.name} ({t.note[:14]})"
        labels.append(lbl)
        full_dates.append(f"{day.day}/{day.month}/{day.year}" + (f" · {t.note}" if t.note else ""))
        if t.category.type == "income":
            inc_series.append(t.amount)
            exp_series.append(0)
            tot_inc += t.amount
        else:
            inc_series.append(0)
            exp_series.append(t.amount)
            tot_exp += t.amount
    return {
        "labels": labels,
        "full_dates": full_dates,
        "income": inc_series,
        "expense": exp_series,
        "has_data": bool(txs),
        "summary": {"income": tot_inc, "expense": tot_exp, "balance": tot_inc - tot_exp},
    }


def yearly_bar_chart_data(year, user_id=None):
    """Dữ liệu biểu đồ cột theo 12 tháng trong 1 năm."""
    start, end = date(year, 1, 1), date(year + 1, 1, 1)
    txs = (
        Transaction.query.filter(
            Transaction.user_id == user_id,
            Transaction.date >= start,
            Transaction.date < end,
        )
        .all()
    )
    inc_by_m, exp_by_m = defaultdict(int), defaultdict(int)
    for t in txs:
        if t.category.type == "income":
            inc_by_m[t.date.month] += t.amount
        else:
            exp_by_m[t.date.month] += t.amount

    labels = [f"Thg {m}" for m in range(1, 13)]
    full_dates = [f"Tháng {m}/{year}" for m in range(1, 13)]
    inc_series = [inc_by_m[m] for m in range(1, 13)]
    exp_series = [exp_by_m[m] for m in range(1, 13)]
    tot_inc, tot_exp = sum(inc_series), sum(exp_series)
    return {
        "labels": labels,
        "full_dates": full_dates,
        "income": inc_series,
        "expense": exp_series,
        "has_data": bool(tot_inc or tot_exp),
        "summary": {"income": tot_inc, "expense": tot_exp, "balance": tot_inc - tot_exp},
    }


# ---------- 5. Xuất Báo cáo Tháng ra Excel (.xlsx) ----------
def export_monthly_report_xlsx(month, user_id=None):
    """Xuất file .xlsx gộp cột cha Thu/Chi, tách cột con từng mục, màu xen kẽ và định dạng VND."""
    first, nxt = month_bounds(month)
    txs = list_transactions(month, user_id=user_id)
    user = get_user(user_id)

    visible = list_categories(user_id=user_id)
    seen_ids = {c.id for c in visible}
    for t in txs:
        if t.category_id not in seen_ids:
            visible.append(t.category)
            seen_ids.add(t.category_id)

    return build_monthly_xlsx_bytes(
        month=month,
        first_date=first,
        num_days=(nxt - first).days,
        inc_categories=[c for c in visible if c.type == "income"],
        exp_categories=[c for c in visible if c.type == "expense"],
        transactions=txs,
        username=user.username if user else "",
    )


def export_range_report_xlsx(start_month, end_month, user_id=None, title_override=None):
    """Xuất file .xlsx nhiều tháng (Sheet 1: Tổng hợp từng tháng, các sheet sau: chi tiết từng tháng)."""
    s_first, _ = month_bounds(start_month)
    e_first, e_next = month_bounds(end_month)
    if s_first > e_first:
        raise ValueError("Tháng bắt đầu phải nhỏ hơn hoặc bằng tháng kết thúc.")

    months_meta = []
    cur = s_first
    while cur <= e_first:
        _, nxt = month_bounds(cur.strftime("%Y-%m"))
        months_meta.append((cur, (nxt - cur).days))
        cur = nxt
        if len(months_meta) > 24:
            raise ValueError("Chỉ hỗ trợ xuất tối đa 24 tháng mỗi lần.")

    txs = (
        Transaction.query.filter(
            Transaction.user_id == user_id,
            Transaction.date >= s_first,
            Transaction.date < e_next,
        )
        .order_by(Transaction.date.asc(), Transaction.id.asc())
        .all()
    )
    user = get_user(user_id)
    visible = list_categories(user_id=user_id)
    seen_ids = {c.id for c in visible}
    for t in txs:
        if t.category_id not in seen_ids:
            visible.append(t.category)
            seen_ids.add(t.category_id)

    title = title_override or f"BÁO CÁO TỪ {s_first.strftime('%m/%Y')} ĐẾN {e_first.strftime('%m/%Y')}"
    return build_multi_month_xlsx_bytes(
        months_meta=months_meta,
        inc_categories=[c for c in visible if c.type == "income"],
        exp_categories=[c for c in visible if c.type == "expense"],
        transactions=txs,
        title_text=title,
        username=user.username if user else "",
    )


def export_yearly_report_xlsx(year, user_id=None):
    """Xuất file .xlsx cả năm (Sheet Tổng hợp 12 tháng + 12 sheet chi tiết từng tháng)."""
    return export_range_report_xlsx(
        f"{year}-01",
        f"{year}-12",
        user_id=user_id,
        title_override=f"BÁO CÁO THU CHI NĂM {year}",
    )
