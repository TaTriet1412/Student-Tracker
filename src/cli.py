# CLI for Student Tracker.

from __future__ import annotations

from typing import List, Optional

from src.manager import StudentManager
from src.models import Student


def prompt_non_empty(message: str, default: Optional[str] = None) -> str:
    # Prompt the user until a non-empty string is entered
    while True:
        suffix = f" [{default}]" if default is not None else ""
        value = input(f"{message}{suffix}: ").strip()
        if not value and default is not None:
            return default
        if value:
            return value
        print("  -> Giá trị không được để trống. Vui lòng nhập lại.")


def prompt_score(subject: str, default: Optional[float] = None) -> float:
    # Prompt the user for a valid score between 0 and 10
    while True:
        suffix = f" [{default}]" if default is not None else ""
        raw = input(f"  Điểm {subject} (0-10){suffix}: ").strip()
        if not raw and default is not None:
            return default
        try:
            score = float(raw)
            if 0.0 <= score <= 10.0:
                return round(score, 2)
            print("  -> Điểm phải nằm trong khoảng từ 0 đến 10.")
        except ValueError:
            print("  -> Vui lòng nhập một số hợp lệ.")


def prompt_positive_int(message: str) -> int:
    # Prompt the user for a positive integer
    while True:
        raw = input(f"{message}: ").strip()
        try:
            value = int(raw)
            if value > 0:
                return value
            print("  -> Vui lòng nhập số nguyên lớn hơn 0.")
        except ValueError:
            print("  -> Vui lòng nhập một số nguyên hợp lệ.")


def display_students(students: List[Student], title: str = "DANH SÁCH HỌC SINH") -> None:
    # Print a formatted table of students
    print(f"\n=== {title} ===")
    if not students:
        print("Danh sách hiện đang trống.")
        return

    header = (
        f"{'ID':<4} | {'Họ và tên':<24} | {'Tuổi/Lớp':<10} | {'Buổi học':<12} | "
        f"{'Toán':>5} | {'Văn':>5} | {'Anh':>5} | {'ĐTB':>5} | {'Xếp loại':<10}"
    )
    print("-" * len(header))
    print(header)
    print("-" * len(header))

    for student in students:
        print(
            f"{str(student.id or ''):<4} | {student.name:<24} | {student.age_or_class:<10} | "
            f"{student.session:<12} | {student.math:>5.2f} | {student.literature:>5.2f} | "
            f"{student.english:>5.2f} | {student.average:>5.2f} | {student.rank:<10}"
        )
    print("-" * len(header))


def add_students_batch(manager: StudentManager) -> None:
    # Prompt for N students and add them using a for loop
    count = prompt_positive_int("Nhập số lượng học sinh N cần thêm")
    default_session = prompt_non_empty("Nhập tên buổi học", default="Buổi 1")

    added_students: List[Student] = []
    for index in range(1, count + 1):
        print(f"\n--- Nhập thông tin học sinh thứ {index}/{count} ---")
        name = prompt_non_empty("  Họ và tên")
        age_or_class = prompt_non_empty("  Tuổi hoặc Lớp")
        math = prompt_score("Toán")
        literature = prompt_score("Văn")
        english = prompt_score("Anh")

        student = manager.add_student(
            name=name,
            age_or_class=age_or_class,
            math=math,
            literature=literature,
            english=english,
            session=default_session,
        )
        added_students.append(student)
        print(
            f"  => Đã lưu: {student.name} | ĐTB: {student.average:.2f} | Xếp loại: {student.rank}"
        )

    display_students(added_students, title="HỌC SINH VỪA THÊM")


def search_students_by_name(manager: StudentManager) -> None:
    # Search students by name using an explicit flag variable
    keyword = prompt_non_empty("Nhập tên học sinh cần tìm").lower()
    all_students = manager.list_students()

    found = False  # Biến cờ đánh dấu đã tìm thấy học sinh hay chưa
    matched: List[Student] = []

    for student in all_students:
        if keyword in student.name.lower():
            matched.append(student)
            found = True

    if found:
        display_students(matched, title=f"KẾT QUẢ TÌM KIẾM: '{keyword}'")
    else:
        print("Không tìm thấy")


def update_student_cli(manager: StudentManager) -> None:
    # Update an existing student selected by ID
    students = manager.list_students()
    if not students:
        print("Chưa có học sinh nào để sửa.")
        return

    display_students(students)
    student_id = prompt_positive_int("Nhập ID học sinh cần sửa")
    existing = manager.get_student(student_id)
    if existing is None:
        print(f"Không tìm thấy học sinh có ID = {student_id}.")
        return

    print("\nNhấn Enter để giữ nguyên giá trị hiện tại:")
    name = prompt_non_empty("  Họ và tên", default=existing.name)
    age_or_class = prompt_non_empty("  Tuổi hoặc Lớp", default=existing.age_or_class)
    session = prompt_non_empty("  Buổi học", default=existing.session)
    math = prompt_score("Toán", default=existing.math)
    literature = prompt_score("Văn", default=existing.literature)
    english = prompt_score("Anh", default=existing.english)

    updated = manager.update_student(
        student_id=student_id,
        name=name,
        age_or_class=age_or_class,
        math=math,
        literature=literature,
        english=english,
        session=session,
    )
    if updated:
        print("=> Cập nhật thông tin học sinh thành công!")
    else:
        print("=> Không thể cập nhật học sinh.")


def delete_student_cli(manager: StudentManager) -> None:
    # Delete a student by ID
    students = manager.list_students()
    if not students:
        print("Chưa có học sinh nào để xóa.")
        return

    display_students(students)
    student_id = prompt_positive_int("Nhập ID học sinh cần xóa")
    confirm = input(f"Bạn chắc chắn muốn xóa học sinh ID {student_id}? (y/n): ").strip().lower()
    if confirm != "y":
        print("Đã hủy thao tác xóa.")
        return

    if manager.delete_student(student_id):
        print("=> Đã xóa học sinh thành công!")
    else:
        print(f"Không tìm thấy học sinh có ID = {student_id}.")


def import_from_api_cli(manager: StudentManager) -> None:
    # Import sample students from the external REST API
    count = prompt_positive_int("Nhập số lượng học sinh mẫu muốn tải từ API (1-10)")
    count = min(count, 10)
    session = prompt_non_empty("Lưu vào buổi học", default="Buổi API")
    print("Đang tải dữ liệu từ API...")
    try:
        imported = manager.import_from_api(limit=count, session=session)
        display_students(imported, title=f"ĐÃ NHẬP {len(imported)} HỌC SINH TỪ API")
    except RuntimeError as exc:
        print(f"Lỗi: {exc}")


def show_statistics_cli(manager: StudentManager) -> None:
    # Display summary statistics for all students
    stats = manager.get_statistics()
    print("\n=== THỐNG KÊ TỔNG HỢP ===")
    print(f"Tổng số học sinh : {stats['total']}")
    print(f"Điểm TB cả lớp   : {stats['class_average']:.2f}")
    print(f"Giỏi             : {stats['gioi']}")
    print(f"Khá              : {stats['kha']}")
    print(f"Trung bình       : {stats['trung_binh']}")
    print(f"Yếu              : {stats['yeu']}")


def print_menu() -> None:
    # Print the main CLI menu
    print("\n========================================")
    print("   STUDENT TRACKER - QUẢN LÝ HỌC SINH   ")
    print("========================================")
    print("1. Thêm danh sách học sinh (nhập N học sinh)")
    print("2. Hiển thị danh sách học sinh")
    print("3. Tìm kiếm học sinh theo tên")
    print("4. Sửa thông tin học sinh")
    print("5. Xóa học sinh")
    print("6. Nhập dữ liệu học sinh mẫu từ API")
    print("7. Xem thống kê xếp loại")
    print("0. Thoát")
    print("========================================")


def run_cli(manager: Optional[StudentManager] = None) -> None:
    # Run the interactive menu loop
    service = manager or StudentManager()

    while True:
        print_menu()
        choice = input("Chọn chức năng (0-7): ").strip()

        if choice == "1":
            add_students_batch(service)
        elif choice == "2":
            sessions = service.get_sessions()
            if sessions:
                print("Các buổi học hiện có:", ", ".join(sessions))
                filter_session = input("Nhập tên buổi học để lọc (Enter để xem tất cả): ").strip()
                students = service.list_students(session=filter_session or None)
            else:
                students = service.list_students()
            display_students(students)
        elif choice == "3":
            search_students_by_name(service)
        elif choice == "4":
            update_student_cli(service)
        elif choice == "5":
            delete_student_cli(service)
        elif choice == "6":
            import_from_api_cli(service)
        elif choice == "7":
            show_statistics_cli(service)
        elif choice == "0":
            print("Tạm biệt! Hẹn gặp lại.")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn từ 0 đến 7.")

