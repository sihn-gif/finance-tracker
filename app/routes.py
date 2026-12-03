from datetime import date

from flask import Blueprint, Response, flash, redirect, render_template, request, url_for

from . import services
from .models import Category

bp = Blueprint("main", __name__)


@bp.app_template_filter("vnd")
def vnd(n):
    return f"{n:,}".replace(",", ".") + " ₫"


def _current_month():
    month = request.values.get("month") or date.today().strftime("%Y-%m")
    try:
        services.month_bounds(month)
    except ValueError as e:
        flash(str(e), "error")
        month = date.today().strftime("%Y-%m")
    return month


def _shift_month(month, delta):
    """Dịch chuỗi 'YYYY-MM' tiến/lùi theo số tháng delta (VD: '2026-01', -1 -> '2025-12')."""
    year, m = map(int, month.split("-"))
    total = year * 12 + (m - 1) + delta
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


def _diff_info(curr, prev):
    """Tính chênh lệch và % thay đổi so với tháng trước (chặn lỗi chia cho 0)."""
    diff = curr - prev
    pct = round(diff * 100 / prev, 1) if prev > 0 else None
    return {"diff": diff, "pct": pct}


@bp.route("/")
def dashboard():
    month = _current_month()
    chart = services.spending_by_category(month)
    return render_template(
        "index.html",
        month=month,
        prev_month=services.shift_month(month, -1),
        next_month=services.shift_month(month, 1),
        today=date.today().isoformat(),
        categories=services.list_categories(),
        transactions=services.list_transactions(month),
        summary=services.month_summary(month),
        insights=services.dashboard_insights(month),
        budgets=services.budget_status(month),
        budget_overview=services.budget_overview(month),
        chart_labels=[name for name, _ in chart],
        chart_values=[total for _, total in chart],
    )


@bp.route("/report")
def report():
    month = _current_month()
    data = services.month_report_data(month)
    return render_template(
        "report.html",
        prev_nav=services.shift_month(month, -1),
        next_nav=services.shift_month(month, 1),
        **data,
    )


@bp.route("/transactions", methods=["POST"])
def create_transaction():
    month = request.form.get("date", "")[:7]
    try:
        services.add_transaction(
            request.form.get("amount"),
            request.form.get("date"),
            request.form.get("category_id", type=int),
            request.form.get("note", ""),
        )
        flash("Đã thêm giao dịch.", "ok")
    except ValueError as e:
        flash(str(e), "error")
        month = ""
    return redirect(url_for("main.dashboard", month=month or None))


@bp.route("/transactions/<int:transaction_id>/delete", methods=["POST"])
def delete_transaction(transaction_id):
    try:
        services.delete_transaction(transaction_id)
        flash("Đã xóa giao dịch.", "ok")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("main.dashboard", month=request.form.get("month")))


@bp.route("/budgets", methods=["POST"])
def create_budget():
    month = request.form.get("month")
    try:
        services.set_budget(request.form.get("category_id", type=int), month, request.form.get("limit"))
        flash("Đã lưu ngân sách.", "ok")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("main.dashboard", month=month))


@bp.route("/transactions/<int:transaction_id>/edit", methods=["GET", "POST"])
def edit_transaction(transaction_id):
    try:
        t = services.get_transaction(transaction_id)
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("main.dashboard"))

    categories = Category.query.order_by(Category.type.desc(), Category.name).all()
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
    month = request.args.get("month") or date.today().strftime("%Y-%m")
    try:
        csv_data = services.export_transactions_csv(month)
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
    month = request.values.get("month") or date.today().strftime("%Y-%m")
    if request.method == "POST":
        try:
            services.add_category(request.form.get("name"), request.form.get("type"))
            flash("Đã thêm danh mục.", "ok")
        except ValueError as e:
            flash(str(e), "error")
        return redirect(url_for("main.categories_page", month=month))

    return render_template("categories.html", categories=services.list_categories(), month=month)


@bp.route("/categories/<int:category_id>/delete", methods=["POST"])
def delete_category_route(category_id):
    month = request.form.get("month") or date.today().strftime("%Y-%m")
    try:
        services.delete_category(category_id)
        flash("Đã xóa danh mục.", "ok")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("main.categories_page", month=month))
