"""Công cụ dòng lệnh quản lý tài khoản (dùng cho cả localhost và PythonAnywhere Bash).

Cách dùng:
  python manage_users.py list
  python manage_users.py add <username> <password>
  python manage_users.py delete <username>
"""
import sys
from app import create_app, finance_service
from app.database_models import Transaction, User, db


def main():
    args = sys.argv[1:]
    if not args or args[0] not in {"list", "add", "delete"}:
        print("Cách dùng: python manage_users.py [list | add <user> <pass> | delete <user>]")
        sys.exit(1)

    app = create_app()
    with app.app_context():
        cmd = args[0]
        if cmd == "list":
            users = User.query.order_by(User.id.asc()).all()
            if not users:
                print("Chưa có tài khoản nào.")
                return
            print(f"{'ID':<5} {'Username':<22} {'Giao dịch':<10}")
            print("-" * 40)
            for u in users:
                cnt = Transaction.query.filter_by(user_id=u.id).count()
                print(f"{u.id:<5} {u.username:<22} {cnt:<10}")

        elif cmd == "add":
            if len(args) < 3:
                print("Thiếu tham số: python manage_users.py add <username> <password>")
                sys.exit(1)
            u = finance_service.register_user(args[1], args[2])
            print(f"Đã tạo tài khoản '{u.username}' (id={u.id}).")

        elif cmd == "delete":
            if len(args) < 2:
                print("Thiếu tham số: python manage_users.py delete <username>")
                sys.exit(1)
            u = User.query.filter_by(username=args[1].strip()).first()
            if not u:
                print(f"Không tìm thấy tài khoản '{args[1]}'.")
                sys.exit(1)
            db.session.delete(u)
            db.session.commit()
            print(f"Đã xoá tài khoản '{u.username}' và toàn bộ dữ liệu liên quan.")


if __name__ == "__main__":
    main()
