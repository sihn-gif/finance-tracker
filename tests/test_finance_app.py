import csv
import io

import pytest

from app import create_app, finance_service
from app.database_models import Category


@pytest.fixture
def app():
    app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://", "TESTING": True})
    with app.app_context():
        yield app


def cat_id(name, user_id=None):
    q = Category.query.filter_by(name=name)
    if user_id is not None:
        q = q.filter((Category.user_id.is_(None)) | (Category.user_id == user_id))
    return q.one().id


def login_new_user(app, username="tester", password="secret"):
    user = finance_service.register_user(username, password)
    client = app.test_client()
    client.post("/login", data={"username": username, "password": password})
    return client, user


# ----- kiểm tra dữ liệu đầu vào -----
@pytest.mark.parametrize("bad", [0, -5, "abc", None, "", True, "12.5"])
def test_amount_must_be_positive_integer(app, bad):
    with pytest.raises(ValueError):
        finance_service.add_transaction(bad, "2026-12-01", cat_id("Ăn Uống"))


def test_parse_amount_supports_dot_formatted_vnd(app):
    assert finance_service.parse_amount("1.000.000") == 1_000_000
    assert finance_service.parse_amount("2.300.000") == 2_300_000
    assert finance_service.parse_amount("500.000") == 500_000


@pytest.mark.parametrize("bad_date", ["2026-13-01", "01/12/2026", "", None])
def test_invalid_date_rejected(app, bad_date):
    with pytest.raises(ValueError):
        finance_service.add_transaction(10_000, bad_date, cat_id("Ăn Uống"))


def test_unknown_category_rejected(app):
    with pytest.raises(ValueError):
        finance_service.add_transaction(10_000, "2026-12-01", 9999)


# ----- danh mục mặc định & ô "+ Thêm" riêng cho từng tài khoản -----
def test_default_categories_match_beta_spec(app):
    cats = finance_service.list_categories()
    inc_names = [c.name for c in cats if c.type == "income"]
    exp_names = [c.name for c in cats if c.type == "expense"]
    assert inc_names == ["Tiền Lương", "Tiền Thưởng"]
    assert exp_names == ["Giải Trí", "Hoá Đơn", "Học Tập", "Đi Lại", "Ăn Uống"]


def test_quick_add_custom_category_per_account(app):
    client_a, alice = login_new_user(app, "alice", "1234")
    client_b, bob = login_new_user(app, "bob", "5678")

    r_json = client_a.post(
        "/categories/quick",
        json={"name": "Dạy thêm", "type": "income"},
    )
    assert r_json.status_code == 200
    payload = r_json.get_json()
    assert payload["ok"] is True and payload["category"]["name"] == "Dạy thêm"

    # Tài khoản Bob không thấy mục riêng của Alice
    bob_names = [c.name for c in finance_service.list_categories(user_id=bob.id)]
    assert "Dạy thêm" not in bob_names

    # Trùng tên trong cùng tài khoản bị chặn
    r_dup = client_a.post("/categories/quick", json={"name": "dạy thêm", "type": "income"})
    assert r_dup.status_code == 400 and r_dup.get_json()["ok"] is False


# ----- xác thực, chuyển đổi tài khoản & cô lập dữ liệu -----
def test_unauthenticated_redirects_to_login(app):
    r = app.test_client().get("/")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


@pytest.mark.parametrize("username,pw,confirm", [
    ("ab", "1234", "1234"),
    ("co dau cach", "1234", "1234"),
    ("validuser", "123", "123"),
    ("validuser", "1234", "9999"),
])
def test_register_validation(app, username, pw, confirm):
    with pytest.raises(ValueError):
        finance_service.register_user(username, pw, confirm)


def test_switch_account_and_multi_user_isolation(app):
    client_a, alice = login_new_user(app, "sinh_a", "1234")
    finance_service.add_transaction(10_000_000, "2026-12-01", cat_id("Tiền Lương"), user_id=alice.id)
    finance_service.add_transaction(500_000, "2026-12-05", cat_id("Giải Trí"), user_id=alice.id)

    client_b, bob = login_new_user(app, "nhung_b", "1234")
    assert finance_service.month_summary("2026-12", user_id=bob.id) == {
        "income": 0,
        "expense": 0,
        "balance": 0,
    }

    r_switch = client_a.get("/switch-account", follow_redirects=True)
    assert r_switch.status_code == 200
    assert "Chọn hoặc nhập tài khoản".encode() in r_switch.data


# ----- biểu đồ cột theo ngày & ranh giới tháng -----
def test_daily_bar_chart_and_month_boundaries(app):
    _, user = login_new_user(app, "chart_user", "1234")
    finance_service.add_transaction(12_000_000, "2026-12-01", cat_id("Tiền Lương"), user_id=user.id)
    finance_service.add_transaction(230_000, "2026-12-31", cat_id("Ăn Uống"), user_id=user.id)
    finance_service.add_transaction(999_000, "2027-01-01", cat_id("Ăn Uống"), user_id=user.id)  # năm sau

    summary = finance_service.month_summary("2026-12", user_id=user.id)
    assert summary == {"income": 12_000_000, "expense": 230_000, "balance": 11_770_000}

    chart = finance_service.daily_bar_chart_data("2026-12", user_id=user.id)
    assert len(chart["labels"]) == 31
    assert chart["income"][0] == 12_000_000
    assert chart["expense"][30] == 230_000
    assert chart["full_dates"][0] == "1/12/2026"


# ----- xuất báo cáo CSV đúng mẫu bảng Excel (Ngày | Thu | Chi | Số dư) -----
def test_export_csv_daily_spreadsheet_format(app):
    client, user = login_new_user(app, "csv_user", "1234")
    c_day_them = finance_service.add_category("Dạy thêm", "income", user_id=user.id)
    c_mua_sam = finance_service.add_category("mua sắm", "expense", user_id=user.id)
    c_hoc_phi = finance_service.add_category("học phí", "expense", user_id=user.id)

    finance_service.add_transaction(30_000, "2026-12-01", c_day_them.id, "", user_id=user.id)
    finance_service.add_transaction(100, "2026-12-01", cat_id("Ăn Uống"), "", user_id=user.id)
    finance_service.add_transaction(1_000, "2026-12-01", c_mua_sam.id, "", user_id=user.id)
    finance_service.add_transaction(3_000_000, "2026-12-01", c_hoc_phi.id, "", user_id=user.id)

    r = client.get("/export?month=2026-12")
    assert r.status_code == 200
    assert "bao-cao-2026-12.csv" in r.headers["Content-Disposition"]
    assert r.data.startswith(b"\xef\xbb\xbf")

    text = r.data.decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(text)))

    assert rows[0] == ["Ngày", "Thu", "Chi", "Số dư"]
    assert rows[1][0] == "1/12/2026"
    assert rows[1][1] == "Dạy thêm: 30000"
    assert rows[1][2] == "Ăn Uống: 100\nmua sắm: 1000\nhọc phí: 3000000"
    assert rows[1][3] == ""
    assert rows[2] == ["2/12/2026", "", "", ""]
    assert rows[-1] == ["Tổng kết", "30000", "3001100", "-2971100"]


# ----- giao diện 3 cột, chọn tháng tiếng Việt & icon tờ tiền VNĐ -----
def test_dashboard_ui_and_vnd_icon(app):
    client, _ = login_new_user(app, "ui_user", "1234")
    r_icon = client.get("/static/vnd_banknote_icon.svg")
    assert r_icon.status_code == 200 and b"<svg" in r_icon.data

    r_dash = client.get("/?year=2026&m=12")
    assert r_dash.status_code == 200
    html = r_dash.data.decode("utf-8")
    assert "Biểu đồ cột theo ngày" in html
    assert "Số dư Tháng 12/2026" in html
    assert "Tháng 12" in html
    assert "Tải báo cáo CSV" in html

    r_post = client.post(
        "/transactions",
        data={"amount": "2.300.000", "date": "2026-12-13", "category_id": cat_id("Hoá Đơn"), "note": "Tiền điện"},
        follow_redirects=True,
    )
    assert r_post.status_code == 200 and "Đã lưu giao dịch".encode() in r_post.data
