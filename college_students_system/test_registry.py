"""Автоматические модульные тесты системы учёта студентов колледжа."""

import os
import tempfile
import unittest

from models import Group, Person, Student, StudentRegistry
from storage import JsonStorage


class TestStudentSystem(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_students.json")
        self.storage = JsonStorage(self.db_path)
        self.registry = StudentRegistry(self.storage)
        self.registry.add_group("ПОВТ-1-25", "ПОВТ", 2, "Исхакова Г. А.", 2)
        self.registry.add_group("ПИ-1-24", "Прикладная информатика", 3, "Асанова А. К.", 5)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_cannot_instantiate_abstract_person(self):
        with self.assertRaises(TypeError):
            Person(1, "Тестов Тест", 2008)

    def test_add_student_success(self):
        student = self.registry.add_student("Иванов Иван", 2008, "ПОВТ-1-25")
        self.assertEqual(student.id, 1)
        self.assertEqual(student.group_name, "ПОВТ-1-25")
        self.assertEqual(student.course, 2)
        self.assertEqual(student.status, "активный")

    def test_invalid_full_name_rejected(self):
        with self.assertRaises(ValueError):
            self.registry.add_student("А1", 2008, "ПОВТ-1-25")
        with self.assertRaises(ValueError):
            self.registry.add_student("   ", 2008, "ПОВТ-1-25")

    def test_invalid_birth_year_rejected(self):
        with self.assertRaises(ValueError):
            self.registry.add_student("Петров Пётр", 1900, "ПОВТ-1-25")

    def test_invalid_course_and_status_rejected(self):
        student = self.registry.add_student("Сидоров Илья", 2008, "ПОВТ-1-25")
        with self.assertRaises(ValueError):
            self.registry.edit_student(student.id, course=6)
        with self.assertRaises(ValueError):
            self.registry.edit_student(student.id, status="неизвестно")

    def test_invalid_phone_and_email_rejected(self):
        with self.assertRaises(ValueError):
            self.registry.add_student(
                "Алиева Алина", 2008, "ПОВТ-1-25", phone="abc"
            )
        with self.assertRaises(ValueError):
            self.registry.add_student(
                "Алиева Алина", 2008, "ПОВТ-1-25", email="wrong-email"
            )

    def test_group_capacity_limit_enforced(self):
        self.registry.add_student("Студент Один", 2008, "ПОВТ-1-25")
        self.registry.add_student("Студент Два", 2008, "ПОВТ-1-25")
        with self.assertRaises(ValueError):
            self.registry.add_student("Студент Три", 2008, "ПОВТ-1-25")

    def test_duplicate_group_rejected(self):
        with self.assertRaises(ValueError):
            self.registry.add_group("ПОВТ-1-25", "ПОВТ", 2, "Другой Куратор", 25)

    def test_edit_student_updates_fields(self):
        student = self.registry.add_student("Касымов Бек", 2008, "ПОВТ-1-25")
        updated = self.registry.edit_student(
            student.id,
            full_name="Касымов Бекзат",
            status="академический отпуск",
            phone="+996 555 111-222",
        )
        self.assertEqual(updated.full_name, "Касымов Бекзат")
        self.assertEqual(updated.status, "академический отпуск")
        self.assertEqual(updated.phone, "+996 555 111-222")

    def test_assign_to_another_group(self):
        student = self.registry.add_student("Оморов Азамат", 2008, "ПОВТ-1-25")
        moved = self.registry.assign_to_group(student.id, "ПИ-1-24")
        self.assertEqual(moved.group_name, "ПИ-1-24")
        self.assertEqual(moved.course, 3)
        self.assertEqual(moved.specialty, "Прикладная информатика")

    def test_assign_to_same_or_missing_group_fails(self):
        student = self.registry.add_student("Оморов Азамат", 2008, "ПОВТ-1-25")
        with self.assertRaises(ValueError):
            self.registry.assign_to_group(student.id, "ПОВТ-1-25")
        with self.assertRaises(ValueError):
            self.registry.assign_to_group(student.id, "НЕТ-ТАКОЙ")

    def test_delete_student(self):
        student = self.registry.add_student("Удаляемый Студент", 2008, "ПОВТ-1-25")
        removed = self.registry.delete_student(student.id)
        self.assertEqual(removed.id, student.id)
        self.assertIsNone(self.registry.get_student(student.id))
        with self.assertRaises(ValueError):
            self.registry.delete_student(student.id)

    def test_search_filter_and_sort(self):
        self.registry.add_student("Якубов Тимур", 2008, "ПОВТ-1-25", status="активный")
        self.registry.add_student("Абдуллаева Айдана", 2007, "ПИ-1-24", status="выпускник")

        by_query = self.registry.search_students(query="айдана")
        self.assertEqual(len(by_query), 1)
        self.assertEqual(by_query[0].full_name, "Абдуллаева Айдана")

        by_group = self.registry.search_students(group_name="ПОВТ-1-25")
        self.assertEqual(len(by_query), 1)
        self.assertEqual(by_group[0].group_name, "ПОВТ-1-25")

        sorted_names = [s.full_name for s in self.registry.list_students(sort_by="name")]
        self.assertEqual(sorted_names, ["Абдуллаева Айдана", "Якубов Тимур"])

    def test_data_persists_across_reload(self):
        s = self.registry.add_student("Сохранённый Студент", 2008, "ПОВТ-1-25")
        reloaded = StudentRegistry(JsonStorage(self.db_path))
        loaded_student = reloaded.get_student(s.id)
        self.assertIsNotNone(loaded_student)
        self.assertEqual(loaded_student.full_name, "Сохранённый Студент")
        self.assertEqual(len(reloaded.list_groups()), 2)

    def test_corrupted_json_raises_clear_error(self):
        with open(self.db_path, "w", encoding="utf-8") as f:
            f.write("{not valid json")
        with self.assertRaises(ValueError):
            StudentRegistry(JsonStorage(self.db_path))

    def test_statistics_counts(self):
        self.registry.add_student("Студент А", 2008, "ПОВТ-1-25", status="активный")
        self.registry.add_student("Студент Б", 2007, "ПИ-1-24", status="выпускник")
        stats = self.registry.get_statistics()
        self.assertEqual(stats["total_students"], 2)
        self.assertEqual(stats["total_groups"], 2)
        self.assertEqual(stats["by_status"]["активный"], 1)
        self.assertEqual(stats["by_status"]["выпускник"], 1)


    def test_edit_group_and_sync_students(self):
        s = self.registry.add_student("Тест Студент", 2008, "ПОВТ-1-25")
        updated = self.registry.edit_group("ПОВТ-1-25", name="ПОВТ-2-25", course=3, curator="Новый Куратор", max_students=10)
        self.assertEqual(updated.name, "ПОВТ-2-25")
        self.assertEqual(self.registry.get_student(s.id).group_name, "ПОВТ-2-25")
        self.assertEqual(updated.course, 3)
        self.assertEqual(updated.curator, "Новый Куратор")
        self.assertEqual(self.registry.get_student(s.id).course, 3)

    def test_delete_group_empty_and_non_empty(self):
        self.registry.add_student("Занятый Студент", 2008, "ПОВТ-1-25")
        with self.assertRaises(ValueError):
            self.registry.delete_group("ПОВТ-1-25")
        self.registry.add_group("ПУСТАЯ-1", "ПОВТ", 1, "Куратор А. А.", 20)
        removed = self.registry.delete_group("ПУСТАЯ-1")
        self.assertEqual(removed.name, "ПУСТАЯ-1")
        self.assertIsNone(self.registry.get_group("ПУСТАЯ-1"))


if __name__ == "__main__":
    unittest.main()
