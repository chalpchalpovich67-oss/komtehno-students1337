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

VALID_ATTENDANCE_STATUSES = (
    "присутствовал",
    "отсутствовал",
    "опоздал",
    "уважительная",
)

VALID_GRADE_TYPES = (
    "текущая",
    "лабораторная",
    "контрольная",
    "модуль",
    "экзамен",
)

VALID_MODULES = (1, 2)
MAX_GRADES_PER_MODULE = 10

DEFAULT_SUBJECTS = (
    ("Архитектура ЭВМ и вычислительных систем", "Тилекметов Жанболот Максатович"),
    ("Основы алгоритмизации и программирования", "Кытайбеков Медер"),
    ("Операционные системы и среды", "Цариков Илья Владимирович"),
    ("Web-программирование", "Сартов Ахмед Исмазович"),
    ("Основы ИИ", "Маликов Адилет Русланович"),
    ("Профессиональная математика", "Каденова Рахима Жекшенбаевна"),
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




class Subject:
    """Класс, описывающий учебный предмет и закреплённого преподавателя."""

    def __init__(self, name: str, teacher: str):
        self.name = name
        self.teacher = teacher

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        cleaned = " ".join(str(value).strip().split())
        if len(cleaned) < 2:
            raise ValueError("Название предмета должно содержать не менее 2 символов")
        self._name = cleaned

    @property
    def teacher(self) -> str:
        return self._teacher

    @teacher.setter
    def teacher(self, value: str) -> None:
        cleaned = " ".join(str(value).strip().split())
        if len(cleaned) < 3:
            raise ValueError("ФИО преподавателя должно содержать не менее 3 символов")
        self._teacher = cleaned

    def get_info(self) -> str:
        return f"{self.name} — {self.teacher}"

    def to_dict(self) -> dict:
        return {"name": self.name, "teacher": self.teacher}

    @classmethod
    def from_dict(cls, data: dict) -> "Subject":
        return cls(name=data["name"], teacher=data["teacher"])


class AttendanceRecord:
    """Запись о посещаемости студента по предмету на конкретную дату."""

    def __init__(self, student_id: int, subject_name: str, date: str, status: str):
        if not isinstance(student_id, int) or student_id <= 0:
            raise ValueError("ID студента должен быть положительным целым числом")
        self.student_id = student_id
        clean_subject = " ".join(str(subject_name).strip().split())
        if not clean_subject:
            raise ValueError("Название предмета не может быть пустым")
        self.subject_name = clean_subject

        clean_date = str(date).strip()
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", clean_date):
            raise ValueError("Дата должна быть в формате ГГГГ-ММ-ДД")
        self.date = clean_date
        self.status = status

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        cleaned = str(value).strip().lower()
        if cleaned not in VALID_ATTENDANCE_STATUSES:
            allowed = ", ".join(VALID_ATTENDANCE_STATUSES)
            raise ValueError(f"Недопустимый статус посещаемости. Допустимые значения: {allowed}")
        self._status = cleaned

    def to_dict(self) -> dict:
        return {
            "student_id": self.student_id,
            "subject_name": self.subject_name,
            "date": self.date,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "AttendanceRecord":
        return cls(
            student_id=int(data["student_id"]),
            subject_name=data["subject_name"],
            date=data["date"],
            status=data["status"],
        )




class GradeRecord:
    """Запись об оценке студента по предмету."""

    def __init__(
        self,
        grade_id: int,
        student_id: int,
        subject_name: str,
        date: str,
        grade: int,
        grade_type: str = "текущая",
        comment: str = "",
        module: int = 1,
    ):
        if not isinstance(grade_id, int) or grade_id <= 0:
            raise ValueError("ID оценки должен быть положительным целым числом")
        if not isinstance(student_id, int) or student_id <= 0:
            raise ValueError("ID студента должен быть положительным целым числом")
        self.id = grade_id
        self.student_id = student_id
        clean_subject = " ".join(str(subject_name).strip().split())
        if not clean_subject:
            raise ValueError("Название предмета не может быть пустым")
        self.subject_name = clean_subject

        clean_date = str(date).strip()
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", clean_date):
            raise ValueError("Дата должна быть в формате ГГГГ-ММ-ДД")
        self.date = clean_date
        self.grade = grade
        self.grade_type = grade_type
        self.comment = str(comment).strip()
        self.module = module

    @property
    def grade(self) -> int:
        return self._grade

    @grade.setter
    def grade(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or not (2 <= value <= 5):
            raise ValueError("Оценка должна быть целым числом от 2 до 5")
        self._grade = value

    @property
    def grade_type(self) -> str:
        return self._grade_type

    @grade_type.setter
    def grade_type(self, value: str) -> None:
        cleaned = str(value).strip().lower()
        if cleaned not in VALID_GRADE_TYPES:
            allowed = ", ".join(VALID_GRADE_TYPES)
            raise ValueError(f"Недопустимый тип оценки. Допустимые значения: {allowed}")
        self._grade_type = cleaned

    @property
    def module(self) -> int:
        return self._module

    @module.setter
    def module(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value not in VALID_MODULES:
            raise ValueError("Модуль должен быть 1 или 2")
        self._module = value

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "student_id": self.student_id,
            "subject_name": self.subject_name,
            "date": self.date,
            "grade": self.grade,
            "grade_type": self.grade_type,
            "comment": self.comment,
            "module": self.module,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "GradeRecord":
        return cls(
            grade_id=int(data["id"]),
            student_id=int(data["student_id"]),
            subject_name=data["subject_name"],
            date=data["date"],
            grade=int(data["grade"]),
            grade_type=data.get("grade_type", "текущая"),
            comment=data.get("comment", ""),
            module=int(data.get("module", 1)),
        )


class StudentRegistry:
    """Менеджер учёта студентов и учебных групп колледжа."""

    def __init__(self, storage):
        self._storage = storage
        self._groups: dict[str, Group] = {}
        self._students: dict[int, Student] = {}
        self._subjects: dict[str, Subject] = {}
        self._attendance: dict[tuple[int, str, str], AttendanceRecord] = {}
        self._grades: dict[int, GradeRecord] = {}
        self._next_grade_id: int = 1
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

        self._subjects = {}
        raw_subjects = raw.get("subjects", [])
        if raw_subjects:
            for subj_data in raw_subjects:
                subj = Subject.from_dict(subj_data)
                self._subjects[subj.name] = subj
        else:
            for name, teacher in DEFAULT_SUBJECTS:
                self._subjects[name] = Subject(name, teacher)

        self._attendance = {}
        for att_data in raw.get("attendance", []):
            rec = AttendanceRecord.from_dict(att_data)
            self._attendance[(rec.student_id, rec.subject_name, rec.date)] = rec

        self._grades = {}
        max_gid = 0
        for g_data in raw.get("grades", []):
            grec = GradeRecord.from_dict(g_data)
            self._grades[grec.id] = grec
            if grec.id > max_gid:
                max_gid = grec.id
        self._next_grade_id = max_gid + 1

    def save(self) -> None:
        """Сохраняет текущее состояние реестра в JSON-хранилище."""
        payload = {
            "next_id": self._next_id,
            "groups": [g.to_dict() for g in self._groups.values()],
            "students": [s.to_dict() for s in self._students.values()],
            "subjects": [sub.to_dict() for sub in self._subjects.values()],
            "attendance": [rec.to_dict() for rec in self._attendance.values()],
            "grades": [gr.to_dict() for gr in self._grades.values()],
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
        self._attendance = {
            k: v for k, v in self._attendance.items() if k[0] != student_id
        }
        self._grades = {
            gid: gr for gid, gr in self._grades.items() if gr.student_id != student_id
        }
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

    def list_subjects(self) -> list[Subject]:
        """Возвращает список учебных предметов с преподавателями."""
        return list(self._subjects.values())

    def get_subject(self, name: str) -> Subject | None:
        return self._subjects.get(name.strip())

    def set_attendance(
        self, student_id: int, subject_name: str, date: str, status: str
    ) -> AttendanceRecord:
        """Выставляет или обновляет отметку посещаемости студента."""
        if student_id not in self._students:
            raise ValueError(f"Студент с ID {student_id} не найден")
        clean_subj = subject_name.strip()
        if clean_subj not in self._subjects:
            raise ValueError(f"Предмет '{clean_subj}' не найден")
        record = AttendanceRecord(student_id, clean_subj, date, status)
        self._attendance[(record.student_id, record.subject_name, record.date)] = record
        self.save()
        return record

    def set_attendance_bulk(
        self, subject_name: str, date: str, records: list[dict]
    ) -> int:
        """Массово сохраняет отметки посещаемости для группы."""
        clean_subj = subject_name.strip()
        if clean_subj not in self._subjects:
            raise ValueError(f"Предмет '{clean_subj}' не найден")
        saved = 0
        for item in records:
            sid = int(item["student_id"])
            if sid not in self._students:
                raise ValueError(f"Студент с ID {sid} не найден")
            rec = AttendanceRecord(sid, clean_subj, date, item["status"])
            self._attendance[(rec.student_id, rec.subject_name, rec.date)] = rec
            saved += 1
        self.save()
        return saved

    def get_attendance_sheet(
        self, group_name: str = "", subject_name: str = "", date: str = ""
    ) -> list[dict]:
        """Формирует ведомость посещаемости с процентом присутствия."""
        students = self.search_students(group_name=group_name) if group_name else self.list_students(sort_by="name")
        clean_subj = subject_name.strip()
        clean_date = date.strip()
        rows = []
        for s in students:
            current_rec = self._attendance.get((s.id, clean_subj, clean_date))
            subj_records = [
                r for r in self._attendance.values()
                if r.student_id == s.id and (not clean_subj or r.subject_name == clean_subj)
            ]
            total = len(subj_records)
            present_like = sum(
                1 for r in subj_records if r.status in ("присутствовал", "опоздал")
            )
            rate = round((present_like / total) * 100) if total > 0 else 100
            rows.append({
                "student_id": s.id,
                "full_name": s.full_name,
                "group_name": s.group_name,
                "student_status": s.status,
                "status": current_rec.status if current_rec else "",
                "total_classes": total,
                "present_count": present_like,
                "attendance_rate": rate,
            })
        return rows

    def add_grade(
        self,
        student_id: int,
        subject_name: str,
        date: str,
        grade: int,
        grade_type: str = "текущая",
        comment: str = "",
        module: int = 1,
    ) -> GradeRecord:
        """Добавляет оценку студенту по указанному предмету и модулю (1 или 2)."""
        if student_id not in self._students:
            raise ValueError(f"Студент с ID {student_id} не найден")
        clean_subj = subject_name.strip()
        if clean_subj not in self._subjects:
            raise ValueError(f"Предмет '{clean_subj}' не найден")
        existing_count = sum(
            1
            for g in self._grades.values()
            if g.student_id == student_id
            and g.subject_name == clean_subj
            and g.module == module
        )
        if existing_count >= MAX_GRADES_PER_MODULE:
            raise ValueError(
                f"Достигнут лимит оценок за Модуль {module} "
                f"(максимум {MAX_GRADES_PER_MODULE} на студента по предмету). "
                "Удалите старую оценку, чтобы поставить новую."
            )
        rec = GradeRecord(
            grade_id=self._next_grade_id,
            student_id=student_id,
            subject_name=clean_subj,
            date=date,
            grade=grade,
            grade_type=grade_type,
            comment=comment,
            module=module,
        )
        self._grades[rec.id] = rec
        self._next_grade_id += 1
        self.save()
        return rec

    def edit_grade(self, grade_id: int, **updates) -> GradeRecord:
        """Редактирует существующую оценку (балл, тип, дату, модуль, комментарий)."""
        rec = self._grades.get(grade_id)
        if rec is None:
            raise ValueError(f"Оценка с ID {grade_id} не найдена")
        allowed = {"grade", "grade_type", "date", "comment", "module"}
        if "module" in updates and int(updates["module"]) != rec.module:
            target_mod = int(updates["module"])
            cnt = sum(
                1 for g in self._grades.values()
                if g.student_id == rec.student_id
                and g.subject_name == rec.subject_name
                and g.module == target_mod
            )
            if cnt >= MAX_GRADES_PER_MODULE:
                raise ValueError(
                    f"В Модуле {target_mod} уже достигнут лимит ({MAX_GRADES_PER_MODULE} оценок)."
                )
        for field, value in updates.items():
            if field not in allowed:
                raise ValueError(f"Поле '{field}' нельзя редактировать")
            if field == "date":
                clean_date = str(value).strip()
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", clean_date):
                    raise ValueError("Дата должна быть в формате ГГГГ-ММ-ДД")
                rec.date = clean_date
            elif field == "comment":
                rec.comment = str(value).strip()
            else:
                setattr(rec, field, value)
        self.save()
        return rec

    def delete_grade(self, grade_id: int) -> GradeRecord:
        """Удаляет оценку по её идентификатору."""
        rec = self._grades.pop(grade_id, None)
        if rec is None:
            raise ValueError(f"Оценка с ID {grade_id} не найдена")
        self.save()
        return rec

    def get_grades_sheet(
        self,
        group_name: str = "",
        subject_name: str = "",
        module: int | None = None,
    ) -> list[dict]:
        """Формирует ведомость оценок по группе, предмету и модулю (1, 2 или None — итог)."""
        students = (
            self.search_students(group_name=group_name)
            if group_name
            else self.list_students(sort_by="name")
        )
        clean_subj = subject_name.strip()
        rows = []
        for s in students:
            all_subj_grades = [
                g for g in self._grades.values()
                if g.student_id == s.id and (not clean_subj or g.subject_name == clean_subj)
            ]
            all_subj_grades.sort(key=lambda g: (g.date, g.id))

            m1_list = [g for g in all_subj_grades if g.module == 1]
            m2_list = [g for g in all_subj_grades if g.module == 2]
            m1_avg = round(sum(g.grade for g in m1_list) / len(m1_list), 2) if m1_list else None
            m2_avg = round(sum(g.grade for g in m2_list) / len(m2_list), 2) if m2_list else None

            if m1_avg is not None and m2_avg is not None:
                final_avg = round((m1_avg + m2_avg) / 2, 2)
            elif m1_avg is not None:
                final_avg = m1_avg
            elif m2_avg is not None:
                final_avg = m2_avg
            else:
                final_avg = None

            if module == 1:
                selected = m1_list
                avg = m1_avg
            elif module == 2:
                selected = m2_list
                avg = m2_avg
            else:
                selected = all_subj_grades
                avg = final_avg

            rows.append({
                "student_id": s.id,
                "full_name": s.full_name,
                "group_name": s.group_name,
                "grades": [g.to_dict() for g in selected],
                "average": avg,
                "count": len(selected),
                "max_per_module": MAX_GRADES_PER_MODULE,
                "module_1_avg": m1_avg,
                "module_2_avg": m2_avg,
                "final_avg": final_avg,
                "final_grade": int(round(final_avg)) if final_avg is not None else None,
            })
        return rows
