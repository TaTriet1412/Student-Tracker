"""Unit tests covering models, SQLite CRUD, StudentManager, and API import."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.database import StudentRepository
from src.manager import StudentManager
from src.models import Student, calculate_average, classify_rank


class TestStudentModel(unittest.TestCase):
    def test_average_and_rank_boundaries(self) -> None:
        self.assertEqual(calculate_average(8.0, 8.0, 8.0), 8.0)
        self.assertEqual(classify_rank(8.0), "Giỏi")
        self.assertEqual(classify_rank(7.99), "Khá")
        self.assertEqual(classify_rank(6.5), "Khá")
        self.assertEqual(classify_rank(6.49), "Trung bình")
        self.assertEqual(classify_rank(5.0), "Trung bình")
        self.assertEqual(classify_rank(4.99), "Yếu")

    def test_student_validation(self) -> None:
        with self.assertRaises(ValueError):
            Student(name="   ", age_or_class="7A1", math=8, literature=8, english=8)
        with self.assertRaises(ValueError):
            Student(name="An", age_or_class="", math=8, literature=8, english=8)
        with self.assertRaises(ValueError):
            Student(name="An", age_or_class="7A1", math=11, literature=8, english=8)
        with self.assertRaises(ValueError):
            Student(name="An", age_or_class="7A1", math=-1, literature=8, english=8)


class TestStudentRepositoryAndManager(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_students.db"
        self.repo = StudentRepository(db_path=self.db_path)
        self.manager = StudentManager(repository=self.repo)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_crud_and_persistence(self) -> None:
        created = self.manager.add_student(
            name="Nguyễn Văn An",
            age_or_class="8A1",
            math=9.0,
            literature=8.0,
            english=8.5,
            session="Buổi 1",
        )
        self.assertIsNotNone(created.id)
        self.assertEqual(created.average, 8.5)
        self.assertEqual(created.rank, "Giỏi")

        # Re-open repository on the same DB file to confirm persistence
        reopened_manager = StudentManager(
            repository=StudentRepository(db_path=self.db_path)
        )
        all_students = reopened_manager.list_students()
        self.assertEqual(len(all_students), 1)
        self.assertEqual(all_students[0].name, "Nguyễn Văn An")

        # Update
        updated = reopened_manager.update_student(
            student_id=created.id,
            name="Nguyễn Văn An",
            age_or_class="8A2",
            math=6.0,
            literature=6.0,
            english=6.0,
            session="Buổi 2",
        )
        self.assertTrue(updated)
        refreshed = reopened_manager.get_student(created.id)
        self.assertIsNotNone(refreshed)
        self.assertEqual(refreshed.rank, "Trung bình")
        self.assertEqual(refreshed.session, "Buổi 2")

        # Delete
        self.assertTrue(reopened_manager.delete_student(created.id))
        self.assertEqual(len(reopened_manager.list_students()), 0)

    def test_search_and_statistics(self) -> None:
        self.manager.add_student("Trần Minh Khôi", "7A1", 9.0, 8.5, 8.0, "Buổi 1")
        self.manager.add_student("Lê Bảo Ngọc", "7A1", 7.0, 7.0, 6.5, "Buổi 1")
        self.manager.add_student("Phạm Gia Huy", "7A2", 4.0, 4.5, 5.0, "Buổi 2")

        found = self.manager.search_by_name("ngọc")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].name, "Lê Bảo Ngọc")

        not_found = self.manager.search_by_name("Không tồn tại")
        self.assertEqual(len(not_found), 0)

        session1 = self.manager.list_students(session="Buổi 1")
        self.assertEqual(len(session1), 2)

        stats = self.manager.get_statistics()
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["gioi"], 1)
        self.assertEqual(stats["kha"], 1)
        self.assertEqual(stats["yeu"], 1)

    def test_import_from_api_with_mock_fetcher(self) -> None:
        def fake_fetcher(limit: int = 5, session: str = "Buổi API") -> list[Student]:
            return [
                Student("Mock Student 1", "6A1", 8.0, 8.5, 9.0, session=session),
                Student("Mock Student 2", "7A2", 6.5, 7.0, 6.5, session=session),
            ][:limit]

        imported = self.manager.import_from_api(
            limit=2, session="Buổi API", fetcher=fake_fetcher
        )
        self.assertEqual(len(imported), 2)
        self.assertEqual(len(self.manager.list_students(session="Buổi API")), 2)


if __name__ == "__main__":
    unittest.main()

