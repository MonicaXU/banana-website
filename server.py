#!/usr/bin/env python3
import json
import mimetypes
import os
import sqlite3
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("DATABASE_PATH", BASE_DIR / "banana_bliss.db")).resolve()
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8000"))

INITIAL_FEEDBACK = [
    {
        "name": "Mia",
        "product": "Golden Banana Box",
        "rating": 5,
        "comment": "The bananas arrived perfectly ripe and tasted amazing.",
    },
    {
        "name": "Jordan",
        "product": "Smoothie Banana Bundle",
        "rating": 5,
        "comment": "I use the smoothie bundle every week. Super convenient.",
    },
    {
        "name": "Alex",
        "product": "Banana Family Crate",
        "rating": 5,
        "comment": "Great for my café. Easy ordering and reliable delivery.",
    },
]


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                product_name TEXT NOT NULL,
                rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
                comment TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        row = connection.execute("SELECT COUNT(*) AS count FROM feedback").fetchone()
        if row["count"] == 0:
            now = datetime.now().isoformat(timespec="seconds")
            connection.executemany(
                """
                INSERT INTO feedback (customer_name, product_name, rating, comment, created_at)
                VALUES (:name, :product, :rating, :comment, :created_at)
                """,
                [{**item, "created_at": now} for item in INITIAL_FEEDBACK],
            )


def list_feedback():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, customer_name, product_name, rating, comment, created_at
            FROM feedback
            ORDER BY id DESC
            """
        ).fetchall()

    return [
        {
            "id": row["id"],
            "name": row["customer_name"],
            "product": row["product_name"],
            "rating": row["rating"],
            "comment": row["comment"],
            "createdAt": row["created_at"],
        }
        for row in rows
    ]


def create_feedback(payload):
    name = str(payload.get("name", "")).strip()
    product = str(payload.get("product", "")).strip()
    comment = str(payload.get("comment", "")).strip()

    try:
        rating = int(payload.get("rating", 0))
    except (TypeError, ValueError):
        rating = 0

    if not name or not product or not comment:
        raise ValueError("Name, product, and comment are required.")

    if len(name) > 80:
        raise ValueError("Name must be 80 characters or fewer.")

    if len(product) > 80:
        raise ValueError("Product must be 80 characters or fewer.")

    if len(comment) > 1000:
        raise ValueError("Comment must be 1000 characters or fewer.")

    if rating < 1 or rating > 5:
        raise ValueError("Rating must be between 1 and 5.")

    created_at = datetime.now().isoformat(timespec="seconds")

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO feedback (customer_name, product_name, rating, comment, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, product, rating, comment, created_at),
        )

    return {
        "id": cursor.lastrowid,
        "name": name,
        "product": product,
        "rating": rating,
        "comment": comment,
        "createdAt": created_at,
    }


class BananaHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/healthz":
            self.send_json({"ok": True})
            return

        if parsed.path == "/api/feedback":
            self.send_json({"items": list_feedback()})
            return

        self.serve_static(parsed.path)

    def do_POST(self):
        parsed = urlparse(self.path)

        if parsed.path != "/api/feedback":
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length)

        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError:
            self.send_json({"error": "Invalid JSON body."}, status=HTTPStatus.BAD_REQUEST)
            return

        try:
            item = create_feedback(payload)
        except ValueError as error:
            self.send_json({"error": str(error)}, status=HTTPStatus.BAD_REQUEST)
            return

        self.send_json({"item": item}, status=HTTPStatus.CREATED)

    def serve_static(self, request_path):
        relative_path = "index.html" if request_path in ("", "/") else request_path.lstrip("/")
        file_path = (BASE_DIR / relative_path).resolve()

        if not str(file_path).startswith(str(BASE_DIR)) or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return

        content_type, _ = mimetypes.guess_type(file_path.name)
        content_type = content_type or "application/octet-stream"

        data = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, payload, status=HTTPStatus.OK):
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    init_db()
    server = ThreadingHTTPServer((HOST, PORT), BananaHandler)
    print(f"Banana Bliss server running on http://{HOST}:{PORT}")
    server.serve_forever()
