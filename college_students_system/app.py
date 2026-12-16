"""Консольный интерфейс системы учёта студентов колледжа."""

import os
from models import StudentRegistry, VALID_STATUSES
from storage import JsonStorage


DEFAULT_DB_PATH = os.getenv("STUDENTS_DB_PATH", "students_data.json")


def print_header(title: str) -> None:
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def input_int(prompt: str, allow_empty: bool = False) -> int | None:
    while True:
        raw = input(prompt).strip()
        if allow_empty and raw == "":
            return None
        try:
            return int(raw)
        except ValueError:
            print("Ошибка: введите корректное целое число.")


def show_students_table(students: list) -> None:
    if not students:
        print("Список студентов пуст.")
        return

    print(
        f"\n{'ID':<4} {'ФИО':<28} {'Группа':<12} {'Курс':<5} {'Статус':<20} {'Телефон':<16}"
    )
    print("-" * 90)
    for s in students:
        print(
            f"{s.id:<4} {s.full_name[:27]:<28} {s.group_name:<12} "
            f"{s.course:<5} {s.status:<20} {s.phone:<16}"
        )


def handle_list_students(registry: StudentRegistry) -> None:
    print_header("Список студентов")
    print("Сортировка: 1 — по ID, 2 — по ФИО, 3 — по группе, 4 — по курсу")
    choice = input("Выберите сортировку [1]: ").strip() or "1"
    sort_map = {"1": "id", "2": "name", "3": "group", "4": "course"}
    sort_by = sort_map.get(choice, "id")
    show_students_table(registry.list_students(sort_by=sort_by))


def handle_add_student(registry: StudentRegistry) -> None:
    print_header("Добавление нового студента")
    groups = registry.list_groups()
    if not groups:
        print("В системе нет ни одной группы. Сначала создайте учебную группу.")
        return

    print("Доступные группы:")
    for idx, grp in enumerate(groups, start=1):
        count = registry.count_in_group(grp.name)
        print(f"  {idx}. {grp.name} ({grp.specialty}, {grp.course} курс) [{count}/{grp.max_students}]")

    full_name = input("ФИО студента: ").strip()
    birth_year = input_int("Год рождения (например, 2008): ")
    group_name = input("Название группы: ").strip()
    phone = input("Телефон (необязательно): ").strip()
    email = input("Email (необязательно): ").strip()

    try:
        student = registry.add_student(
            full_name=full_name,
            birth_year=birth_year,
            group_name=group_name,
            phone=phone,
            email=email,
        )
        print(f"Успешно добавлен: {student.get_info()}")
    except ValueError as exc:
        print(f"Ошибка при добавлении: {exc}")


def handle_edit_student(registry: StudentRegistry) -> None:
    print_header("Редактирование данных студента")
    student_id = input_int("Введите ID студента: ")
    student = registry.get_student(student_id)
    if student is None:
        print(f"Студент с ID {student_id} не найден.")
        return

    print(f"Текущие данные: {student.get_info()}")
    print("Оставьте поле пустым, чтобы сохранить текущее значение.")

    updates = {}
    new_name = input(f"Новое ФИО [{student.full_name}]: ").strip()
    if new_name:
        updates["full_name"] = new_name

    new_year = input_int(f"Год рождения [{student.birth_year}]: ", allow_empty=True)
    if new_year is not None:
        updates["birth_year"] = new_year

    new_course = input_int(f"Курс (1-4) [{student.course}]: ", allow_empty=True)
    if new_course is not None:
        updates["course"] = new_course

    print(f"Доступные статусы: {', '.join(VALID_STATUSES)}")
    new_status = input(f"Статус [{student.status}]: ").strip()
    if new_status:
        updates["status"] = new_status

    new_phone = input(f"Телефон [{student.phone or '-'}]: ").strip()
    if new_phone:
        updates["phone"] = new_phone

    new_email = input(f"Email [{student.email or '-'}]: ").strip()
    if new_email:
        updates["email"] = new_email

    if not updates:
        print("Изменения не внесены.")
        return

    try:
        updated = registry.edit_student(student_id, **updates)
        print(f"Данные обновлены: {updated.get_info()}")
    except ValueError as exc:
        print(f"Ошибка обновления: {exc}")


def handle_assign_group(registry: StudentRegistry) -> None:
    print_header("Распределение / перевод студента в группу")
    student_id = input_int("Введите ID студента: ")
    student = registry.get_student(student_id)
    if student is None:
        print(f"Студент с ID {student_id} не найден.")
        return

    print(f"Студент: {student.full_name}, текущая группа: {student.group_name}")
    groups = registry.list_groups()
    for grp in groups:
        count = registry.count_in_group(grp.name)
        print(f"  - {grp.name} ({grp.specialty}, {grp.course} курс) [{count}/{grp.max_students}]")

    target_group = input("Целевая группа: ").strip()
    try:
        updated = registry.assign_to_group(student_id, target_group)
        print(f"Перевод выполнен: {updated.get_info()}")
    except ValueError as exc:
        print(f"Ошибка перевода: {exc}")


def handle_search_students(registry: StudentRegistry) -> None:
    print_header("Поиск и фильтрация студентов")
    query = input("ФИО или ID (пусто — все): ").strip()
    group_name = input("Группа (пусто — любая): ").strip()
    status = input("Статус (пусто — любой): ").strip()
    specialty = input("Специальность (пусто — любая): ").strip()

    found = registry.search_students(
        query=query, group_name=group_name, status=status, specialty=specialty
    )
    print(f"\nНайдено записей: {len(found)}")
    show_students_table(found)


def handle_delete_student(registry: StudentRegistry) -> None:
    print_header("Удаление студента")
    student_id = input_int("Введите ID студента для удаления: ")
    student = registry.get_student(student_id)
    if student is None:
        print(f"Студент с ID {student_id} не найден.")
        return

    print(f"Вы выбрали: {student.get_info()}")
    confirm = input("Подтвердите удаление (да/нет): ").strip().lower()
    if confirm not in ("да", "д", "yes", "y"):
        print("Удаление отменено.")
        return

    try:
        removed = registry.delete_student(student_id)
        print(f"Студент '{removed.full_name}' удалён из системы.")
    except ValueError as exc:
        print(f"Ошибка: {exc}")


def handle_groups_menu(registry: StudentRegistry) -> None:
    print_header("Управление учебными группами")
    print("1 — Показать все группы")
    print("2 — Добавить новую группу")
    print("3 — Показать состав группы")
    choice = input("Выберите действие: ").strip()

    if choice == "1":
        groups = registry.list_groups()
        if not groups:
            print("Групп пока нет.")
            return
        for grp in groups:
            cnt = registry.count_in_group(grp.name)
            print(f"  {grp.get_info()} | Заполнено: {cnt}/{grp.max_students}")
    elif choice == "2":
        name = input("Название группы (например, ПОВТ-1-25): ").strip()
        specialty = input("Специальность (например, ПОВТ): ").strip()
        course = input_int("Курс (1-4): ")
        curator = input("ФИО куратора: ").strip()
        max_students = input_int("Лимит студентов [30]: ", allow_empty=True) or 30
        try:
            grp = registry.add_group(name, specialty, course, curator, max_students)
            print(f"Группа создана: {grp.get_info()}")
        except ValueError as exc:
            print(f"Ошибка: {exc}")
    elif choice == "3":
        group_name = input("Введите название группы: ").strip()
        students = registry.search_students(group_name=group_name)
        print(f"Состав группы {group_name} ({len(students)} чел.):")
        show_students_table(students)
    else:
        print("Неверный пункт меню.")


def handle_statistics(registry: StudentRegistry) -> None:
    print_header("Статистика по колледжу")
    stats = registry.get_statistics()
    print(f"Всего студентов: {stats['total_students']}")
    print(f"Всего групп:     {stats['total_groups']}")

    print("\nПо статусам:")
    for status, cnt in stats["by_status"].items():
        print(f"  - {status}: {cnt}")

    print("\nПо курсам:")
    for course, cnt in stats["by_course"].items():
        print(f"  - {course} курс: {cnt}")

    print("\nПо группам:")
    for group_name, cnt in stats["by_group"].items():
        grp = registry.get_group(group_name)
        limit = grp.max_students if grp else "?"
        print(f"  - {group_name}: {cnt}/{limit}")


def main() -> None:
    storage = JsonStorage(DEFAULT_DB_PATH)
    try:
        registry = StudentRegistry(storage)
    except (ValueError, RuntimeError) as exc:
        print(f"Критическая ошибка загрузки данных: {exc}")
        return

    while True:
        print_header("СИСТЕМА УЧЁТА СТУДЕНТОВ КОЛЛЕДЖА")
        print("1. Список всех студентов")
        print("2. Добавить студента")
        print("3. Редактировать студента")
        print("4. Перевести студента в другую группу")
        print("5. Поиск и фильтрация студентов")
        print("6. Удалить студента")
        print("7. Управление группами")
        print("8. Статистика по колледжу")
        print("0. Выход")

        choice = input("\nВыберите пункт меню: ").strip()
        if choice == "1":
            handle_list_students(registry)
        elif choice == "2":
            handle_add_student(registry)
        elif choice == "3":
            handle_edit_student(registry)
        elif choice == "4":
            handle_assign_group(registry)
        elif choice == "5":
            handle_search_students(registry)
        elif choice == "6":
            handle_delete_student(registry)
        elif choice == "7":
            handle_groups_menu(registry)
        elif choice == "8":
            handle_statistics(registry)
        elif choice == "0":
            print("Данные сохранены. Работа завершена.")
            break
        else:
            print("Неизвестная команда. Выберите номер от 0 до 8.")


if __name__ == "__main__":
    main()
