import pytest

from app import create_app, services
from app.models import Category


@pytest.fixture
def app():
    app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True})
    with app.app_context():
        yield app


def cat(name):
    return Category.query.filter_by(name=name).one().id


# ----- validation -----
@pytest.mark.parametrize("bad", [0, -5, "abc", None, ""])
def test_amount_must_be_positive_integer(app, bad):
    with pytest.raises(ValueError):
        services.add_transaction(bad, "2026-11-01", cat("Ăn uống"))


@pytest.mark.parametrize("bad", ["2026-13-01", "01/11/2026", "", None])
def test_invalid_date_rejected(app, bad):
    with pytest.raises(ValueError):
        services.add_transaction(1000, bad, cat("Ăn uống"))


def test_unknown_category_rejected(app):
    with pytest.raises(ValueError):
        services.add_transaction(1000, "2026-11-01", 9999)


# ----- reports -----
def test_empty_month_summary_is_zero(app):
    assert services.month_summary("2026-11") == {"income": 0, "expense": 0, "balance": 0}


def test_month_summary_and_boundaries(app):
    services.add_transaction(10_000_000, "2026-11-01", cat("Lương"))
    services.add_transaction(100_000, "2026-11-30", cat("Ăn uống"))
    services.add_transaction(999_999, "2026-12-01", cat("Ăn uống"))  # tháng sau, không tính
    services.add_transaction(999_999, "2026-10-31", cat("Ăn uống"))  # tháng trước, không tính
    assert services.month_summary("2026-11") == {"income": 10_000_000, "expense": 100_000, "balance": 9_900_000}


def test_december_rolls_over_to_next_year(app):
    services.add_transaction(5000, "2026-12-31", cat("Đi lại"))
    services.add_transaction(7000, "2027-01-01", cat("Đi lại"))
    assert services.month_summary("2026-12")["expense"] == 5000


def test_spending_by_category_sorted(app):
    services.add_transaction(50_000, "2026-11-02", cat("Ăn uống"))
    services.add_transaction(30_000, "2026-11-03", cat("Ăn uống"))
    services.add_transaction(200_000, "2026-11-04", cat("Giải trí"))
    assert services.spending_by_category("2026-11") == [("Giải trí", 200_000), ("Ăn uống", 80_000)]


# ----- budgets -----
@pytest.mark.parametrize("spent,limit,level", [
    (0, 100, "ok"), (79, 100, "ok"), (80, 100, "warning"), (99, 100, "warning"),
    (100, 100, "exceeded"), (150, 100, "exceeded"),
])
def test_budget_levels(spent, limit, level):
    assert services.budget_level(spent, limit) == level


def test_budget_status_reflects_spending(app):
    services.set_budget(cat("Ăn uống"), "2026-11", 1_000_000)
    services.add_transaction(850_000, "2026-11-10", cat("Ăn uống"))
    [status] = services.budget_status("2026-11")
    assert status["percent"] == 85 and status["level"] == "warning"


def test_duplicate_budget_rejected(app):
    services.set_budget(cat("Ăn uống"), "2026-11", 1_000_000)
    with pytest.raises(ValueError):
        services.set_budget(cat("Ăn uống"), "2026-11", 2_000_000)


def test_budget_only_for_expense_categories(app):
    with pytest.raises(ValueError):
        services.set_budget(cat("Lương"), "2026-11", 1_000_000)


def test_delete_transaction(app):
    t = services.add_transaction(1000, "2026-11-01", cat("Ăn uống"))
    services.delete_transaction(t.id)
    assert services.list_transactions("2026-11") == []
    with pytest.raises(ValueError):
        services.delete_transaction(t.id)


def test_dashboard_page_loads(app):
    services.add_transaction(1000, "2026-11-01", cat("Ăn uống"))
    r = app.test_client().get("/?month=2026-11")
    assert r.status_code == 200 and "Sổ chi tiêu".encode() in r.data


# ----- update transaction (US4) -----
def test_update_transaction_success(app):
    t = services.add_transaction(50_000, "2026-11-05", cat("Ăn uống"), "Bún bò")
    updated = services.update_transaction(t.id, 75_000, "2026-11-06", cat("Đi lại"), "Grab")
    assert updated.amount == 75_000
    assert updated.date.isoformat() == "2026-11-06"
    assert updated.category_id == cat("Đi lại")
    assert updated.note == "Grab"


@pytest.mark.parametrize("bad", [0, -100, "abc", None, ""])
def test_update_transaction_invalid_amount(app, bad):
    t = services.add_transaction(50_000, "2026-11-05", cat("Ăn uống"))
    with pytest.raises(ValueError):
        services.update_transaction(t.id, bad, "2026-11-05", cat("Ăn uống"))


def test_update_transaction_invalid_date(app):
    t = services.add_transaction(50_000, "2026-11-05", cat("Ăn uống"))
    with pytest.raises(ValueError):
        services.update_transaction(t.id, 50_000, "05/11/2026", cat("Ăn uống"))


def test_update_transaction_unknown_category(app):
    t = services.add_transaction(50_000, "2026-11-05", cat("Ăn uống"))
    with pytest.raises(ValueError):
        services.update_transaction(t.id, 50_000, "2026-11-05", 9999)


def test_update_transaction_not_found(app):
    with pytest.raises(ValueError):
        services.update_transaction(9999, 50_000, "2026-11-05", cat("Ăn uống"))


def test_update_transaction_updates_month_summary_and_move_month(app):
    t = services.add_transaction(100_000, "2026-11-10", cat("Ăn uống"))
    assert services.month_summary("2026-11")["expense"] == 100_000

    services.update_transaction(t.id, 250_000, "2026-11-10", cat("Ăn uống"))
    assert services.month_summary("2026-11")["expense"] == 250_000

    services.update_transaction(t.id, 250_000, "2026-12-01", cat("Ăn uống"))
    assert services.month_summary("2026-11")["expense"] == 0
    assert services.month_summary("2026-12")["expense"] == 250_000


def test_edit_transaction_routes(app):
    t = services.add_transaction(50_000, "2026-11-05", cat("Ăn uống"), "Phở")
    client = app.test_client()

    r_dash = client.get("/?month=2026-11")
    assert f"/transactions/{t.id}/edit".encode() in r_dash.data

    r_get = client.get(f"/transactions/{t.id}/edit")
    assert r_get.status_code == 200 and "Sửa giao dịch".encode() in r_get.data

    r_post = client.post(
        f"/transactions/{t.id}/edit",
        data={"amount": "80000", "date": "2026-12-02", "category_id": cat("Đi lại"), "note": "Xe buýt"},
        follow_redirects=False,
    )
    assert r_post.status_code == 302
    assert "month=2026-12" in r_post.headers["Location"]
    assert services.get_transaction(t.id).amount == 80_000

    r_bad = client.post(
        f"/transactions/{t.id}/edit",
        data={"amount": "-5", "date": "2026-12-02", "category_id": cat("Đi lại"), "note": ""},
    )
    assert r_bad.status_code == 200 and "Số tiền phải lớn hơn 0".encode() in r_bad.data

    r_missing = client.get("/transactions/9999/edit")
    assert r_missing.status_code == 302


# ----- export csv (US9) -----
def test_export_csv_with_data_and_special_chars(app):
    services.add_transaction(12_000_000, "2026-11-01", cat("Lương"), "Lương tháng 11")
    services.add_transaction(55_000, "2026-11-05", cat("Ăn uống"), 'Cơm tấm, "đặc biệt"')
    csv_text = services.export_transactions_csv("2026-11")
    assert csv_text.startswith("\ufeff")
    lines = csv_text.lstrip("\ufeff").splitlines()
    assert lines[0] == "Ngày,Loại,Danh mục,Ghi chú,Số tiền"
    assert lines[1] == '2026-11-05,Chi,Ăn uống,"Cơm tấm, ""đặc biệt""",55000'
    assert lines[2] == "2026-11-01,Thu,Lương,Lương tháng 11,12000000"


def test_export_csv_empty_month_header_only(app):
    csv_text = services.export_transactions_csv("2026-02")
    lines = csv_text.lstrip("\ufeff").splitlines()
    assert lines == ["Ngày,Loại,Danh mục,Ghi chú,Số tiền"]


def test_export_csv_route(app):
    services.add_transaction(30_000, "2026-11-03", cat("Đi lại"), "Gửi xe")
    client = app.test_client()

    r_ok = client.get("/export?month=2026-11")
    assert r_ok.status_code == 200
    assert "giao-dich-2026-11.csv" in r_ok.headers["Content-Disposition"]
    assert r_ok.data.startswith(b"\xef\xbb\xbf")
    assert "Gửi xe".encode() in r_ok.data

    r_bad = client.get("/export?month=2026-99")
    assert r_bad.status_code == 302

    r_dash = client.get("/?month=2026-11")
    assert "/export?month=2026-11".encode() in r_dash.data


# ----- additional edge cases & route tests -----
def test_note_over_200_chars_truncated(app):
    long_note = "a" * 250
    t = services.add_transaction(20_000, "2026-11-08", cat("Ăn uống"), long_note)
    assert len(t.note) == 200
    assert t.note == "a" * 200

    updated = services.update_transaction(t.id, 25_000, "2026-11-08", cat("Ăn uống"), "b" * 230)
    assert len(updated.note) == 200
    assert updated.note == "b" * 200


@pytest.mark.parametrize("bad_limit", [0, -10_000])
def test_budget_limit_must_be_positive(app, bad_limit):
    with pytest.raises(ValueError):
        services.set_budget(cat("Ăn uống"), "2026-11", bad_limit)


def test_create_budget_and_delete_transaction_routes(app):
    client = app.test_client()

    r_create = client.post(
        "/transactions",
        data={"amount": "45000", "date": "2026-11-12", "category_id": cat("Ăn uống"), "note": "Cơm trưa"},
        follow_redirects=False,
    )
    assert r_create.status_code == 302
    assert "month=2026-11" in r_create.headers["Location"]
    txs = services.list_transactions("2026-11")
    assert len(txs) == 1 and txs[0].amount == 45_000

    r_bad_create = client.post(
        "/transactions",
        data={"amount": "0", "date": "2026-11-12", "category_id": cat("Ăn uống"), "note": ""},
        follow_redirects=True,
    )
    assert r_bad_create.status_code == 200
    assert "Số tiền phải lớn hơn 0".encode() in r_bad_create.data

    r_budget = client.post(
        "/budgets",
        data={"category_id": cat("Ăn uống"), "month": "2026-11", "limit": "500000"},
        follow_redirects=False,
    )
    assert r_budget.status_code == 302
    assert len(services.budget_status("2026-11")) == 1

    r_del = client.post(
        f"/transactions/{txs[0].id}/delete",
        data={"month": "2026-11"},
        follow_redirects=False,
    )
    assert r_del.status_code == 302
    assert services.list_transactions("2026-11") == []

    r_bad_month = client.get("/?month=2026-99")
    assert r_bad_month.status_code == 200
    assert "Tháng không hợp lệ".encode() in r_bad_month.data


def test_secret_key_reads_from_env(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret-xyz")
    app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True})
    assert app.config["SECRET_KEY"] == "test-secret-xyz"


# ----- categories management -----
def test_add_category_success(app):
    c = services.add_category("Thú cưng", "expense")
    assert c.name == "Thú cưng" and c.type == "expense"
    c2 = services.add_category("  Thưởng  ", "income")
    assert c2.name == "Thưởng" and c2.type == "income"


@pytest.mark.parametrize("name,type_", [
    ("", "expense"),
    ("   ", "income"),
    ("Ăn uống", "expense"),
    ("ăn uống", "expense"),
    ("Hợp lệ", "other"),
])
def test_add_category_validation(app, name, type_):
    with pytest.raises(ValueError):
        services.add_category(name, type_)


def test_delete_category_rules(app):
    unused = services.add_category("Du lịch", "expense")
    services.delete_category(unused.id)
    assert all(c.name != "Du lịch" for c in services.list_categories())

    with_tx = services.add_category("Mua sắm", "expense")
    services.add_transaction(100_000, "2026-11-10", with_tx.id)
    with pytest.raises(ValueError):
        services.delete_category(with_tx.id)

    with_budget = services.add_category("Y tế", "expense")
    services.set_budget(with_budget.id, "2026-11", 500_000)
    with pytest.raises(ValueError):
        services.delete_category(with_budget.id)

    with pytest.raises(ValueError):
        services.delete_category(9999)


def test_category_routes(app):
    client = app.test_client()
    r_get = client.get("/categories")
    assert r_get.status_code == 200 and "Quản lý danh mục".encode() in r_get.data

    r_add = client.post("/categories", data={"name": "Từ thiện", "type": "expense"}, follow_redirects=True)
    assert r_add.status_code == 200 and "Từ thiện".encode() in r_add.data

    cid = cat("Từ thiện")
    r_del = client.post(f"/categories/{cid}/delete", follow_redirects=True)
    assert r_del.status_code == 200 and "Đã xóa danh mục".encode() in r_del.data


# ----- MoMo insights, budget overview & monthly report (US8) -----
def test_shift_month_across_year_boundaries(app):
    assert services.shift_month("2026-01", -1) == "2025-12"
    assert services.shift_month("2025-12", 1) == "2026-01"
    assert services.shift_month("2026-11", -5) == "2026-06"


def test_dashboard_insights_and_budget_overview(app):
    services.add_transaction(10_000_000, "2026-11-01", cat("Lương"))
    services.add_transaction(3_000_000, "2026-11-02", cat("Nhà ở"))
    services.add_transaction(1_500_000, "2026-11-05", cat("Ăn uống"))
    services.set_budget(cat("Ăn uống"), "2026-11", 2_000_000)

    ins = services.dashboard_insights("2026-11")
    assert ins["saving_rate"] == 55.0
    assert ins["expense_ratio"] == 45.0
    assert ins["avg_daily_expense"] == round(4_500_000 / 30)
    assert ins["top_category"]["name"] == "Nhà ở"
    assert len(ins["breakdown"]) == 2

    ov = services.budget_overview("2026-11")
    assert ov["total_limit"] == 2_000_000
    assert ov["total_spent"] == 1_500_000
    assert ov["total_remaining"] == 500_000
    assert ov["percent"] == 75


def test_month_report_data_and_route(app):
    services.add_transaction(8_000_000, "2025-12-10", cat("Lương"))
    services.add_transaction(2_000_000, "2025-12-15", cat("Ăn uống"))
    services.add_transaction(10_000_000, "2026-01-05", cat("Lương"))
    services.add_transaction(1_000_000, "2026-01-08", cat("Ăn uống"))

    rep = services.month_report_data("2026-01")
    assert rep["prev_month"] == "2025-12"
    assert rep["comparison"]["income"]["pct"] == 25.0
    assert rep["comparison"]["expense"]["pct"] == -50.0
    assert len(rep["trend_labels"]) == 6

    r = app.test_client().get("/report?month=2026-01")
    assert r.status_code == 200
    assert "Báo cáo tháng 2026-01".encode() in r.data
    assert "2025-12".encode() in r.data
