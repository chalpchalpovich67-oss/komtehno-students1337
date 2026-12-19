"""Локальный веб-сервер (REST API + статика) для системы учёта студентов колледжа."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import threading
import webbrowser
from urllib.parse import parse_qs, unquote, urlparse

from models import MAX_GRADES_PER_MODULE, StudentRegistry, VALID_ATTENDANCE_STATUSES, VALID_GRADE_TYPES, VALID_STATUSES
from storage import JsonStorage


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
DB_PATH = os.getenv("STUDENTS_DB_PATH", os.path.join(BASE_DIR, "students_data.json"))
IS_CLOUD = bool(os.getenv("PORT") or os.getenv("RENDER"))
HOST = os.getenv("APP_HOST", "0.0.0.0" if IS_CLOUD else "127.0.0.1")
PORT = int(os.getenv("PORT") or os.getenv("APP_PORT", "8000"))

MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
}

registry_lock = threading.Lock()
registry = StudentRegistry(JsonStorage(DB_PATH))


class StudentRequestHandler(BaseHTTPRequestHandler):
    """Обработчик HTTP-запросов для статических файлов и JSON API."""

    def log_message(self, format, *args):
        # Компактный лог запросов в консоль
        print(f"[WEB] {self.address_string()} - {format % args}")

    def _send_json(self, status_code: int, payload: dict | list) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Некорректный JSON в теле запроса: {exc}") from exc
        if not isinstance(data, dict):
            raise ValueError("Ожидался JSON-объект")
        return data

    def _serve_static(self, rel_path: str) -> None:
        if rel_path in ("", "/"):
            rel_path = "/index.html"
        safe_path = os.path.normpath(rel_path.lstrip("/"))
        full_path = os.path.abspath(os.path.join(STATIC_DIR, safe_path))
        if not full_path.startswith(os.path.abspath(STATIC_DIR)) or not os.path.isfile(full_path):
            self._send_json(404, {"error": "Файл не найден"})
            return

        ext = os.path.splitext(full_path)[1].lower()
        content_type = MIME_TYPES.get(ext, "application/octet-stream")
        with open(full_path, "rb") as f:
            content = f.read()

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/students":
            qs = parse_qs(parsed.query)
            query = qs.get("query", [""])[0]
            group_name = qs.get("group", [""])[0]
            status = qs.get("status", [""])[0]
            specialty = qs.get("specialty", [""])[0]
            sort_by = qs.get("sort_by", ["id"])[0]

            with registry_lock:
                if any([query, group_name, status, specialty]):
                    items = registry.search_students(
                        query=query,
                        group_name=group_name,
                        status=status,
                        specialty=specialty,
                    )
                    if sort_by == "id":
                        items.sort(key=lambda s: s.id)
                    elif sort_by == "group":
                        items.sort(key=lambda s: (s.group_name, s.full_name.lower()))
                    elif sort_by == "course":
                        items.sort(key=lambda s: (s.course, s.full_name.lower()))
                else:
                    items = registry.list_students(sort_by=sort_by)
                data = [s.to_dict() for s in items]
            self._send_json(200, {"students": data, "statuses": list(VALID_STATUSES)})
            return

        if path == "/api/groups":
            with registry_lock:
                groups = []
                for g in registry.list_groups():
                    item = g.to_dict()
                    item["current_count"] = registry.count_in_group(g.name)
                    groups.append(item)
            self._send_json(200, {"groups": groups})
            return

        if path == "/api/stats":
            with registry_lock:
                stats = registry.get_statistics()
            self._send_json(200, stats)
            return

        if path == "/api/subjects":
            with registry_lock:
                subjects = [sub.to_dict() for sub in registry.list_subjects()]
            self._send_json(200, {"subjects": subjects, "attendance_statuses": list(VALID_ATTENDANCE_STATUSES)})
            return

        if path == "/api/attendance":
            qs = parse_qs(parsed.query)
            group_name = qs.get("group", [""])[0]
            subject_name = qs.get("subject", [""])[0]
            date = qs.get("date", [""])[0]
            with registry_lock:
                rows = registry.get_attendance_sheet(
                    group_name=group_name,
                    subject_name=subject_name,
                    date=date,
                )
            self._send_json(200, {"records": rows, "statuses": list(VALID_ATTENDANCE_STATUSES)})
            return

        if path == "/api/grades":
            qs = parse_qs(parsed.query)
            group_name = qs.get("group", [""])[0]
            subject_name = qs.get("subject", [""])[0]
            mod_raw = qs.get("module", [""])[0].strip()
            mod_val = int(mod_raw) if mod_raw in ("1", "2") else None
            with registry_lock:
                rows = registry.get_grades_sheet(
                    group_name=group_name,
                    subject_name=subject_name,
                    module=mod_val,
                )
            self._send_json(200, {
                "records": rows,
                "grade_types": list(VALID_GRADE_TYPES),
                "max_per_module": MAX_GRADES_PER_MODULE,
            })
            return

        self._serve_static(path)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json_body()
            with registry_lock:
                if path == "/api/students":
                    student = registry.add_student(
                        full_name=body.get("full_name", ""),
                        birth_year=int(body.get("birth_year", 0)),
                        group_name=body.get("group_name", ""),
                        status=body.get("status", "активный"),
                        phone=body.get("phone", ""),
                        email=body.get("email", ""),
                    )
                    self._send_json(201, {"student": student.to_dict()})
                    return

                if path == "/api/groups":
                    group = registry.add_group(
                        name=body.get("name", ""),
                        specialty=body.get("specialty", ""),
                        course=int(body.get("course", 0)),
                        curator=body.get("curator", ""),
                        max_students=int(body.get("max_students", 30)),
                    )
                    item = group.to_dict()
                    item["current_count"] = 0
                    self._send_json(201, {"group": item})
                    return

                if path.startswith("/api/students/") and path.endswith("/transfer"):
                    student_id = int(path.split("/")[3])
                    target_group = body.get("target_group", "")
                    updated = registry.assign_to_group(student_id, target_group)
                    self._send_json(200, {"student": updated.to_dict()})
                    return

                if path == "/api/attendance":
                    rec = registry.set_attendance(
                        student_id=int(body.get("student_id", 0)),
                        subject_name=body.get("subject_name", ""),
                        date=body.get("date", ""),
                        status=body.get("status", ""),
                    )
                    self._send_json(200, {"record": rec.to_dict()})
                    return

                if path == "/api/attendance/bulk":
                    count = registry.set_attendance_bulk(
                        subject_name=body.get("subject_name", ""),
                        date=body.get("date", ""),
                        records=body.get("records", []),
                    )
                    self._send_json(200, {"saved": count})
                    return

                if path == "/api/grades":
                    rec = registry.add_grade(
                        student_id=int(body.get("student_id", 0)),
                        subject_name=body.get("subject_name", ""),
                        date=body.get("date", ""),
                        grade=int(body.get("grade", 0)),
                        grade_type=body.get("grade_type", "текущая"),
                        comment=body.get("comment", ""),
                        module=int(body.get("module", 1)),
                    )
                    self._send_json(201, {"grade": rec.to_dict()})
                    return
        except (ValueError, TypeError) as exc:
            self._send_json(400, {"error": str(exc)})
            return

        self._send_json(404, {"error": "Маршрут не найден"})

    def do_PUT(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/grades/"):
            try:
                grade_id = int(path.split("/")[3])
                body = self._read_json_body()
                updates = {}
                for key in ("grade_type", "date", "comment"):
                    if key in body and body[key] is not None:
                        updates[key] = body[key]
                for key in ("grade", "module"):
                    if key in body and body[key] != "":
                        updates[key] = int(body[key])
                with registry_lock:
                    updated = registry.edit_grade(grade_id, **updates)
                self._send_json(200, {"grade": updated.to_dict()})
                return
            except (ValueError, TypeError, IndexError) as exc:
                self._send_json(400, {"error": str(exc)})
                return

        if path.startswith("/api/students/"):
            try:
                student_id = int(path.split("/")[3])
                body = self._read_json_body()
                updates = {}
                for key in ("full_name", "status", "phone", "email", "specialty"):
                    if key in body and body[key] is not None:
                        updates[key] = body[key]
                if "birth_year" in body and body["birth_year"] != "":
                    updates["birth_year"] = int(body["birth_year"])
                if "course" in body and body["course"] != "":
                    updates["course"] = int(body["course"])

                with registry_lock:
                    updated = registry.edit_student(student_id, **updates)
                self._send_json(200, {"student": updated.to_dict()})
                return
            except (ValueError, TypeError, IndexError) as exc:
                self._send_json(400, {"error": str(exc)})
                return

        if path.startswith("/api/groups/"):
            try:
                group_name = unquote(path[len("/api/groups/"):])
                body = self._read_json_body()
                updates = {}
                for key in ("name", "specialty", "curator"):
                    if key in body and body[key] is not None:
                        updates[key] = body[key]
                for key in ("course", "max_students"):
                    if key in body and body[key] != "":
                        updates[key] = int(body[key])
                with registry_lock:
                    updated = registry.edit_group(group_name, **updates)
                    item = updated.to_dict()
                    item["current_count"] = registry.count_in_group(updated.name)
                self._send_json(200, {"group": item})
                return
            except (ValueError, TypeError) as exc:
                self._send_json(400, {"error": str(exc)})
                return

        self._send_json(404, {"error": "Маршрут не найден"})

    def do_DELETE(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/grades/"):
            try:
                grade_id = int(path.split("/")[3])
                with registry_lock:
                    removed = registry.delete_grade(grade_id)
                self._send_json(200, {"deleted": removed.to_dict()})
                return
            except (ValueError, IndexError) as exc:
                self._send_json(400, {"error": str(exc)})
                return

        if path.startswith("/api/students/"):
            try:
                student_id = int(path.split("/")[3])
                with registry_lock:
                    removed = registry.delete_student(student_id)
                self._send_json(200, {"deleted": removed.to_dict()})
                return
            except (ValueError, IndexError) as exc:
                self._send_json(400, {"error": str(exc)})
                return

        if path.startswith("/api/groups/"):
            try:
                group_name = unquote(path[len("/api/groups/"):])
                with registry_lock:
                    removed = registry.delete_group(group_name)
                self._send_json(200, {"deleted": removed.to_dict()})
                return
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return

        self._send_json(404, {"error": "Маршрут не найден"})


def run_server(open_browser: bool | None = None) -> None:
    if open_browser is None:
        open_browser = not IS_CLOUD
    server = ThreadingHTTPServer((HOST, PORT), StudentRequestHandler)
    url = f"http://{HOST}:{PORT}"
    print(f"Веб-интерфейс запущен: {url}")
    print("Для остановки сервера нажмите Ctrl+C")
    if open_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
