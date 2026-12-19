"""Скрипт заполнения базы демонстрационными группами, студентами, предметами и посещаемостью."""

import os
from models import DEFAULT_SUBJECTS, StudentRegistry
from storage import JsonStorage


DB_PATH = os.getenv("STUDENTS_DB_PATH", "students_data.json")


def seed_demo_data(db_path: str = DB_PATH) -> None:
    storage = JsonStorage(db_path)
    registry = StudentRegistry(storage)

    if registry.list_groups() or registry.list_students():
        print("В базе уже есть данные. Повторное заполнение не требуется.")
        return

    demo_groups = [
        ("ПОВТ-1-25", "Программное обеспечение ВТ", 2, "Исхакова Г. А.", 25),
        ("ПОАС-2-25", "Автоматизированные системы", 2, "Каримов Э. Р.", 25),
        ("ПИ-1-24", "Прикладная информатика", 3, "Асанова А. К.", 25),
        ("ТОС-1-25", "Техническое обслуживание систем", 1, "Бектуров Т. М.", 20),
    ]
    for name, spec, course, curator, limit in demo_groups:
        registry.add_group(name, spec, course, curator, limit)

    demo_students = [
        ("Исраилов Данил", 2008, "ПОВТ-1-25", "активный", "+996 555 101-201", "danil@college.kg"),
        ("Абдыкадыров Алихан", 2008, "ПОАС-2-25", "активный", "+996 555 102-202", "alikhan@college.kg"),
        ("Дайырбеков Ислам", 2008, "ПОВТ-1-25", "активный", "+996 700 203-304", "islam@college.kg"),
        ("Токтогулова Айгерим", 2007, "ПИ-1-24", "активный", "+996 770 304-405", "aigerim@college.kg"),
        ("Мамбетов Эмир", 2008, "ПОВТ-1-25", "активный", "+996 550 405-506", "emir@college.kg"),
        ("Садыкова Малика", 2009, "ТОС-1-25", "активный", "+996 701 506-607", "malika@college.kg"),
        ("Осмонов Бекзат", 2007, "ПИ-1-24", "академический отпуск", "+996 551 607-708", "bekzat@college.kg"),
        ("Кубанычбекова Сезим", 2008, "ПОАС-2-25", "активный", "+996 702 708-809", "sezim@college.kg"),
        ("Жумабеков Арсен", 2009, "ТОС-1-25", "активный", "+996 552 809-910", "arsen@college.kg"),
        ("Нурлан уулу Тимур", 2006, "ПИ-1-24", "выпускник", "+996 771 910-011", "timur@college.kg"),
    ]
    created_ids = []
    for full_name, year, group, status, phone, email in demo_students:
        st = registry.add_student(
            full_name=full_name,
            birth_year=year,
            group_name=group,
            status=status,
            phone=phone,
            email=email,
        )
        created_ids.append(st)

    # Демонстрационные записи посещаемости для первой группы (ПОВТ-1-25)
    povt_students = [s for s in created_ids if s.group_name == "ПОВТ-1-25"]
    demo_dates = ["2026-12-16", "2026-12-17", "2026-12-18"]
    for subj_name, _ in DEFAULT_SUBJECTS[:2]:
        for d_idx, dt in enumerate(demo_dates):
            for s_idx, st in enumerate(povt_students):
                if s_idx == 2 and d_idx == 1:
                    status = "опоздал"
                elif s_idx == 1 and d_idx == 0:
                    status = "отсутствовал"
                else:
                    status = "присутствовал"
                registry.set_attendance(st.id, subj_name, dt, status)

    # Демонстрационные оценки для группы ПОВТ-1-25 (Модуль 1 и Модуль 2)
    demo_grades = [
        # Модуль 1
        (0, DEFAULT_SUBJECTS[0][0], "2026-10-15", 5, "лабораторная", "Отличная защита", 1),
        (0, DEFAULT_SUBJECTS[0][0], "2026-10-28", 5, "модуль", "1 модуль сдан", 1),
        (1, DEFAULT_SUBJECTS[0][0], "2026-10-15", 4, "текущая", "", 1),
        (1, DEFAULT_SUBJECTS[0][0], "2026-10-28", 4, "модуль", "", 1),
        (2, DEFAULT_SUBJECTS[0][0], "2026-10-17", 4, "лабораторная", "", 1),
        # Модуль 2
        (0, DEFAULT_SUBJECTS[0][0], "2026-12-16", 5, "лабораторная", "", 2),
        (0, DEFAULT_SUBJECTS[0][0], "2026-12-18", 4, "модуль", "", 2),
        (1, DEFAULT_SUBJECTS[0][0], "2026-12-17", 5, "контрольная", "Хороший прогресс", 2),
        (2, DEFAULT_SUBJECTS[0][0], "2026-12-18", 3, "текущая", "Доработать практику", 2),
        # Основы алгоритмизации и программирования
        (0, DEFAULT_SUBJECTS[1][0], "2026-10-20", 5, "контрольная", "Всё верно", 1),
        (1, DEFAULT_SUBJECTS[1][0], "2026-10-20", 3, "текущая", "Доработать циклы", 1),
        (2, DEFAULT_SUBJECTS[1][0], "2026-10-22", 5, "лабораторная", "", 1),
        (0, DEFAULT_SUBJECTS[1][0], "2026-12-17", 5, "модуль", "Отлично", 2),
        (1, DEFAULT_SUBJECTS[1][0], "2026-12-17", 4, "модуль", "", 2),
        (2, DEFAULT_SUBJECTS[1][0], "2026-12-18", 4, "модуль", "", 2),
    ]
    for s_idx, subj_name, dt, gr, gtype, comment, mod in demo_grades:
        registry.add_grade(povt_students[s_idx].id, subj_name, dt, gr, gtype, comment, module=mod)

    print(
        f"Демонстрационные данные созданы: {len(demo_groups)} групп, "
        f"{len(demo_students)} студентов, {len(DEFAULT_SUBJECTS)} предметов."
    )


if __name__ == "__main__":
    seed_demo_data()
