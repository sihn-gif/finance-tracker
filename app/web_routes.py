from datetime import date

from flask import (
    Blueprint,
    Response,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from . import finance_service

bp = Blueprint("main", __name__)
PUBLIC_ENDPOINTS = {"main.login", "main.register", "main.admin_panel", "main.admin_logout", "static"}
VIETNAMESE_MONTHS = [(m, f"Tháng {m}") for m in range(1, 13)]


@bp.app_template_filter("vnd_unit")
def vnd_unit(n):
    return f"{n:,}".replace(",", ".") + " vnđ"


def _remember_account_in_session(user_id, remember_permanent=True):
    accounts = [uid for uid in session.get("logged_accounts", []) if isinstance(uid, int)]
    if user_id not in accounts:
        accounts.append(user_id)
    session["logged_accounts"] = accounts
    session["user_id"] = user_id
    session.permanent = bool(remember_permanent)


@bp.before_app_request
def load_logged_in_user():
    uid = session.get("user_id")
    g.user = finance_service.get_user(uid) if uid is not None else None
    if uid is not None and g.user is None:
        session.pop("user_id", None)
    if request.endpoint and request.endpoint not in PUBLIC_ENDPOINTS and g.user is None:
        return redirect(url_for("main.login"))


@bp.app_context_processor
def inject_current_user():
    curr = getattr(g, "user", None)
    other_accounts = []
    if curr is not None:
        ids = [uid for uid in session.get("logged_accounts", []) if uid != curr.id]
        other_accounts = finance_service.get_users_by_ids(ids)
    return {
        "current_user": curr,
        "other_accounts": other_accounts,
    }


def _current_month():
    month = request.values.get("month")
    if not month:
        y = request.values.get("year", type=int)
        m = request.values.get("m", type=int)
        if y and m and 1 <= m <= 12:
            month = f"{y:04d}-{m:02d}"
    month = month or date.today().strftime("%Y-%m")
    try:
        finance_service.month_bounds(month)
    except ValueError as e:
        flash(str(e), "error")
        month = date.today().strftime("%Y-%m")
    return month


@bp.route("/login", methods=["GET", "POST"])
def login():
    adding_account = request.values.get("add") == "1"
    if g.user is not None and not adding_account and request.method == "GET":
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        try:
            user = finance_service.authenticate_user(
                request.form.get("username", ""),
                request.form.get("password", ""),
            )
            remember = request.form.get("remember") == "1"
            _remember_account_in_session(user.id, remember_permanent=remember)
            flash("Đã đăng nhập.", "ok")
            return redirect(url_for("main.dashboard"))
        except ValueError as e:
            flash(str(e), "error")
    return render_template("login_register.html", mode="login", adding_account=adding_account)


@bp.route("/register", methods=["GET", "POST"])
def register():
    adding_account = request.values.get("add") == "1"
    if g.user is not None and not adding_account and request.method == "GET":
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        try:
            user = finance_service.register_user(
                request.form.get("username", ""),
                request.form.get("password", ""),
                request.form.get("confirm_password"),
            )
            _remember_account_in_session(user.id, remember_permanent=True)
            flash("Đã tạo tài khoản và đăng nhập.", "ok")
            return redirect(url_for("main.dashboard"))
        except ValueError as e:
            flash(str(e), "error")
    return render_template("login_register.html", mode="register", adding_account=adding_account)


@bp.route("/switch-to/<int:target_user_id>", methods=["POST", "GET"])
def switch_to_account(target_user_id):
    """Đổi nhanh giữa các tài khoản đã đăng nhập trên trình duyệt mà không cần nhập lại mật khẩu."""
    allowed_ids = session.get("logged_accounts", [])
    target = finance_service.get_user(target_user_id) if target_user_id in allowed_ids else None
    if target is None:
        flash("Phiên tài khoản không hợp lệ, vui lòng đăng nhập lại.", "error")
        return redirect(url_for("main.login", add=1))
    session["user_id"] = target.id
    flash(f"Đã chuyển sang tài khoản {target.username}.", "ok")
    return redirect(url_for("main.dashboard"))


@bp.route("/add-account")
def add_account():
    """Đăng nhập thêm tài khoản thứ 2, 3... vào trình duyệt để chuyển nhanh."""
    return redirect(url_for("main.login", add=1))


@bp.route("/logout", methods=["GET", "POST"])
def logout():
    curr_id = session.get("user_id")
    remaining = [uid for uid in session.get("logged_accounts", []) if uid != curr_id]
    if remaining:
        next_user = finance_service.get_user(remaining[-1])
        if next_user:
            session["logged_accounts"] = remaining
            session["user_id"] = next_user.id
            flash(f"Đã đăng xuất tài khoản cũ, chuyển sang {next_user.username}.", "ok")
            return redirect(url_for("main.dashboard"))
    session.clear()
    flash("Đã đăng xuất.", "ok")
    return redirect(url_for("main.login"))


@bp.route("/")
def dashboard():
    uid = g.user.id
    month = _current_month()
    today_obj = date.today()
    first_of_month, _ = finance_service.month_bounds(month)
    default_date = (
        today_obj.isoformat() if today_obj.strftime("%Y-%m") == month else first_of_month.isoformat()
    )
    saved_tx_date = session.pop("last_tx_date", None)
    if saved_tx_date and saved_tx_date[:7] == month:
        default_date = saved_tx_date

    req_kind = request.args.get("kind")
    if req_kind in ("income", "expense"):
        session["active_kind"] = req_kind
    active_kind = session.get("active_kind") if session.get("active_kind") in ("income", "expense") else "expense"
    active_cat_id = session.get("active_cat_id")
    cur_year = first_of_month.year
    base_year = today_obj.year
    year_choices = sorted(set(range(base_year - 4, base_year + 5)) | {cur_year})

    chart_data = finance_service.daily_bar_chart_data(month, user_id=uid)
    tx_history = list(reversed(finance_service.list_transactions(month, user_id=uid)))
    return render_template(
        "expense_dashboard.html",
        month=month,
        month_num=first_of_month.month,
        year_num=cur_year,
        vietnamese_months=VIETNAMESE_MONTHS,
        year_choices=year_choices,
        prev_month=finance_service.shift_month(month, -1),
        next_month=finance_service.shift_month(month, 1),
        today=today_obj.isoformat(),
        default_date=default_date,
        categories=finance_service.list_categories(user_id=uid),
        transactions=tx_history,
        summary=chart_data["summary"],
        daily_chart=chart_data,
        active_kind=active_kind,
        active_cat_id=active_cat_id,
    )


@bp.route("/transactions", methods=["POST"])
def create_transaction():
    month = request.form.get("date", "")[:7]
    req_kind = request.form.get("kind")
    saved_kind = req_kind if req_kind in ("income", "expense") else session.get("active_kind", "expense")
    req_cid = request.form.get("category_id", type=int)
    if req_cid:
        session["active_cat_id"] = req_cid
    try:
        tx = finance_service.add_transaction(
            request.form.get("amount"),
            request.form.get("date"),
            req_cid,
            request.form.get("note", ""),
            user_id=g.user.id,
        )
        saved_kind = tx.category.type
        session["active_kind"] = saved_kind
        session["active_cat_id"] = tx.category_id
        session["last_tx_date"] = tx.date.isoformat()
        flash("Đã lưu giao dịch.", "ok")
    except ValueError as e:
        session["active_kind"] = saved_kind
        flash(str(e), "error")
        month = ""
    return redirect(url_for("main.dashboard", month=month or None, kind=saved_kind))


@bp.route("/transactions/<int:transaction_id>/edit", methods=["POST"])
def edit_transaction(transaction_id):
    month = request.form.get("month") or request.form.get("date", "")[:7]
    try:
        updated = finance_service.update_transaction(
            transaction_id,
            request.form.get("amount"),
            request.form.get("date"),
            request.form.get("category_id", type=int),
            request.form.get("note", ""),
            user_id=g.user.id,
        )
        flash("Đã cập nhật giao dịch.", "ok")
        month = updated.date.strftime("%Y-%m")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("main.dashboard", month=month or None))


@bp.route("/transactions/<int:transaction_id>/delete", methods=["POST"])
def delete_transaction(transaction_id):
    try:
        finance_service.delete_transaction(transaction_id, user_id=g.user.id)
        flash("Đã xoá giao dịch.", "ok")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("main.dashboard", month=request.form.get("month") or None))


@bp.route("/transactions/bulk-delete", methods=["POST"])
def bulk_delete_transactions():
    try:
        n = finance_service.delete_transactions(request.form.getlist("ids"), user_id=g.user.id)
        flash(f"Đã xoá {n} giao dịch.", "ok")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("main.dashboard", month=request.form.get("month") or None))


@bp.route("/categories/quick", methods=["POST"])
def quick_add_category():
    payload = request.get_json(silent=True) or request.form
    try:
        c = finance_service.add_category(
            payload.get("name", ""),
            payload.get("type", ""),
            user_id=g.user.id,
        )
        if request.is_json:
            return jsonify({"ok": True, "category": {"id": c.id, "name": c.name, "type": c.type}})
        flash(f"Đã thêm mục '{c.name}'.", "ok")
    except ValueError as e:
        if request.is_json:
            return jsonify({"ok": False, "error": str(e)}), 400
        flash(str(e), "error")
    return redirect(url_for("main.dashboard", month=payload.get("month")))


@bp.route("/categories/<int:category_id>/remove", methods=["POST"])
def remove_category(category_id):
    try:
        finance_service.remove_category_for_user(category_id, user_id=g.user.id)
        return jsonify({"ok": True})
    except ValueError as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@bp.route("/export")
def export_csv():
    mode = request.args.get("mode", "month")
    try:
        if mode == "year":
            yr = request.args.get("year", type=int) or date.today().year
            xlsx_bytes = finance_service.export_yearly_report_xlsx(yr, user_id=g.user.id)
            fname = f"bao-cao-nam-{yr}.xlsx"
        elif mode == "range":
            s_m = request.args.get("start_month") or date.today().strftime("%Y-%m")
            e_m = request.args.get("end_month") or s_m
            xlsx_bytes = finance_service.export_range_report_xlsx(s_m, e_m, user_id=g.user.id)
            fname = f"bao-cao-{s_m}-den-{e_m}.xlsx"
        else:
            month = request.args.get("month") or date.today().strftime("%Y-%m")
            xlsx_bytes = finance_service.export_monthly_report_xlsx(month, user_id=g.user.id)
            fname = f"bao-cao-{month}.xlsx"
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("main.dashboard"))
    return Response(
        xlsx_bytes,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={fname}"},
    )


@bp.route("/admin", methods=["GET", "POST"])
def admin_panel():
    if request.method == "POST":
        action = request.form.get("action", "")
        if action == "login":
            u = (request.form.get("username") or "").strip()
            p = request.form.get("password") or ""
            if u == "admin" and p == "admin":
                session["is_admin"] = True
                flash("Đã đăng nhập quyền Admin.", "ok")
            else:
                flash("Sai tài khoản hoặc mật khẩu Admin.", "error")
            return redirect(url_for("main.admin_panel"))

        if not session.get("is_admin"):
            flash("Vui lòng đăng nhập Admin.", "error")
            return redirect(url_for("main.admin_panel"))

        try:
            if action == "create":
                created = finance_service.register_user(
                    request.form.get("username", ""),
                    request.form.get("password", ""),
                )
                flash(f"Đã tạo tài khoản '{created.username}'.", "ok")
            elif action == "delete":
                uid = request.form.get("user_id", type=int)
                u = finance_service.get_user(uid)
                if not u:
                    raise ValueError("Tài khoản không tồn tại.")
                finance_service.db.session.delete(u)
                finance_service.db.session.commit()
                flash(f"Đã xoá tài khoản '{u.username}'.", "ok")
        except ValueError as e:
            flash(str(e), "error")
        return redirect(url_for("main.admin_panel"))

    is_admin = bool(session.get("is_admin"))
    users_stats = []
    if is_admin:
        for u in finance_service.User.query.order_by(finance_service.User.id.asc()).all():
            cnt = finance_service.Transaction.query.filter_by(user_id=u.id).count()
            users_stats.append((u, cnt))
    return render_template("admin_users.html", is_admin=is_admin, users_stats=users_stats)


@bp.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect(url_for("main.admin_panel"))


@bp.route("/api/chart")
def api_chart():
    uid = g.user.id
    mode = request.args.get("mode", "month")
    try:
        if mode == "day":
            day_iso = request.args.get("date") or date.today().isoformat()
            d = finance_service.parse_date(day_iso)
            data = finance_service.single_day_bar_chart_data(day_iso, user_id=uid)
            data["title"] = f"Biểu đồ giao dịch · Ngày {d.day:02d}/{d.month:02d}/{d.year}"
            return jsonify(data)
        if mode == "year":
            yr = request.args.get("year", type=int) or date.today().year
            data = finance_service.yearly_bar_chart_data(yr, user_id=uid)
            data["title"] = f"Biểu đồ cột theo năm · Năm {yr}"
            return jsonify(data)
        month = request.args.get("month") or date.today().strftime("%Y-%m")
        first, _ = finance_service.month_bounds(month)
        data = finance_service.daily_bar_chart_data(month, user_id=uid)
        data["title"] = f"Biểu đồ cột theo ngày · Tháng {first.month}/{first.year}"
        return jsonify(data)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
