# SQLite repository layer for persisting Student records.

from __future__ import annotations

from contextlib import contextmanager
import sqlite3
import sys
from pathlib import Path
from typing import Iterator, List, Optional

from src.models import Student


def get_default_db_path() -> Path:
    # Return a writable database path for both script and PyInstaller builds
    if getattr(sys, "frozen", False):
        base_dir = Path(sys.executable).resolve().parent
    else:
        base_dir = Path(__file__).resolve().parent.parent
    return base_dir / "data" / "students.db"


class StudentRepository:
    # Handles all SQLite CRUD operations for students

    def __init__(self, db_path: Optional[Path | str] = None) -> None:
        self.db_path = Path(db_path) if db_path is not None else get_default_db_path()
        if str(self.db_path) != ":memory:":
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age_or_class TEXT NOT NULL,
                    session TEXT NOT NULL DEFAULT 'Buổi 1',
                    math REAL NOT NULL,
                    literature REAL NOT NULL,
                    english REAL NOT NULL
                )
                """
            )
            conn.commit()

    @staticmethod
    def _row_to_student(row: sqlite3.Row) -> Student:
        return Student(
            id=row["id"],
            name=row["name"],
            age_or_class=row["age_or_class"],
            session=row["session"],
            math=row["math"],
            literature=row["literature"],
            english=row["english"],
        )

    def add(self, student: Student) -> Student:
        # Insert a new student and return the saved instance with its ID
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO students (name, age_or_class, session, math, literature, english)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    student.name,
                    student.age_or_class,
                    student.session,
                    student.math,
                    student.literature,
                    student.english,
                ),
            )
            conn.commit()
            student.id = cursor.lastrowid
        return student

    def get_all(self, session: Optional[str] = None) -> List[Student]:
        # Fetch all students, optionally filtered by class session
        with self._connect() as conn:
            if session and session != "Tất cả":
                rows = conn.execute(
                    "SELECT * FROM students WHERE session = ? ORDER BY id ASC",
                    (session,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM students ORDER BY id ASC"
                ).fetchall()
        return [self._row_to_student(row) for row in rows]

    def get_by_id(self, student_id: int) -> Optional[Student]:
        # Fetch a single student by primary key ID
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM students WHERE id = ?",
                (student_id,),
            ).fetchone()
        return self._row_to_student(row) if row else None

    def update(self, student: Student) -> bool:
        # Update an existing student record. Returns True if a row was updated
        if student.id is None:
            raise ValueError("Không thể cập nhật học sinh chưa có ID.")
        with self._connect() as conn:
            cursor = conn.execute(
                """
                UPDATE students
                SET name = ?, age_or_class = ?, session = ?, math = ?, literature = ?, english = ?
                WHERE id = ?
                """,
                (
                    student.name,
                    student.age_or_class,
                    student.session,
                    student.math,
                    student.literature,
                    student.english,
                    student.id,
                ),
            )
            conn.commit()
            return cursor.rowcount > 0

    def delete(self, student_id: int) -> bool:
        # Delete a student by ID. Returns True if a row was deleted
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM students WHERE id = ?",
                (student_id,),
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_sessions(self) -> List[str]:
        # Return a sorted list of distinct class sessions stored in DB
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT DISTINCT session FROM students ORDER BY session ASC"
            ).fetchall()
        return [row["session"] for row in rows]
