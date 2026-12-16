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


def test_export_xlsx_grouped_subcolumns_zebra_and_vnd_format(app):
    import xml.etree.ElementTree as ET
    import zipfile

    client, user = login_new_user(app, "excel_user", "1234")
    c_shopee = finance_service.add_category("shopee", "expense", user_id=user.id)

    finance_service.add_transaction(100_000_000, "2026-12-01", cat_id("Tiền Lương"), "", user_id=user.id)
    finance_service.add_transaction(2_000_000, "2026-12-09", cat_id("Ăn Uống"), "Tiệc", user_id=user.id)
    finance_service.add_transaction(20_000_000, "2026-12-13", c_shopee.id, "", user_id=user.id)

    r = client.get("/export?month=2026-12")
    assert r.status_code == 200
    assert "bao-cao-2026-12.xlsx" in r.headers["Content-Disposition"]

    with zipfile.ZipFile(io.BytesIO(r.data), "r") as zf:
        for name in ("[Content_Types].xml", "xl/workbook.xml", "xl/styles.xml", "xl/worksheets/sheet1.xml"):
            ET.fromstring(zf.read(name))
        sheet_text = zf.read("xl/worksheets/sheet1.xml").decode("utf-8")
        styles_text = zf.read("xl/styles.xml").decode("utf-8")

    # Kiểm tra căn giữa, màu xen kẽ, gộp cột cha Thu/Chi, các cột con từng mục và định dạng 100.000.000 VND
    assert 'horizontal="center"' in styles_text
    assert "<mergeCell " in sheet_text
    assert "Tiền Lương" in sheet_text and "Ăn Uống" in sheet_text and "shopee" in sheet_text
    assert "100.000.000 VND" in sheet_text
    assert "2.000.000 VND" in sheet_text and "(Tiệc)" in sheet_text
    assert "20.000.000 VND" in sheet_text
    assert "Tổng Thu: 100.000.000 VND" in sheet_text
    assert "Tổng Chi: 22.000.000 VND" in sheet_text
    assert "78.000.000 VND" in sheet_text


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


# ----- tuỳ chỉnh lịch sử: sửa & xoá giao dịch theo từng tài khoản -----
def test_history_edit_and_delete_with_user_isolation(app):
    client_a, alice = login_new_user(app, "hist_a", "1234")
    client_b, _ = login_new_user(app, "hist_b", "1234")

    tx = finance_service.add_transaction(50_000, "2026-12-05", cat_id("Ăn Uống"), "Bún bò", user_id=alice.id)

    # Bob không thể sửa hay xoá giao dịch của Alice
    client_b.post(
        f"/transactions/{tx.id}/edit",
        data={"amount": "999000", "date": "2026-12-05", "category_id": cat_id("Giải Trí"), "note": "Hack"},
    )
    client_b.post(f"/transactions/{tx.id}/delete", data={"month": "2026-12"})
    assert finance_service.get_transaction(tx.id, user_id=alice.id).amount == 50_000

    # Alice sửa thành công và xem trên giao diện lịch sử
    r_edit = client_a.post(
        f"/transactions/{tx.id}/edit",
        data={"amount": "120.000", "date": "2026-12-06", "category_id": cat_id("Giải Trí"), "note": "Xem phim"},
        follow_redirects=True,
    )
    assert r_edit.status_code == 200
    html = r_edit.data.decode("utf-8")
    assert "Lịch sử giao dịch" in html
    assert "120.000 vnđ" in html and "Xem phim" in html

    # Alice xoá giao dịch
    r_del = client_a.post(f"/transactions/{tx.id}/delete", data={"month": "2026-12"}, follow_redirects=True)
    assert r_del.status_code == 200
    assert finance_service.list_transactions("2026-12", user_id=alice.id) == []


def test_bulk_delete_only_own_transactions(app):
    client_a, alice = login_new_user(app, "bulk_a", "1234")
    client_b, bob = login_new_user(app, "bulk_b", "1234")
    a1 = finance_service.add_transaction(10_000, "2026-12-01", cat_id("Ăn Uống"), "", user_id=alice.id)
    a2 = finance_service.add_transaction(20_000, "2026-12-02", cat_id("Ăn Uống"), "", user_id=alice.id)
    a3 = finance_service.add_transaction(30_000, "2026-12-03", cat_id("Ăn Uống"), "", user_id=alice.id)
    b1 = finance_service.add_transaction(40_000, "2026-12-04", cat_id("Ăn Uống"), "", user_id=bob.id)

    # Bob gửi id của Alice -> không xoá được gì của Alice
    client_b.post("/transactions/bulk-delete", data={"ids": [a1.id, a2.id], "month": "2026-12"})
    assert len(finance_service.list_transactions("2026-12", user_id=alice.id)) == 3

    # Alice xoá 2 cái của mình + lẫn id của Bob -> chỉ 2 cái của Alice bị xoá
    r = client_a.post("/transactions/bulk-delete", data={"ids": [a1.id, a2.id, b1.id, "x"], "month": "2026-12"}, follow_redirects=True)
    assert "Đã xoá 2 giao dịch." in r.data.decode("utf-8")
    assert [t.id for t in finance_service.list_transactions("2026-12", user_id=alice.id)] == [a3.id]
    assert len(finance_service.list_transactions("2026-12", user_id=bob.id)) == 1

    # Không chọn gì -> báo lỗi
    r = client_a.post("/transactions/bulk-delete", data={"month": "2026-12"}, follow_redirects=True)
    assert "Chưa chọn giao dịch nào." in r.data.decode("utf-8")


def test_api_chart_day_month_year_modes(app):
    client, user = login_new_user(app, "mode_user", "1234")
    finance_service.add_transaction(10_000_000, "2026-12-14", cat_id("Tiền Lương"), "Lương", user_id=user.id)
    finance_service.add_transaction(65_000, "2026-12-14", cat_id("Ăn Uống"), "Cơm", user_id=user.id)
    finance_service.add_transaction(500_000, "2026-05-10", cat_id("Giải Trí"), "", user_id=user.id)

    r_day = client.get("/api/chart?mode=day&date=2026-12-14").get_json()
    assert len(r_day["labels"]) == 2
    assert r_day["summary"] == {"income": 10_000_000, "expense": 65_000, "balance": 9_935_000}

    r_month = client.get("/api/chart?mode=month&month=2026-12").get_json()
    assert len(r_month["labels"]) == 31

    r_year = client.get("/api/chart?mode=year&year=2026").get_json()
    assert len(r_year["labels"]) == 12
    assert r_year["expense"][4] == 500_000 and r_year["income"][11] == 10_000_000

    # Xuất Excel theo năm
    r_xlsx_yr = client.get("/export?mode=year&year=2026")
    assert r_xlsx_yr.status_code == 200
    assert "bao-cao-nam-2026.xlsx" in r_xlsx_yr.headers["Content-Disposition"]


def test_saving_income_keeps_income_tab_and_selected_category(app):
    client, _ = login_new_user(app, "keep_kind_u", "1234")
    bonus_id = cat_id("Tiền Thưởng")
    r = client.post(
        "/transactions",
        data={
            "amount": "2000000",
            "date": "2026-12-10",
            "category_id": bonus_id,
            "kind": "income",
            "note": "Thưởng dự án",
        },
        follow_redirects=False,
    )
    assert r.status_code == 302
    assert "kind=income" in r.headers["Location"]

    r_page = client.get(r.headers["Location"])
    html = r_page.data.decode("utf-8")
    assert 'class="kind-btn active" data-kind="income"' in html
    assert "Lưu Thu Nhập" in html
    assert f"SERVER_ACTIVE_CAT_ID = {bonus_id}" in html
    assert 'value="2026-12-10"' in html



