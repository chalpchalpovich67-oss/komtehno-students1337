"""Модуль хранения данных системы учёта студентов в формате JSON."""

import json
import os
import tempfile


DEFAULT_DATA = {
    "next_id": 1,
    "groups": [],
    "students": [],
    "subjects": [],
    "attendance": [],
    "grades": [],
}


class JsonStorage:
    """Класс для безопасного чтения и записи данных в JSON-файл."""

    def __init__(self, file_path: str = "students_data.json"):
        self.file_path = file_path

    def load_data(self) -> dict:
        """Загружает данные из JSON-файла или создаёт пустую структуру."""
        if not os.path.exists(self.file_path):
            return {
                "next_id": DEFAULT_DATA["next_id"],
                "groups": [],
                "students": [],
                "subjects": [],
                "attendance": [],
                "grades": [],
            }

        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Файл данных '{self.file_path}' повреждён (ошибка JSON): {exc}"
            ) from exc
        except OSError as exc:
            raise RuntimeError(
                f"Не удалось прочитать файл '{self.file_path}': {exc}"
            ) from exc

        if not isinstance(data, dict):
            raise ValueError("Корневой элемент JSON должен быть объектом (словарем)")

        return {
            "next_id": int(data.get("next_id", 1)),
            "groups": list(data.get("groups", [])),
            "students": list(data.get("students", [])),
            "subjects": list(data.get("subjects", [])),
            "attendance": list(data.get("attendance", [])),
            "grades": list(data.get("grades", [])),
        }

    def save_data(self, data: dict) -> None:
        """Атомарно сохраняет данные в JSON-файл с отступами и UTF-8."""
        directory = os.path.dirname(os.path.abspath(self.file_path))
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

        fd, temp_path = tempfile.mkstemp(
            prefix=".tmp_students_", suffix=".json", dir=directory or "."
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
                json.dump(data, tmp_file, ensure_ascii=False, indent=2)
            os.replace(temp_path, self.file_path)
        except OSError as exc:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise RuntimeError(
                f"Не удалось сохранить данные в '{self.file_path}': {exc}"
            ) from exc
