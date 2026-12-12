from datetime import date

import pytest

from app import create_app, services
from app.models import Category


@pytest.fixture
def app():
    app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True})
    with app.app_context():
        yield app


def cat(name, user_id=None):
    q = Category.query.filter_by(name=name)
    if user_id is not None:
        q = q.filter((Category.user_id.is_(None)) | (Category.user_id == user_id))
    return q.one().id


def login_new_user(app, username="tester", password="secret"):
    user = services.register_user(username, password)
    client = app.test_client()
    client.post("/login", data={"username": username, "password": password})
    return client, user


# ----- validation -----
@pytest.mark.parametrize("bad", [0, -5, "abc", None, "", True, "12.5"])
def test_amount_must_be_positive_integer(app, bad):
    with pytest.raises(ValueError):
        services.add_transaction(bad, "2026-11-01", cat("Ăn uống"))


def test_parse_amount_supports_dot_formatted_vnd(app):
    assert services.parse_amount("1.000.000") == 1_000_000
    assert services.parse_amount("50.000") == 50_000
    assert services.parse_amount("2.350.000") == 2_350_000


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


def test_multi_period_day_week_month_year_analytics(app):
    ref = date(2026, 11, 18)  # Wednesday (week: 2026-11-16 .. 2026-11-22)
    services.add_transaction(50_000, "2026-11-18", cat("Ăn uống"))     # day + week + month + year
    services.add_transaction(150_000, "2026-11-16", cat("Đi lại"))     # week + month + year
    services.add_transaction(300_000, "2026-11-02", cat("Giải trí"))   # month + year
    services.add_transaction(1_000_000, "2026-05-10", cat("Nhà ở"))    # year only

    periods = services.multi_period_dashboard_data("2026-11", today_date=ref)
    assert periods["day"]["summary"]["expense"] == 50_000
    assert periods["week"]["summary"]["expense"] == 200_000
    assert periods["month"]["summary"]["expense"] == 500_000
    assert periods["year"]["summary"]["expense"] == 1_500_000
    assert periods["year"]["labels"][0] == "Nhà ở"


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


def test_unauthenticated_redirects_to_login(app):
    r = app.test_client().get("/")
    assert r.status_code == 302
    assert "/login" in r.headers["Location"]


def test_dashboard_page_loads(app):
    client, user = login_new_user(app)
    services.add_transaction(1000, "2026-11-01", cat("Ăn uống"), user_id=user.id)
    r = client.get("/?month=2026-11")
    assert r.status_code == 200 and "Sổ chi tiêu".encode() in r.data


# ----- authentication & per-user isolation -----
@pytest.mark.parametrize("username,pw,confirm", [
    ("ab", "1234", "1234"),
    ("has space", "1234", "1234"),
    ("validuser", "123", "123"),
    ("validuser", "1234", "9999"),
])
def test_register_user_validation(app, username, pw, confirm):
    with pytest.raises(ValueError):
        services.register_user(username, pw, confirm)


def test_register_duplicate_and_authenticate(app):
    u = services.register_user("SinhIU", "pass123")
    assert u.username == "SinhIU"
    with pytest.raises(ValueError):
        services.register_user("sinhiu", "otherpass")
    assert services.authenticate_user("sinhiu", "pass123").id == u.id
    with pytest.raises(ValueError):
        services.authenticate_user("sinhiu", "wrong")


def test_multi_user_complete_isolation(app):
    client_a, alice = login_new_user(app, "alice", "1234")
    tx_a = services.add_transaction(500_000, "2026-11-10", cat("Ăn uống"), "Của Alice", user_id=alice.id)
    services.set_budget(cat("Ăn uống"), "2026-11", 2_000_000, user_id=alice.id)
    cat_a = services.add_category("Alice Riêng", "expense", user_id=alice.id)

    client_b, bob = login_new_user(app, "bob", "5678")
    assert services.month_summary("2026-11", user_id=bob.id)["expense"] == 0
    assert services.budget_status("2026-11", user_id=bob.id) == []
    assert all(c.id != cat_a.id for c in services.list_categories(user_id=bob.id))

    # Bob cannot edit or delete Alice's transaction
    with pytest.raises(ValueError):
        services.get_transaction(tx_a.id, user_id=bob.id)
    r_del = client_b.post(f"/transactions/{tx_a.id}/delete", data={"month": "2026-11"})
    assert r_del.status_code == 302
    assert services.get_transaction(tx_a.id, user_id=alice.id).amount == 500_000


def test_register_and_logout_routes(app):
    client = app.test_client()
    r_reg = client.post(
        "/register",
        data={"username": "newmember", "password": "abcd", "confirm_password": "abcd"},
        follow_redirects=False,
    )
    assert r_reg.status_code == 302
    assert client.get("/").status_code == 200

    r_out = client.get("/logout", follow_redirects=False)
    assert r_out.status_code == 302
    assert "/login" in client.get("/").headers["Location"]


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
    client, user = login_new_user(app)
    t = services.add_transaction(50_000, "2026-11-05", cat("Ăn uống"), "Phở", user_id=user.id)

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
    assert services.get_transaction(t.id, user_id=user.id).amount == 80_000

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
    client, user = login_new_user(app)
    services.add_transaction(30_000, "2026-11-03", cat("Đi lại"), "Gửi xe", user_id=user.id)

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
    client, user = login_new_user(app)

    r_create = client.post(
        "/transactions",
        data={"amount": "1.000.000", "date": "2026-11-12", "category_id": cat("Ăn uống"), "note": "Tiệc nhóm"},
        follow_redirects=False,
    )
    assert r_create.status_code == 302
    assert "month=2026-11" in r_create.headers["Location"]
    txs = services.list_transactions("2026-11", user_id=user.id)
    assert len(txs) == 1 and txs[0].amount == 1_000_000

    r_bad_create = client.post(
        "/transactions",
        data={"amount": "0", "date": "2026-11-12", "category_id": cat("Ăn uống"), "note": ""},
        follow_redirects=True,
    )
    assert r_bad_create.status_code == 200
    assert "Số tiền phải lớn hơn 0".encode() in r_bad_create.data

    r_budget = client.post(
        "/budgets",
        data={"category_id": cat("Ăn uống"), "month": "2026-11", "limit": "2.000.000"},
        follow_redirects=False,
    )
    assert r_budget.status_code == 302
    assert len(services.budget_status("2026-11", user_id=user.id)) == 1

    r_del = client.post(
        f"/transactions/{txs[0].id}/delete",
        data={"month": "2026-11"},
        follow_redirects=False,
    )
    assert r_del.status_code == 302
    assert services.list_transactions("2026-11", user_id=user.id) == []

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
    client, user = login_new_user(app)
    r_get = client.get("/categories")
    assert r_get.status_code == 200 and "Quản lý danh mục".encode() in r_get.data

    r_add = client.post("/categories", data={"name": "Từ thiện", "type": "expense"}, follow_redirects=True)
    assert r_add.status_code == 200 and "Từ thiện".encode() in r_add.data

    cid = cat("Từ thiện", user_id=user.id)
    r_del = client.post(f"/categories/{cid}/delete", follow_redirects=True)
    assert r_del.status_code == 200 and "Đã xóa danh mục".encode() in r_del.data

    # Cannot delete default system category
    default_cid = cat("Ăn uống")
    r_del_default = client.post(f"/categories/{default_cid}/delete", follow_redirects=True)
    assert "Không thể xóa danh mục mặc định".encode() in r_del_default.data


# ----- insights, budget overview & monthly report (US8) -----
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
    client, user = login_new_user(app)
    services.add_transaction(8_000_000, "2025-12-10", cat("Lương"), user_id=user.id)
    services.add_transaction(2_000_000, "2025-12-15", cat("Ăn uống"), user_id=user.id)
    services.add_transaction(10_000_000, "2026-01-05", cat("Lương"), user_id=user.id)
    services.add_transaction(1_000_000, "2026-01-08", cat("Ăn uống"), user_id=user.id)

    rep = services.month_report_data("2026-01", user_id=user.id)
    assert rep["prev_month"] == "2025-12"
    assert rep["comparison"]["income"]["pct"] == 25.0
    assert rep["comparison"]["expense"]["pct"] == -50.0
    assert len(rep["trend_labels"]) == 6

    r = client.get("/report?month=2026-01")
    assert r.status_code == 200
    assert "Báo cáo tháng 2026-01".encode() in r.data
    assert "2025-12".encode() in r.data


# ----- Quỹ Heo Bích & danh mục Hoá đơn -----
def test_bills_category_and_piggy_bank_isolation(app):
    assert cat("Hoá đơn") > 0

    client_a, alice = login_new_user(app, "piggy_a", "1234")
    client_b, bob = login_new_user(app, "piggy_b", "1234")

    r_add = client_a.post(
        "/piggy",
        data={"amount": "100.000", "date": "2026-12-12", "note": "Bỏ ống", "month": "2026-12"},
        follow_redirects=True,
    )
    assert r_add.status_code == 200
    assert "Quỹ Heo Bích".encode() in r_add.data

    sum_a = services.piggy_bank_summary(user_id=alice.id)
    assert sum_a["total"] == 100_000 and sum_a["count"] == 1
    assert services.piggy_bank_summary(user_id=bob.id)["total"] == 0

    saving_id = sum_a["recent"][0].id
    # Bob cannot delete Alice's piggy saving
    client_b.post(f"/piggy/{saving_id}/delete", data={"month": "2026-12"})
    assert services.piggy_bank_summary(user_id=alice.id)["total"] == 100_000

    # Alice can delete her own piggy saving
    client_a.post(f"/piggy/{saving_id}/delete", data={"month": "2026-12"})
    assert services.piggy_bank_summary(user_id=alice.id)["total"] == 0

