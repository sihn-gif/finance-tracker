import os
from datetime import timedelta

from flask import Flask
from sqlalchemy import inspect, text

from .database_models import db


def _ensure_sqlite_schema():
    """Tự động nâng cấp database SQLite cũ lên cấu trúc Beta v1 mà không mất dữ liệu."""
    if db.engine.dialect.name != "sqlite":
        return

    inspector = inspect(db.engine)
    tables = set(inspector.get_table_names())

    if "user" in tables:
        u_cols = {c["name"] for c in inspector.get_columns("user")}
        if "hidden_categories" not in u_cols:
            db.session.execute(text("ALTER TABLE user ADD COLUMN hidden_categories VARCHAR(500) DEFAULT ''"))

    for table in ("category", "transaction"):
        if table in tables:
            cols = {c["name"] for c in inspector.get_columns(table)}
            if "user_id" not in cols:
                db.session.execute(text(f'ALTER TABLE "{table}" ADD COLUMN user_id INTEGER'))

    sql_map = {
        row[0]: (row[1] or "")
        for row in db.session.execute(text("SELECT name, sql FROM sqlite_master WHERE type='table'"))
    }
    if "UNIQUE (name)" in sql_map.get("category", ""):
        db.session.execute(text("PRAGMA foreign_keys=OFF"))
        db.session.execute(text("""
            CREATE TABLE category_new (
                id INTEGER NOT NULL PRIMARY KEY,
                name VARCHAR(50) NOT NULL,
                type VARCHAR(10) NOT NULL,
                user_id INTEGER REFERENCES user(id),
                UNIQUE (user_id, name)
            )
        """))
        db.session.execute(text(
            "INSERT INTO category_new (id, name, type, user_id) SELECT id, name, type, user_id FROM category"
        ))
        db.session.execute(text("DROP TABLE category"))
        db.session.execute(text("ALTER TABLE category_new RENAME TO category"))
        db.session.execute(text("PRAGMA foreign_keys=ON"))

    db.session.commit()


def create_app(config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///finance.db"
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)
    if config:
        app.config.update(config)

    db.init_app(app)

    from .web_routes import bp
    app.register_blueprint(bp)

    with app.app_context():
        from . import finance_service
        db.create_all()
        _ensure_sqlite_schema()
        finance_service.ensure_default_categories()

    return app
