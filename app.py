import json
import logging
import os
import sqlite3
import urllib.request
from contextlib import closing
from datetime import datetime
from pathlib import Path

from flask import Flask, Blueprint, g, jsonify, redirect, request, send_from_directory


PROJECT_DIR = Path(__file__).resolve().parent
DATABASE_PATH = PROJECT_DIR / "treehole.db"
PUBLIC_DIR = PROJECT_DIR / "public"

# 学号：所有功能访问路径挂载在 /249210218 之下
STUDENT_ID = "249210218"


def create_app(test_config=None):
    app = Flask(
        __name__,
        static_folder=None,
    )
    app.config.from_mapping(DATABASE=str(DATABASE_PATH))
    if test_config:
        app.config.update(test_config)

    # ---------- 数据库连接 ----------
    def get_db():
        if "db" not in g:
            db = sqlite3.connect(app.config["DATABASE"])
            db.row_factory = sqlite3.Row
            g.db = db
        return g.db

    @app.teardown_appcontext
    def close_db(exception=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def initialize_database():
        with closing(sqlite3.connect(app.config["DATABASE"])) as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nickname TEXT NOT NULL,
                    content TEXT NOT NULL,
                    likes    INTEGER NOT NULL DEFAULT 0,
                    ip       TEXT,
                    province TEXT,
                    time     TEXT
                )
                """
            )
            db.commit()

    initialize_database()

    # ---------- 工具函数 ----------
    def now_str():
        now = datetime.now()
        hour = now.hour % 12 or 12
        return (
            f"{now.month}/{now.day}/{now.year}, "
            f"{hour}:{now.minute:02d}:{now.second:02d} "
            f"{'AM' if now.hour < 12 else 'PM'}"
        )

    def get_client_ip():
        xff = request.headers.get("X-Forwarded-For", "")
        if xff:
            return xff.split(",")[0].strip()
        return request.remote_addr or ""

    def is_local_ip(ip):
        if not ip:
            return True
        v = ip.replace("::ffff:", "")
        return (
            v == "127.0.0.1"
            or v == "::1"
            or v.startswith("10.")
            or v.startswith("192.168.")
            or v.startswith("fe80:")
            or v.startswith("172.")
        )

    def lookup_province(ip):
        """根据公网 IP 在线解析省份；内网 / 本地 / 接口失败时兜底。"""
        if is_local_ip(ip):
            return "本地访问"
        try:
            url = f"http://ip-api.com/json/{ip}?lang=zh-CN&fields=status,regionName"
            with urllib.request.urlopen(url, timeout=3) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            if data.get("status") == "success" and data.get("regionName"):
                return data["regionName"]
            return "未知"
        except Exception:
            return "未知"

    # ---------- 子路由（蓝图），统一挂在 /学号 前缀下 ----------
    bp = Blueprint(
        "treehole",
        __name__,
        static_folder=str(PUBLIC_DIR),
        static_url_path="",
    )

    @bp.get("/")
    def index():
        return send_from_directory(PUBLIC_DIR, "index.html")

    @bp.get("/api/messages")
    def get_messages():
        rows = get_db().execute(
            "SELECT * FROM messages ORDER BY id DESC"
        ).fetchall()
        return jsonify([dict(row) for row in rows])

    @bp.post("/api/messages")
    def create_message():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify(error="请求数据格式不正确"), 400

        nickname = str(payload.get("nickname", "")).strip()
        content = str(payload.get("content", "")).strip()

        # 后端二次校验（前端已校验，这里兜底）
        if not nickname:
            return jsonify(error="昵称不能为空"), 400
        if not content:
            return jsonify(error="留言内容不能为空"), 400
        if len(nickname) > 20:
            return jsonify(error="昵称最长 20 个字符"), 400
        if len(content) > 200:
            return jsonify(error="留言最长 200 字"), 400

        ip = get_client_ip()
        province = lookup_province(ip)
        time_str = now_str()

        try:
            with get_db() as db:
                cursor = db.execute(
                    """
                    INSERT INTO messages (nickname, content, likes, ip, province, time)
                    VALUES (?, ?, 0, ?, ?, ?)
                    """,
                    (nickname, content, ip, province, time_str),
                )
                message_id = cursor.lastrowid
        except sqlite3.Error:
            app.logger.exception("Failed to create message")
            return jsonify(error="留言发送失败"), 500

        row = get_db().execute(
            "SELECT * FROM messages WHERE id = ?", (message_id,)
        ).fetchone()
        return jsonify(dict(row)), 200

    @bp.post("/api/messages/<int:message_id>/like")
    def like_message(message_id):
        db = get_db()
        cursor = db.execute(
            "UPDATE messages SET likes = likes + 1 WHERE id = ?",
            (message_id,),
        )
        if cursor.rowcount == 0:
            return jsonify(error="留言不存在"), 404
        db.commit()
        row = db.execute(
            "SELECT likes FROM messages WHERE id = ?", (message_id,)
        ).fetchone()
        return jsonify(likes=row["likes"]), 200

    @bp.delete("/api/messages/<int:message_id>")
    def delete_message(message_id):
        db = get_db()
        cursor = db.execute(
            "DELETE FROM messages WHERE id = ?", (message_id,)
        )
        if cursor.rowcount == 0:
            return jsonify(error="留言不存在"), 404
        db.commit()
        return jsonify(success=True), 200

    # 关键一步：把所有以 /学号 开头的请求交给蓝图处理
    app.register_blueprint(bp, url_prefix="/" + STUDENT_ID)

    # 根路径自动跳转到学号首页
    @app.get("/")
    def root():
        return redirect("/" + STUDENT_ID + "/")

    return app


app = create_app()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    port = int(os.environ.get("PORT", 3000))
    app.run(host="127.0.0.1", port=port, debug=True)
