from datetime import date

from flask import (
    Blueprint,
    Response,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from . import services

bp = Blueprint("main", __name__)

PUBLIC_ENDPOINTS = {"main.login", "main.register", "static"}


@bp.app_template_filter("vnd")
def vnd(n):
    return f"{n:,}".replace(",", ".") + " ₫"


@bp.app_template_filter("vnd_unit")
def vnd_unit(n):
    return f"{n:,}".replace(",", ".") + " vnđ"


@bp.before_app_request
def load_logged_in_user():
    uid = session.get("user_id")
    g.user = services.get_user(uid) if uid is not None else None
    if uid is not None and g.user is None:
        session.pop("user_id", None)
    if request.endpoint and request.endpoint not in PUBLIC_ENDPOINTS and g.user is None:
        return redirect(url_for("main.login"))


@bp.app_context_processor
def inject_current_user():
    return {"current_user": getattr(g, "user", None)}


def _current_month():
    month = request.values.get("month") or date.today().strftime("%Y-%m")
    try:
        services.month_bounds(month)
    except ValueError as e:
        flash(str(e), "error")
        month = date.today().strftime("%Y-%m")
    return month


# ---------- authentication routes ----------
@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user is not None:
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        try:
            user = services.authenticate_user(
                request.form.get("username", ""),
                request.form.get("password", ""),
            )
            session.clear()
            session["user_id"] = user.id
            flash(f"Xin chào, {user.username}!", "ok")
            return redirect(url_for("main.dashboard"))
        except ValueError as e:
            flash(str(e), "error")
    return render_template("auth.html", mode="login")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user is not None:
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        try:
            user = services.register_user(
                request.form.get("username", ""),
                request.form.get("password", ""),
                request.form.get("confirm_password"),
            )
            session.clear()
            session["user_id"] = user.id
            flash(f"Tạo tài khoản '{user.username}' thành công!", "ok")
            return redirect(url_for("main.dashboard"))
        except ValueError as e:
            flash(str(e), "error")
    return render_template("auth.html", mode="register")


@bp.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    flash("Đã đăng xuất.", "ok")
    return redirect(url_for("main.login"))


# ---------- main application routes ----------
@bp.route("/")
def dashboard():
    uid = g.user.id
    month = _current_month()
    today_obj = date.today()
    first_of_month, _ = services.month_bounds(month)
    default_month_date = (
        today_obj.isoformat()
        if today_obj.strftime("%Y-%m") == month
        else first_of_month.isoformat()
    )
    periods = services.multi_period_dashboard_data(month, today_date=today_obj, user_id=uid)
    chart = services.spending_by_category(month, user_id=uid)
    return render_template(
        "index.html",
        month=month,
        prev_month=services.shift_month(month, -1),
        next_month=services.shift_month(month, 1),
        today=today_obj.isoformat(),
        today_display=today_obj.strftime("%d/%m/%Y"),
        default_month_date=default_month_date,
        categories=services.list_categories(user_id=uid),
        transactions=services.list_transactions(month, user_id=uid),
        summary=services.month_summary(month, user_id=uid),
        insights=services.dashboard_insights(month, user_id=uid),
        budgets=services.budget_status(month, user_id=uid),
        budget_overview=services.budget_overview(month, user_id=uid),
        piggy=services.piggy_bank_summary(user_id=uid),
        periods=periods,
        chart_labels=[name for name, _ in chart],
        chart_values=[total for _, total in chart],
    )


@bp.route("/report")
def report():
    uid = g.user.id
    month = _current_month()
    data = services.month_report_data(month, user_id=uid)
    return render_template(
        "report.html",
        prev_nav=services.shift_month(month, -1),
        next_nav=services.shift_month(month, 1),
        **data,
    )


@bp.route("/transactions", methods=["POST"])
def create_transaction():
    uid = g.user.id
    month = request.form.get("date", "")[:7]
    try:
        services.add_transaction(
            request.form.get("amount"),
            request.form.get("date"),
            request.form.get("category_id", type=int),
            request.form.get("note", ""),
            user_id=uid,
        )
        flash("Đã thêm giao dịch.", "ok")
    except ValueError as e:
        flash(str(e), "error")
        month = ""
    return redirect(url_for("main.dashboard", month=month or None))


@bp.route("/transactions/<int:transaction_id>/delete", methods=["POST"])
def delete_transaction(transaction_id):
    uid = g.user.id
    try:
        services.delete_transaction(transaction_id, user_id=uid)
        flash("Đã xóa giao dịch.", "ok")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("main.dashboard", month=request.form.get("month")))


@bp.route("/budgets", methods=["POST"])
def create_budget():
    uid = g.user.id
    month = request.form.get("month")
    try:
        services.set_budget(
            request.form.get("category_id", type=int),
            month,
            request.form.get("limit"),
            user_id=uid,
        )
        flash("Đã lưu ngân sách.", "ok")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("main.dashboard", month=month))


@bp.route("/piggy", methods=["POST"])
def create_piggy():
    uid = g.user.id
    month = request.form.get("month") or request.form.get("date", "")[:7]
    try:
        services.add_piggy_saving(
            request.form.get("amount"),
            request.form.get("date"),
            request.form.get("note", ""),
            user_id=uid,
        )
        flash("Đã nạp vào Quỹ Heo Bích!", "ok")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("main.dashboard", month=month or None))


@bp.route("/piggy/<int:saving_id>/delete", methods=["POST"])
def delete_piggy(saving_id):
    uid = g.user.id
    month = request.form.get("month")
    try:
        services.delete_piggy_saving(saving_id, user_id=uid)
        flash("Đã xoá khoản nạp Heo Bích.", "ok")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("main.dashboard", month=month or None))


@bp.route("/transactions/<int:transaction_id>/edit", methods=["GET", "POST"])
def edit_transaction(transaction_id):
    uid = g.user.id
    try:
        t = services.get_transaction(transaction_id, user_id=uid)
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("main.dashboard"))

    categories = services.list_categories(user_id=uid)
    form_data = {
        "amount": t.amount,
        "date": t.date.isoformat(),
        "category_id": t.category_id,
        "note": t.note or "",
    }

    if request.method == "POST":
        form_data = {
            "amount": request.form.get("amount", ""),
            "date": request.form.get("date", ""),
            "category_id": request.form.get("category_id", type=int),
            "note": request.form.get("note", ""),
        }
        try:
            updated = services.update_transaction(
                transaction_id,
                form_data["amount"],
                form_data["date"],
                form_data["category_id"],
                form_data["note"],
                user_id=uid,
            )
            flash("Đã cập nhật giao dịch.", "ok")
            return redirect(url_for("main.dashboard", month=updated.date.strftime("%Y-%m")))
        except ValueError as e:
            flash(str(e), "error")

    return render_template(
        "edit_transaction.html",
        transaction=t,
        categories=categories,
        form_data=form_data,
        month=request.args.get("month") or t.date.strftime("%Y-%m"),
    )


@bp.route("/export")
def export_csv():
    uid = g.user.id
    month = request.args.get("month") or date.today().strftime("%Y-%m")
    try:
        csv_data = services.export_transactions_csv(month, user_id=uid)
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("main.dashboard"))
    return Response(
        csv_data,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename=giao-dich-{month}.csv"},
    )


@bp.route("/categories", methods=["GET", "POST"])
def categories_page():
    uid = g.user.id
    month = request.values.get("month") or date.today().strftime("%Y-%m")
    if request.method == "POST":
        try:
            services.add_category(request.form.get("name"), request.form.get("type"), user_id=uid)
            flash("Đã thêm danh mục.", "ok")
        except ValueError as e:
            flash(str(e), "error")
        return redirect(url_for("main.categories_page", month=month))

    return render_template("categories.html", categories=services.list_categories(user_id=uid), month=month)


@bp.route("/categories/<int:category_id>/delete", methods=["POST"])
def delete_category_route(category_id):
    uid = g.user.id
    month = request.form.get("month") or date.today().strftime("%Y-%m")
    try:
        services.delete_category(category_id, user_id=uid)
        flash("Đã xóa danh mục.", "ok")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("main.categories_page", month=month))
