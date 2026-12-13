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
PUBLIC_ENDPOINTS = {"main.login", "main.register", "static"}

VIETNAMESE_MONTHS = [(m, f"Tháng {m}") for m in range(1, 13)]


@bp.app_template_filter("vnd_unit")
def vnd_unit(n):
    return f"{n:,}".replace(",", ".") + " vnđ"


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
    return {"current_user": getattr(g, "user", None)}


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
    if g.user is not None:
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        try:
            user = finance_service.authenticate_user(
                request.form.get("username", ""),
                request.form.get("password", ""),
            )
            session.clear()
            session["user_id"] = user.id
            flash(f"Xin chào, {user.username}!", "ok")
            return redirect(url_for("main.dashboard"))
        except ValueError as e:
            flash(str(e), "error")
    return render_template("login_register.html", mode="login", switched=request.args.get("switch") == "1")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user is not None:
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        try:
            user = finance_service.register_user(
                request.form.get("username", ""),
                request.form.get("password", ""),
                request.form.get("confirm_password"),
            )
            session.clear()
            session["user_id"] = user.id
            flash(f"Đã tạo tài khoản '{user.username}'!", "ok")
            return redirect(url_for("main.dashboard"))
        except ValueError as e:
            flash(str(e), "error")
    return render_template("login_register.html", mode="register", switched=False)


@bp.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    flash("Đã đăng xuất.", "ok")
    return redirect(url_for("main.login"))


@bp.route("/switch-account", methods=["GET", "POST"])
def switch_account():
    session.clear()
    return redirect(url_for("main.login", switch=1))


@bp.route("/")
def dashboard():
    uid = g.user.id
    month = _current_month()
    today_obj = date.today()
    first_of_month, _ = finance_service.month_bounds(month)
    default_date = (
        today_obj.isoformat() if today_obj.strftime("%Y-%m") == month else first_of_month.isoformat()
    )
    cur_year = first_of_month.year
    base_year = today_obj.year
    year_choices = sorted(set(range(base_year - 3, base_year + 4)) | {cur_year})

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
        summary=finance_service.month_summary(month, user_id=uid),
        daily_chart=finance_service.daily_bar_chart_data(month, user_id=uid),
    )


@bp.route("/transactions", methods=["POST"])
def create_transaction():
    month = request.form.get("date", "")[:7]
    try:
        finance_service.add_transaction(
            request.form.get("amount"),
            request.form.get("date"),
            request.form.get("category_id", type=int),
            request.form.get("note", ""),
            user_id=g.user.id,
        )
        flash("Đã lưu giao dịch.", "ok")
    except ValueError as e:
        flash(str(e), "error")
        month = ""
    return redirect(url_for("main.dashboard", month=month or None))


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


@bp.route("/export")
def export_csv():
    month = request.args.get("month") or date.today().strftime("%Y-%m")
    try:
        csv_data = finance_service.export_monthly_report_csv(month, user_id=g.user.id)
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("main.dashboard"))
    return Response(
        csv_data,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename=bao-cao-{month}.csv"},
    )
