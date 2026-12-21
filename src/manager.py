# Business logic layer (StudentManager) coordinating repository and services

from __future__ import annotations

from typing import Callable, Dict, List, Optional

from src.api_service import fetch_sample_students_from_api
from src.database import StudentRepository
from src.models import Student


class StudentManager:
    # Provides high-level operations for managing students

    def __init__(self, repository: Optional[StudentRepository] = None) -> None:
        self.repository = repository or StudentRepository()

    def add_student(
        self,
        name: str,
        age_or_class: str,
        math: float,
        literature: float,
        english: float,
        session: str = "Buổi 1",
    ) -> Student:
        # Validate and persist a new student
        student = Student(
            name=name,
            age_or_class=age_or_class,
            session=session,
            math=math,
            literature=literature,
            english=english,
        )
        return self.repository.add(student)

    def list_students(self, session: Optional[str] = None) -> List[Student]:
        # Return all students, optionally filtered by session
        return self.repository.get_all(session=session)

    def get_student(self, student_id: int) -> Optional[Student]:
        # Return a student by ID
        return self.repository.get_by_id(student_id)

    def search_by_name(
        self, keyword: str, session: Optional[str] = None
    ) -> List[Student]:
        # Search students whose name contains the keyword (case-insensitive)
        query = keyword.strip().lower()
        students = self.list_students(session=session)
        if not query:
            return students

        matched: List[Student] = []
        for student in students:
            if query in student.name.lower():
                matched.append(student)
        return matched

    def update_student(
        self,
        student_id: int,
        name: str,
        age_or_class: str,
        math: float,
        literature: float,
        english: float,
        session: str = "Buổi 1",
    ) -> bool:
        # Validate and update an existing student
        student = Student(
            id=student_id,
            name=name,
            age_or_class=age_or_class,
            session=session,
            math=math,
            literature=literature,
            english=english,
        )
        return self.repository.update(student)

    def delete_student(self, student_id: int) -> bool:
        # Delete a student by ID
        return self.repository.delete(student_id)

    def get_sessions(self) -> List[str]:
        # Return all unique class sessions
        return self.repository.get_sessions()

    def get_statistics(self, students: Optional[List[Student]] = None) -> Dict[str, float | int]:
        # Compute summary statistics (count, rank distribution, class average)
        records = students if students is not None else self.list_students()
        counts = {"Giỏi": 0, "Khá": 0, "Trung bình": 0, "Yếu": 0}
        total_avg = 0.0

        for student in records:
            counts[student.rank] += 1
            total_avg += student.average

        total = len(records)
        class_avg = round(total_avg / total, 2) if total > 0 else 0.0
        return {
            "total": total,
            "gioi": counts["Giỏi"],
            "kha": counts["Khá"],
            "trung_binh": counts["Trung bình"],
            "yeu": counts["Yếu"],
            "class_average": class_avg,
        }

    def import_from_api(
        self,
        limit: int = 5,
        session: str = "Buổi API",
        fetcher: Callable[..., List[Student]] = fetch_sample_students_from_api,
    ) -> List[Student]:
        # Fetch sample students from API and save them into SQLite
        fetched = fetcher(limit=limit, session=session)
        saved: List[Student] = []
        for student in fetched:
            saved.append(self.repository.add(student))
        return saved

