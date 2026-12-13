import csv
import io

import pytest

from app import create_app, finance_service
from app.database_models import Category, db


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
    client.post("/login", data={"username": username, "password": password, "remember": "1"})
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


# ----- danh mục mặc định, dọn "Giáo Viên..." & xoá ô bằng dấu X -----
def test_default_categories_and_stray_cleanup(app):
    # Giả lập DB cũ còn sót mục "Giáo Viên Part Time Tiếng Anh Lea"
    db.session.add(Category(name="Giáo Viên Part Time Tiếng Anh Lea", type="income", user_id=None))
    db.session.commit()
    finance_service.ensure_default_categories()

    cats = finance_service.list_categories()
    inc_names = [c.name for c in cats if c.type == "income"]
    exp_names = [c.name for c in cats if c.type == "expense"]
    assert inc_names == ["Tiền Lương", "Tiền Thưởng"]
    assert exp_names == ["Giải Trí", "Hoá Đơn", "Học Tập", "Đi Lại", "Ăn Uống"]


def test_quick_add_and_x_remove_category_per_account(app):
    client_a, alice = login_new_user(app, "alice", "1234")
    _, bob = login_new_user(app, "bob", "5678")

    r_json = client_a.post("/categories/quick", json={"name": "Dạy thêm", "type": "income"})
    assert r_json.status_code == 200
    new_cid = r_json.get_json()["category"]["id"]

    # Bob không thấy mục riêng của Alice
    assert "Dạy thêm" not in [c.name for c in finance_service.list_categories(user_id=bob.id)]

    # Alice bấm dấu X xoá mục riêng "Dạy thêm"
    r_del = client_a.post(f"/categories/{new_cid}/remove")
    assert r_del.status_code == 200 and r_del.get_json()["ok"] is True
    assert "Dạy thêm" not in [c.name for c in finance_service.list_categories(user_id=alice.id)]

    # Alice bấm dấu X ẩn mục mặc định "Tiền Thưởng" (nhưng vẫn phải giữ lại ít nhất 1 mục "Tiền Lương")
    thuong_id = cat_id("Tiền Thưởng")
    luong_id = cat_id("Tiền Lương")
    assert client_a.post(f"/categories/{thuong_id}/remove").status_code == 200
    assert [c.name for c in finance_service.list_categories(user_id=alice.id) if c.type == "income"] == ["Tiền Lương"]
    assert client_a.post(f"/categories/{luong_id}/remove").status_code == 400


# ----- chuyển đổi nhanh nhiều tài khoản không cần đăng nhập lại -----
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


def test_instant_multi_account_switching_in_same_browser(app):
    u1 = finance_service.register_user("acc_one", "1234")
    u2 = finance_service.register_user("acc_two", "5678")
    finance_service.add_transaction(14_000_000, "2026-12-01", cat_id("Tiền Lương"), user_id=u1.id)
    finance_service.add_transaction(500_000, "2026-12-02", cat_id("Ăn Uống"), user_id=u2.id)

    client = app.test_client()
    # Đăng nhập acc_one, sau đó bấm thêm acc_two trên cùng trình duyệt
    client.post("/login", data={"username": "acc_one", "password": "1234", "remember": "1"})
    client.post("/login?add=1", data={"username": "acc_two", "password": "5678", "remember": "1"})

    # Đang ở acc_two -> thấy mũi tên chứa profile acc_one
    html_two = client.get("/?month=2026-12").data.decode("utf-8")
    assert "acc_two" in html_two and "acc_one" in html_two
    assert "500.000 vnđ" in html_two

    # Đổi nhanh về acc_one bằng 1 click mà không qua màn hình nhập mật khẩu
    r_sw = client.get(f"/switch-to/{u1.id}", follow_redirects=True)
    html_one = r_sw.data.decode("utf-8")
    assert r_sw.status_code == 200
    assert "14.000.000 vnđ" in html_one


# ----- biểu đồ cột theo ngày & xuất CSV tách đúng 4 cột trong Excel -----
def test_daily_bar_chart_and_month_boundaries(app):
    _, user = login_new_user(app, "chart_user", "1234")
    finance_service.add_transaction(12_000_000, "2026-12-01", cat_id("Tiền Lương"), user_id=user.id)
    finance_service.add_transaction(230_000, "2026-12-31", cat_id("Ăn Uống"), user_id=user.id)
    finance_service.add_transaction(999_000, "2027-01-01", cat_id("Ăn Uống"), user_id=user.id)

    summary = finance_service.month_summary("2026-12", user_id=user.id)
    assert summary == {"income": 12_000_000, "expense": 230_000, "balance": 11_770_000}

    chart = finance_service.daily_bar_chart_data("2026-12", user_id=user.id)
    assert len(chart["labels"]) == 31
    assert chart["income"][0] == 12_000_000 and chart["expense"][30] == 230_000


def test_export_csv_splits_4_columns_in_excel_utf16le_tab(app):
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
    assert r.data.startswith(b"\xff\xfe")  # UTF-16LE BOM chuẩn Excel Windows

    decoded = r.data[2:].decode("utf-16-le")
    rows = list(csv.reader(io.StringIO(decoded), delimiter="\t"))

    assert rows[0] == ["Ngày", "Thu", "Chi", "Số dư"]
    assert rows[1] == ["1/12/2026", "Dạy thêm: 30000", "Ăn Uống: 100\nmua sắm: 1000\nhọc phí: 3000000", ""]
    assert rows[2] == ["2/12/2026", "", "", ""]
    assert rows[-1] == ["Tổng kết", "30000", "3001100", "-2971100"]


# ----- kiểm tra giao diện không còn chữ "VD:", không có dấu +/- ở Tổng thu/chi -----
def test_ui_no_vd_placeholders_and_no_plus_minus_signs(app):
    r_login = app.test_client().get("/login")
    r_reg = app.test_client().get("/register")
    assert "VD:".encode() not in r_login.data
    assert "VD:".encode() not in r_reg.data
    assert "Lưu mật khẩu".encode() in r_login.data

    client, user = login_new_user(app, "clean_ui", "1234")
    finance_service.add_transaction(14_000_000, "2026-12-05", cat_id("Tiền Lương"), user_id=user.id)
    finance_service.add_transaction(3_570_000, "2026-12-06", cat_id("Hoá Đơn"), user_id=user.id)

    html = client.get("/?month=2026-12").data.decode("utf-8")
    assert "VD:" not in html
    assert 'placeholder="Nhập vào đây"' in html
    assert "+14.000.000 vnđ" not in html
    assert "-3.570.000 vnđ" not in html
    assert "14.000.000 vnđ" in html and "3.570.000 vnđ" in html
