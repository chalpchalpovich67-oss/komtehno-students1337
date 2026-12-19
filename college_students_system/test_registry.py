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



    def test_default_subjects_loaded(self):
        subjects = self.registry.list_subjects()
        self.assertEqual(len(subjects), 6)
        names = [s.name for s in subjects]
        self.assertIn("Основы алгоритмизации и программирования", names)
        self.assertIn("Web-программирование", names)

    def test_set_and_update_attendance(self):
        st = self.registry.add_student("Иванов Иван", 2008, "ПОВТ-1-25")
        subj = "Основы алгоритмизации и программирования"
        self.registry.set_attendance(st.id, subj, "2026-12-18", "присутствовал")
        sheet = self.registry.get_attendance_sheet("ПОВТ-1-25", subj, "2026-12-18")
        self.assertEqual(sheet[0]["status"], "присутствовал")
        self.assertEqual(sheet[0]["attendance_rate"], 100)

        self.registry.set_attendance(st.id, subj, "2026-12-18", "отсутствовал")
        sheet2 = self.registry.get_attendance_sheet("ПОВТ-1-25", subj, "2026-12-18")
        self.assertEqual(sheet2[0]["status"], "отсутствовал")
        self.assertEqual(sheet2[0]["attendance_rate"], 0)

    def test_invalid_attendance_rejected(self):
        st = self.registry.add_student("Иванов Иван", 2008, "ПОВТ-1-25")
        with self.assertRaises(ValueError):
            self.registry.set_attendance(st.id, "Основы ИИ", "2026-12-18", "непонятно")
        with self.assertRaises(ValueError):
            self.registry.set_attendance(st.id, "Несуществующий предмет", "2026-12-18", "присутствовал")
        with self.assertRaises(ValueError):
            self.registry.set_attendance(st.id, "Основы ИИ", "18.12.2026", "присутствовал")

    def test_attendance_bulk_and_delete_cleanup(self):
        s1 = self.registry.add_student("Первый Студент", 2008, "ПОВТ-1-25")
        s2 = self.registry.add_student("Второй Студент", 2008, "ПОВТ-1-25")
        saved = self.registry.set_attendance_bulk(
            "Web-программирование",
            "2026-12-18",
            [
                {"student_id": s1.id, "status": "присутствовал"},
                {"student_id": s2.id, "status": "опоздал"},
            ],
        )
        self.assertEqual(saved, 2)
        self.registry.delete_student(s1.id)
        sheet = self.registry.get_attendance_sheet("ПОВТ-1-25", "Web-программирование", "2026-12-18")
        self.assertEqual(len(sheet), 1)
        self.assertEqual(sheet[0]["student_id"], s2.id)
        self.assertEqual(sheet[0]["status"], "опоздал")



    def test_add_and_delete_grade(self):
        st = self.registry.add_student("Иванов Иван", 2008, "ПОВТ-1-25")
        subj = "Основы алгоритмизации и программирования"
        g1 = self.registry.add_grade(st.id, subj, "2026-12-18", 5, "лабораторная", "Отлично")
        sheet = self.registry.get_grades_sheet("ПОВТ-1-25", subj)
        self.assertEqual(sheet[0]["count"], 1)
        self.assertEqual(sheet[0]["average"], 5.0)
        self.registry.delete_grade(g1.id)
        sheet2 = self.registry.get_grades_sheet("ПОВТ-1-25", subj)
        self.assertEqual(sheet2[0]["count"], 0)
        self.assertIsNone(sheet2[0]["average"])

    def test_grades_average_calculation(self):
        st = self.registry.add_student("Петров Пётр", 2008, "ПОВТ-1-25")
        subj = "Web-программирование"
        self.registry.add_grade(st.id, subj, "2026-12-16", 5, "текущая")
        self.registry.add_grade(st.id, subj, "2026-12-17", 4, "модуль")
        self.registry.add_grade(st.id, subj, "2026-12-18", 4, "контрольная")
        sheet = self.registry.get_grades_sheet("ПОВТ-1-25", subj)
        self.assertEqual(sheet[0]["count"], 3)
        self.assertEqual(sheet[0]["average"], 4.33)

    def test_invalid_grade_rejected(self):
        st = self.registry.add_student("Сидоров Илья", 2008, "ПОВТ-1-25")
        with self.assertRaises(ValueError):
            self.registry.add_grade(st.id, "Основы ИИ", "2026-12-18", 6, "текущая")
        with self.assertRaises(ValueError):
            self.registry.add_grade(st.id, "Основы ИИ", "2026-12-18", 1, "текущая")
        with self.assertRaises(ValueError):
            self.registry.add_grade(st.id, "Основы ИИ", "2026-12-18", 5, "неизвестный тип")
        with self.assertRaises(ValueError):
            self.registry.add_grade(st.id, "Нет предмета", "2026-12-18", 5, "текущая")

    def test_grades_deleted_with_student(self):
        st = self.registry.add_student("Удаляемый Студент", 2008, "ПОВТ-1-25")
        self.registry.add_grade(st.id, "Профессиональная математика", "2026-12-18", 5, "экзамен")
        self.registry.delete_student(st.id)
        reloaded = StudentRegistry(JsonStorage(self.db_path))
        sheet = reloaded.get_grades_sheet("ПОВТ-1-25", "Профессиональная математика")
        self.assertEqual(sheet, [])



    def test_modules_1_2_and_final_average(self):
        st = self.registry.add_student("Модульный Студент", 2008, "ПОВТ-1-25")
        subj = "Архитектура ЭВМ и вычислительных систем"
        self.registry.add_grade(st.id, subj, "2026-10-15", 5, "текущая", module=1)
        self.registry.add_grade(st.id, subj, "2026-10-20", 3, "модуль", module=1)
        self.registry.add_grade(st.id, subj, "2026-12-15", 5, "модуль", module=2)

        m1 = self.registry.get_grades_sheet("ПОВТ-1-25", subj, module=1)[0]
        m2 = self.registry.get_grades_sheet("ПОВТ-1-25", subj, module=2)[0]
        summary = self.registry.get_grades_sheet("ПОВТ-1-25", subj, module=None)[0]

        self.assertEqual(m1["count"], 2)
        self.assertEqual(m1["average"], 4.0)
        self.assertEqual(m2["count"], 1)
        self.assertEqual(m2["average"], 5.0)
        self.assertEqual(summary["module_1_avg"], 4.0)
        self.assertEqual(summary["module_2_avg"], 5.0)
        self.assertEqual(summary["final_avg"], 4.5)
        self.assertEqual(summary["final_grade"], 4)

        with self.assertRaises(ValueError):
            self.registry.add_grade(st.id, subj, "2026-12-18", 5, "текущая", module=3)



    def test_grade_limit_per_module_enforced(self):
        st = self.registry.add_student("Лимитный Студент", 2008, "ПОВТ-1-25")
        subj = "Основы ИИ"
        for day in range(1, 11):
            self.registry.add_grade(st.id, subj, f"2026-10-{day:02d}", 5, "текущая", module=1)
        with self.assertRaises(ValueError):
            self.registry.add_grade(st.id, subj, "2026-10-11", 4, "текущая", module=1)
        # Модуль 2 при этом остаётся свободным
        g2 = self.registry.add_grade(st.id, subj, "2026-12-10", 4, "модуль", module=2)
        self.assertEqual(g2.module, 2)



    def test_edit_grade_updates_fields(self):
        st = self.registry.add_student("Тест Оценки", 2008, "ПОВТ-1-25")
        subj = "Web-программирование"
        g = self.registry.add_grade(st.id, subj, "2026-10-15", 3, "текущая", "Слабо", module=1)
        updated = self.registry.edit_grade(
            g.id, grade=5, grade_type="модуль", comment="Пересдал отлично", module=2
        )
        self.assertEqual(updated.grade, 5)
        self.assertEqual(updated.grade_type, "модуль")
        self.assertEqual(updated.comment, "Пересдал отлично")
        self.assertEqual(updated.module, 2)


if __name__ == "__main__":
    unittest.main()
