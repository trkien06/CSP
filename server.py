#!/usr/bin/env python3
"""Small shared-data server for the CSP timetable demo."""

import argparse
import hmac
import json
import os
import re
import sqlite3
import sys
from contextlib import closing
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
ALLOWED_SLOTS = {
    "T2S", "T2C", "T3S", "T3C", "T4S",
    "T4C", "T5S", "T5C", "T6S", "T6C",
}
CODE_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,20}$")
MAX_BODY_SIZE = 2 * 1024 * 1024


def validate_dataset(dataset):
    if not isinstance(dataset, dict):
        raise ValueError("Dữ liệu phải là một đối tượng JSON.")

    name = dataset.get("ten")
    slots = dataset.get("slots")
    rooms = dataset.get("phong")
    teachers = dataset.get("giang_vien")
    classes = dataset.get("lop")
    default_sessions = dataset.get("buoi_moi_lop")

    if not isinstance(name, str) or not name.strip() or len(name) > 80:
        raise ValueError("Tên bộ dữ liệu không hợp lệ.")
    if (not isinstance(slots, list) or not slots or
            len(slots) > len(ALLOWED_SLOTS) or
            any(not isinstance(slot, str) or slot not in ALLOWED_SLOTS for slot in slots) or
            len(set(slots)) != len(slots)):
        raise ValueError("Danh sách khung giờ không hợp lệ.")
    if not isinstance(rooms, dict) or not rooms or len(rooms) > 100:
        raise ValueError("Cần khai báo từ 1 đến 100 phòng học.")
    if not isinstance(teachers, dict) or len(teachers) > 500:
        raise ValueError("Danh sách giảng viên không hợp lệ.")
    if not isinstance(classes, list) or len(classes) > 5000:
        raise ValueError("Danh sách lớp học phần không hợp lệ.")
    if not _is_int_in_range(default_sessions, 1, 10):
        raise ValueError("Số buổi mặc định phải nằm trong khoảng 1 đến 10.")

    normalized_rooms = {}
    for code, room in rooms.items():
        _validate_code(code, "Mã phòng")
        if isinstance(room, dict):
            capacity = room.get("suc_chua")
            room_type = room.get("loai")
            if room_type not in (None, "LT", "TH"):
                raise ValueError("Loại phòng chỉ được là LT hoặc TH.")
        else:
            capacity = room
            room_type = None
        if not _is_int_in_range(capacity, 1, 1000):
            raise ValueError("Sức chứa phòng phải nằm trong khoảng 1 đến 1000.")
        normalized_rooms[code] = {"suc_chua": capacity, "loai": room_type}

    normalized_teachers = {}
    for code, teacher in teachers.items():
        _validate_code(code, "Mã giảng viên")
        if not isinstance(teacher, dict):
            raise ValueError("Thông tin giảng viên không hợp lệ.")
        name_value = teacher.get("ten")
        busy_slots = teacher.get("ban")
        if not isinstance(name_value, str) or not name_value.strip() or len(name_value) > 80:
            raise ValueError("Tên giảng viên không hợp lệ.")
        if (not isinstance(busy_slots, list) or
                any(slot not in slots for slot in busy_slots) or
                len(set(busy_slots)) != len(busy_slots)):
            raise ValueError("Khung giờ bận của giảng viên không hợp lệ.")
        normalized_teachers[code] = {"ten": name_value, "ban": busy_slots}

    normalized_classes = []
    seen_codes = set()
    for item in classes:
        if not isinstance(item, dict):
            raise ValueError("Thông tin lớp học phần không hợp lệ.")
        code = item.get("ma")
        _validate_code(code, "Mã lớp")
        if code.lower() in seen_codes:
            raise ValueError("Mã lớp bị trùng.")
        seen_codes.add(code.lower())

        course = item.get("mon")
        teacher_code = item.get("gv")
        size = item.get("sv")
        sessions = item.get("so_buoi")
        room_type = item.get("loai")
        if not isinstance(course, str) or not course.strip() or len(course) > 100:
            raise ValueError("Tên môn học không hợp lệ.")
        if not isinstance(teacher_code, str) or teacher_code not in normalized_teachers:
            raise ValueError("Lớp học phần phải chọn giảng viên đã khai báo.")
        if not _is_int_in_range(size, 1, 1000):
            raise ValueError("Sĩ số phải nằm trong khoảng 1 đến 1000.")
        if sessions is not None and not _is_int_in_range(sessions, 1, 10):
            raise ValueError("Số buổi riêng của lớp phải nằm trong khoảng 1 đến 10.")
        if room_type not in (None, "LT", "TH"):
            raise ValueError("Loại phòng yêu cầu chỉ được là LT hoặc TH.")

        normalized = {"ma": code, "mon": course, "sv": size, "gv": teacher_code}
        if sessions is not None:
            normalized["so_buoi"] = sessions
        if room_type is not None:
            normalized["loai"] = room_type
        normalized_classes.append(normalized)

    return {
        "ten": name.strip(),
        "slots": slots,
        "phong": normalized_rooms,
        "giang_vien": normalized_teachers,
        "lop": normalized_classes,
        "buoi_moi_lop": default_sessions,
    }


def _is_int_in_range(value, minimum, maximum):
    return isinstance(value, int) and not isinstance(value, bool) and minimum <= value <= maximum


def _validate_code(value, label):
    if (not isinstance(value, str) or not CODE_PATTERN.fullmatch(value) or
            value.lower() in {"__proto__", "constructor", "prototype"}):
        raise ValueError(label + " chỉ được gồm chữ không dấu, số, gạch ngang hoặc gạch dưới.")


def read_state(connection):
    row = connection.execute(
        "SELECT revision, payload FROM shared_dataset WHERE id = 1"
    ).fetchone()
    if row is None:
        return {"revision": 0, "dataset": None}
    return {
        "revision": row["revision"],
        "dataset": json.loads(row["payload"]) if row["payload"] is not None else None,
    }


class SharedDataServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, database_path, access_token):
        super().__init__(address, RequestHandler)
        self.database_path = Path(database_path)
        self.access_token = access_token
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.database_path, timeout=10)) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute(
                "CREATE TABLE IF NOT EXISTS shared_dataset ("
                "id INTEGER PRIMARY KEY CHECK (id = 1), "
                "revision INTEGER NOT NULL, "
                "payload TEXT, "
                "updated_at TEXT NOT NULL)"
            )

    def connect_database(self):
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA busy_timeout = 10000")
        return connection


class RequestHandler(BaseHTTPRequestHandler):
    server_version = "CSPTimetable/1.0"

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/dataset":
            if not self._authorized():
                return
            with closing(self.server.connect_database()) as connection:
                self._send_json(200, read_state(connection))
            return
        if path == "/api/health":
            if not self._authorized():
                return
            self._send_json(200, {"ok": True})
            return
        if path in ("/", "/demo-web-ttnt.html"):
            self._send_file(ROOT / "demo-web-ttnt.html", "text/html; charset=utf-8")
            return
        self._send_json(404, {"error": "Không tìm thấy tài nguyên."})

    def do_PUT(self):
        if urlsplit(self.path).path != "/api/dataset":
            self._send_json(404, {"error": "Không tìm thấy API."})
            return
        if not self._authorized():
            return

        try:
            payload = self._read_json()
            if not isinstance(payload, dict):
                raise ValueError("Nội dung gửi lên phải là một đối tượng JSON.")
            dataset = validate_dataset(payload.get("dataset"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json(400, {"error": "Nội dung gửi lên không phải JSON hợp lệ."})
            return
        except OverflowError:
            self._send_json(413, {"error": "Dữ liệu gửi lên vượt quá giới hạn 2 MB."})
            return
        except ValueError as error:
            self._send_json(422, {"error": str(error)})
            return
        try:
            expected_revision = self._expected_revision()
        except ValueError as error:
            self._send_json(428, {"error": str(error)})
            return

        connection = self.server.connect_database()
        try:
            connection.execute("BEGIN IMMEDIATE")
            current = read_state(connection)
            if expected_revision != current["revision"]:
                connection.rollback()
                self._send_json(409, {
                    "error": "Dữ liệu đã được người khác cập nhật. Hãy tải bản mới nhất trước khi sửa tiếp.",
                    **current,
                })
                return
            next_revision = current["revision"] + 1
            connection.execute(
                "INSERT INTO shared_dataset (id, revision, payload, updated_at) "
                "VALUES (1, ?, ?, ?) "
                "ON CONFLICT(id) DO UPDATE SET "
                "revision = excluded.revision, payload = excluded.payload, updated_at = excluded.updated_at",
                (
                    next_revision,
                    json.dumps(dataset, ensure_ascii=False, separators=(",", ":")),
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
            connection.commit()
        except sqlite3.Error:
            connection.rollback()
            self._send_json(500, {"error": "Không thể lưu dữ liệu vào cơ sở dữ liệu."})
            return
        finally:
            connection.close()

        self._send_json(200, {"revision": next_revision, "dataset": dataset})

    def do_DELETE(self):
        if urlsplit(self.path).path != "/api/dataset":
            self._send_json(404, {"error": "Không tìm thấy API."})
            return
        if not self._authorized():
            return
        try:
            expected_revision = self._expected_revision()
        except ValueError as error:
            self._send_json(428, {"error": str(error)})
            return

        connection = self.server.connect_database()
        try:
            connection.execute("BEGIN IMMEDIATE")
            current = read_state(connection)
            if expected_revision != current["revision"]:
                connection.rollback()
                self._send_json(409, {
                    "error": "Dữ liệu đã được người khác cập nhật. Hãy tải bản mới nhất trước khi sửa tiếp.",
                    **current,
                })
                return
            next_revision = current["revision"] + 1
            connection.execute(
                "INSERT INTO shared_dataset (id, revision, payload, updated_at) "
                "VALUES (1, ?, NULL, ?) "
                "ON CONFLICT(id) DO UPDATE SET "
                "revision = excluded.revision, payload = NULL, updated_at = excluded.updated_at",
                (next_revision, datetime.now(timezone.utc).isoformat()),
            )
            connection.commit()
        except sqlite3.Error:
            connection.rollback()
            self._send_json(500, {"error": "Không thể xóa dữ liệu khỏi cơ sở dữ liệu."})
            return
        finally:
            connection.close()
        self._send_json(200, {"revision": next_revision, "dataset": None})

    def _authorized(self):
        token = self.server.access_token
        if token is None:
            return True
        supplied = self.headers.get("Authorization", "")
        if not supplied.startswith("Bearer ") or not hmac.compare_digest(supplied[7:], token):
            self._send_json(401, {"error": "Mã truy cập máy chủ không đúng hoặc chưa được nhập."})
            return False
        return True

    def _expected_revision(self):
        value = self.headers.get("If-Match", "").strip().strip('"')
        if not value.isdigit():
            raise ValueError("Thiếu phiên bản dữ liệu If-Match hợp lệ.")
        return int(value)

    def _read_json(self):
        raw_length = self.headers.get("Content-Length")
        if raw_length is None or not raw_length.isdigit():
            raise ValueError("Thiếu Content-Length hợp lệ.")
        length = int(raw_length)
        if length > MAX_BODY_SIZE:
            raise OverflowError
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def _send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path, content_type):
        try:
            body = path.read_bytes()
        except OSError:
            self._send_json(500, {"error": "Không thể đọc giao diện web."})
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format_string, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), format_string % args))


def main():
    parser = argparse.ArgumentParser(description="Máy chủ dữ liệu dùng chung cho demo CSP.")
    parser.add_argument("--host", default="127.0.0.1", help="Địa chỉ bind (mặc định chỉ máy này).")
    parser.add_argument("--port", type=int, default=8000, help="Cổng HTTP (mặc định 8000).")
    parser.add_argument(
        "--database",
        default=str(ROOT / "data" / "shared-schedule.sqlite3"),
        help="Đường dẫn tệp SQLite.",
    )
    args = parser.parse_args()
    token = os.environ.get("CSP_ACCESS_TOKEN")
    if token is not None and len(token) < 16:
        parser.error("CSP_ACCESS_TOKEN phải có ít nhất 16 ký tự.")
    if args.host.lower() not in {"127.0.0.1", "localhost", "::1"} and not token:
        parser.error("Khi mở máy chủ ra mạng, hãy đặt CSP_ACCESS_TOKEN (tối thiểu 16 ký tự).")
    if not 1 <= args.port <= 65535:
        parser.error("--port phải nằm trong khoảng 1 đến 65535.")

    server = SharedDataServer((args.host, args.port), args.database, token)
    print("CSP shared-data server: http://{}:{}/".format(args.host, args.port))
    print("SQLite database: {}".format(server.database_path))
    if token:
        print("API access token: enabled")
    else:
        print("API access token: disabled (localhost only)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐang dừng máy chủ...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
