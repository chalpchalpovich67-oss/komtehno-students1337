"""Модели предметной области и менеджер учёта студентов колледжа."""

from abc import ABC, abstractmethod
from datetime import datetime
import re


VALID_STATUSES = (
    "активный",
    "академический отпуск",
    "отчислен",
    "выпускник",
)


class Person(ABC):
    """Абстрактный базовый класс для описания человека в системе колледжа."""

    def __init__(self, person_id: int, full_name: str, birth_year: int):
        if not isinstance(person_id, int) or person_id <= 0:
            raise ValueError("Идентификатор должен быть положительным целым числом")
        self._id = person_id
        self.full_name = full_name
        self.birth_year = birth_year

    @property
    def id(self) -> int:
        return self._id

    @property
    def full_name(self) -> str:
        return self._full_name

    @full_name.setter
    def full_name(self, value: str) -> None:
        cleaned = " ".join(str(value).strip().split())
        if len(cleaned) < 3:
            raise ValueError("ФИО должно содержать не менее 3 символов")
        if any(ch.isdigit() for ch in cleaned):
            raise ValueError("ФИО не должно содержать цифр")
        self._full_name = cleaned

    @property
    def birth_year(self) -> int:
        return self._birth_year

    @birth_year.setter
    def birth_year(self, value: int) -> None:
        current_year = datetime.now().year
        if not isinstance(value, int) or not (1960 <= value <= current_year - 14):
            raise ValueError(
                f"Год рождения должен быть целым числом от 1960 до {current_year - 14}"
            )
        self._birth_year = value

    @abstractmethod
    def get_info(self) -> str:
        """Возвращает краткое строковое описание объекта."""

    @abstractmethod
    def to_dict(self) -> dict:
        """Преобразует объект в словарь для сохранения в JSON."""


class Student(Person):
    """Класс, описывающий студента колледжа."""

    def __init__(
        self,
        person_id: int,
        full_name: str,
        birth_year: int,
        group_name: str,
        specialty: str,
        course: int,
        status: str = "активный",
        phone: str = "",
        email: str = "",
    ):
        super().__init__(person_id, full_name, birth_year)
        self.group_name = group_name
        self.specialty = specialty
        self.course = course
        self.status = status
        self.phone = phone
        self.email = email

    @property
    def group_name(self) -> str:
        return self._group_name

    @group_name.setter
    def group_name(self, value: str) -> None:
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Название группы не может быть пустым")
        self._group_name = cleaned

    @property
    def specialty(self) -> str:
        return self._specialty

    @specialty.setter
    def specialty(self, value: str) -> None:
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Специальность не может быть пустой")
        self._specialty = cleaned

    @property
    def course(self) -> int:
        return self._course

    @course.setter
    def course(self, value: int) -> None:
        if not isinstance(value, int) or not (1 <= value <= 4):
            raise ValueError("Курс должен быть целым числом от 1 до 4")
        self._course = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        cleaned = str(value).strip().lower()
        if cleaned not in VALID_STATUSES:
            allowed = ", ".join(VALID_STATUSES)
            raise ValueError(f"Недопустимый статус. Допустимые значения: {allowed}")
        self._status = cleaned

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str) -> None:
        cleaned = str(value).strip()
        if cleaned and not re.fullmatch(r"[+\d\s\-()]{7,20}", cleaned):
            raise ValueError("Некорректный формат номера телефона")
        self._phone = cleaned

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        cleaned = str(value).strip()
        if cleaned and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", cleaned):
            raise ValueError("Некорректный формат электронной почты")
        self._email = cleaned

    def get_info(self) -> str:
        return (
            f"[{self.id}] {self.full_name} | Группа: {self.group_name} | "
            f"Курс: {self.course} | Спец.: {self.specialty} | Статус: {self.status}"
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "full_name": self.full_name,
            "birth_year": self.birth_year,
            "group_name": self.group_name,
            "specialty": self.specialty,
            "course": self.course,
            "status": self.status,
            "phone": self.phone,
            "email": self.email,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Student":
        return cls(
            person_id=int(data["id"]),
            full_name=data["full_name"],
            birth_year=int(data["birth_year"]),
            group_name=data["group_name"],
            specialty=data["specialty"],
            course=int(data["course"]),
            status=data.get("status", "активный"),
            phone=data.get("phone", ""),
            email=data.get("email", ""),
        )


class Group:
    """Класс, описывающий учебную группу колледжа."""

    def __init__(
        self,
        name: str,
        specialty: str,
        course: int,
        curator: str,
        max_students: int = 30,
    ):
        self.name = name
        self.specialty = specialty
        self.course = course
        self.curator = curator
        self.max_students = max_students

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        cleaned = str(value).strip()
        if len(cleaned) < 2:
            raise ValueError("Название группы должно содержать не менее 2 символов")
        self._name = cleaned

    @property
    def specialty(self) -> str:
        return self._specialty

    @specialty.setter
    def specialty(self, value: str) -> None:
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Специальность группы не может быть пустой")
        self._specialty = cleaned

    @property
    def course(self) -> int:
        return self._course

    @course.setter
    def course(self, value: int) -> None:
        if not isinstance(value, int) or not (1 <= value <= 4):
            raise ValueError("Курс группы должен быть от 1 до 4")
        self._course = value

    @property
    def curator(self) -> str:
        return self._curator

    @curator.setter
    def curator(self, value: str) -> None:
        cleaned = str(value).strip()
        if len(cleaned) < 3:
            raise ValueError("ФИО куратора должно содержать не менее 3 символов")
        self._curator = cleaned

    @property
    def max_students(self) -> int:
        return self._max_students

    @max_students.setter
    def max_students(self, value: int) -> None:
        if not isinstance(value, int) or not (1 <= value <= 60):
            raise ValueError("Максимальное количество студентов должно быть от 1 до 60")
        self._max_students = value

    def get_info(self) -> str:
        return (
            f"Группа {self.name} ({self.specialty}, {self.course} курс) | "
            f"Куратор: {self.curator} | Лимит: {self.max_students}"
        )

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "specialty": self.specialty,
            "course": self.course,
            "curator": self.curator,
            "max_students": self.max_students,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Group":
        return cls(
            name=data["name"],
            specialty=data["specialty"],
            course=int(data["course"]),
            curator=data["curator"],
            max_students=int(data.get("max_students", 30)),
        )


class StudentRegistry:
    """Менеджер учёта студентов и учебных групп колледжа."""

    def __init__(self, storage):
        self._storage = storage
        self._groups: dict[str, Group] = {}
        self._students: dict[int, Student] = {}
        self._next_id: int = 1
        self.load()

    def load(self) -> None:
        """Загружает данные из JSON-хранилища."""
        raw = self._storage.load_data()
        self._groups = {}
        for g_data in raw.get("groups", []):
            group = Group.from_dict(g_data)
            self._groups[group.name] = group

        self._students = {}
        max_id = 0
        for s_data in raw.get("students", []):
            student = Student.from_dict(s_data)
            self._students[student.id] = student
            if student.id > max_id:
                max_id = student.id
        self._next_id = max(int(raw.get("next_id", 1)), max_id + 1)

    def save(self) -> None:
        """Сохраняет текущее состояние реестра в JSON-хранилище."""
        payload = {
            "next_id": self._next_id,
            "groups": [g.to_dict() for g in self._groups.values()],
            "students": [s.to_dict() for s in self._students.values()],
        }
        self._storage.save_data(payload)

    def add_group(
        self,
        name: str,
        specialty: str,
        course: int,
        curator: str,
        max_students: int = 30,
    ) -> Group:
        """Создаёт новую учебную группу и сохраняет её."""
        clean_name = str(name).strip()
        if clean_name in self._groups:
            raise ValueError(f"Группа '{clean_name}' уже существует")
        group = Group(clean_name, specialty, course, curator, max_students)
        self._groups[group.name] = group
        self.save()
        return group

    def list_groups(self) -> list[Group]:
        """Возвращает список всех групп, отсортированный по названию."""
        return sorted(self._groups.values(), key=lambda g: g.name)

    def get_group(self, group_name: str) -> Group | None:
        return self._groups.get(group_name.strip())

    def count_in_group(self, group_name: str) -> int:
        return sum(1 for s in self._students.values() if s.group_name == group_name)

    def edit_group(self, group_name: str, **updates) -> Group:
        """Редактирует параметры существующей учебной группы."""
        group = self.get_group(group_name)
        if group is None:
            raise ValueError(f"Группа '{group_name}' не найдена")

        old_name = group.name
        allowed_fields = {"name", "specialty", "course", "curator", "max_students"}
        for field, value in updates.items():
            if field not in allowed_fields:
                raise ValueError(f"Поле '{field}' нельзя редактировать")
            if field == "name":
                new_name = str(value).strip()
                if new_name != old_name and new_name in self._groups:
                    raise ValueError(f"Группа '{new_name}' уже существует")
            if field == "max_students" and int(value) < self.count_in_group(old_name):
                raise ValueError(
                    f"Лимит не может быть меньше текущего числа студентов ({self.count_in_group(old_name)})"
                )
            setattr(group, field, value)

        if group.name != old_name:
            del self._groups[old_name]
            self._groups[group.name] = group

        # Синхронизируем название, курс и специальность у студентов этой группы
        for student in self._students.values():
            if student.group_name == old_name:
                student.group_name = group.name
                student.specialty = group.specialty
                student.course = group.course

        self.save()
        return group

    def delete_group(self, group_name: str) -> Group:
        """Удаляет пустую учебную группу."""
        clean_name = group_name.strip()
        group = self._groups.get(clean_name)
        if group is None:
            raise ValueError(f"Группа '{group_name}' не найдена")
        cnt = self.count_in_group(clean_name)
        if cnt > 0:
            raise ValueError(
                f"Нельзя удалить группу '{clean_name}': в ней числятся студенты ({cnt} чел.). "
                "Сначала переведите или удалите их."
            )
        del self._groups[clean_name]
        self.save()
        return group

    def add_student(
        self,
        full_name: str,
        birth_year: int,
        group_name: str,
        specialty: str | None = None,
        course: int | None = None,
        status: str = "активный",
        phone: str = "",
        email: str = "",
    ) -> Student:
        """Добавляет студента в указанную группу с проверкой лимита мест."""
        group = self.get_group(group_name)
        if group is None:
            raise ValueError(f"Группа '{group_name}' не найдена. Сначала создайте группу.")
        if self.count_in_group(group.name) >= group.max_students:
            raise ValueError(
                f"Группа '{group.name}' заполнена (лимит: {group.max_students})"
            )

        student = Student(
            person_id=self._next_id,
            full_name=full_name,
            birth_year=birth_year,
            group_name=group.name,
            specialty=specialty if specialty else group.specialty,
            course=course if course is not None else group.course,
            status=status,
            phone=phone,
            email=email,
        )
        self._students[student.id] = student
        self._next_id += 1
        self.save()
        return student

    def get_student(self, student_id: int) -> Student | None:
        return self._students.get(student_id)

    def edit_student(self, student_id: int, **updates) -> Student:
        """Редактирует указанные поля существующего студента."""
        student = self.get_student(student_id)
        if student is None:
            raise ValueError(f"Студент с ID {student_id} не найден")

        allowed_fields = {
            "full_name",
            "birth_year",
            "specialty",
            "course",
            "status",
            "phone",
            "email",
        }
        for field, value in updates.items():
            if field not in allowed_fields:
                raise ValueError(f"Поле '{field}' нельзя редактировать напрямую")
            setattr(student, field, value)

        self.save()
        return student

    def assign_to_group(self, student_id: int, target_group_name: str) -> Student:
        """Переводит студента в другую учебную группу."""
        student = self.get_student(student_id)
        if student is None:
            raise ValueError(f"Студент с ID {student_id} не найден")

        group = self.get_group(target_group_name)
        if group is None:
            raise ValueError(f"Группа '{target_group_name}' не найдена")

        if student.group_name == group.name:
            raise ValueError(f"Студент уже числится в группе '{group.name}'")

        if self.count_in_group(group.name) >= group.max_students:
            raise ValueError(
                f"Перевод невозможен: группа '{group.name}' заполнена"
            )

        student.group_name = group.name
        student.specialty = group.specialty
        student.course = group.course
        self.save()
        return student

    def delete_student(self, student_id: int) -> Student:
        """Удаляет студента по его идентификатору."""
        student = self._students.pop(student_id, None)
        if student is None:
            raise ValueError(f"Студент с ID {student_id} не найден")
        self.save()
        return student

    def list_students(self, sort_by: str = "id") -> list[Student]:
        """Возвращает список всех студентов с выбранной сортировкой."""
        students = list(self._students.values())
        if sort_by == "name":
            return sorted(students, key=lambda s: s.full_name.lower())
        if sort_by == "group":
            return sorted(students, key=lambda s: (s.group_name, s.full_name.lower()))
        if sort_by == "course":
            return sorted(students, key=lambda s: (s.course, s.full_name.lower()))
        return sorted(students, key=lambda s: s.id)

    def search_students(
        self,
        query: str = "",
        group_name: str = "",
        status: str = "",
        specialty: str = "",
    ) -> list[Student]:
        """Ищет и фильтрует студентов по ФИО/ID, группе, статусу и специальности."""
        q = query.strip().lower()
        g = group_name.strip().lower()
        st = status.strip().lower()
        sp = specialty.strip().lower()

        result = []
        for student in self.list_students(sort_by="name"):
            if q and q not in student.full_name.lower() and q != str(student.id):
                continue
            if g and student.group_name.lower() != g:
                continue
            if st and student.status.lower() != st:
                continue
            if sp and sp not in student.specialty.lower():
                continue
            result.append(student)
        return result

    def get_statistics(self) -> dict:
        """Формирует сводную статистику по студентам и группам."""
        by_status = {status: 0 for status in VALID_STATUSES}
        by_course = {1: 0, 2: 0, 3: 0, 4: 0}
        by_group = {name: 0 for name in sorted(self._groups.keys())}

        for student in self._students.values():
            by_status[student.status] = by_status.get(student.status, 0) + 1
            by_course[student.course] = by_course.get(student.course, 0) + 1
            by_group[student.group_name] = by_group.get(student.group_name, 0) + 1

        return {
            "total_students": len(self._students),
            "total_groups": len(self._groups),
            "by_status": by_status,
            "by_course": by_course,
            "by_group": by_group,
        }
