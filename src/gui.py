# Tkinter graphical user interface (GUI) for Student Tracker.

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

from src.manager import StudentManager


class StudentTrackerApp:
    # Main Tkinter desktop application for Student Tracker

    def __init__(self, root: tk.Tk, manager: Optional[StudentManager] = None) -> None:
        self.root = root
        self.manager = manager or StudentManager()
        self.selected_student_id: Optional[int] = None

        self.root.title("Student Tracker – Quản lý học sinh & xếp loại")
        self.root.geometry("1120x640")
        self.root.minsize(960, 560)

        self._configure_styles()
        self._build_layout()
        self._refresh_table()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        available = style.theme_names()
        if "clam" in available:
            style.theme_use("clam")

        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"), foreground="#1F2937")
        style.configure("Subtitle.TLabel", font=("Segoe UI", 9), foreground="#4B5563")
        style.configure("Stats.TLabel", font=("Segoe UI", 10, "bold"), foreground="#1D4ED8")
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    def _build_layout(self) -> None:
        # Header
        header = ttk.Frame(self.root, padding=(16, 12, 16, 8))
        header.pack(fill=tk.X)

        ttk.Label(
            header,
            text="Student Tracker – Quản lý học sinh & xếp loại",
            style="Title.TLabel",
        ).pack(side=tk.LEFT)

        self.stats_var = tk.StringVar(value="Tổng: 0 HS")
        ttk.Label(header, textvariable=self.stats_var, style="Stats.TLabel").pack(
            side=tk.RIGHT
        )

        # Main split container
        content = ttk.Frame(self.root, padding=(16, 4, 16, 8))
        content.pack(fill=tk.BOTH, expand=True)

        # Left panel: Student form
        form_frame = ttk.LabelFrame(content, text="Thông tin học sinh", padding=12)
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12))

        self.name_var = tk.StringVar()
        self.age_class_var = tk.StringVar()
        self.session_var = tk.StringVar(value="Buổi 1")
        self.math_var = tk.StringVar()
        self.literature_var = tk.StringVar()
        self.english_var = tk.StringVar()

        fields = [
            ("Họ và tên:", self.name_var),
            ("Tuổi / Lớp:", self.age_class_var),
            ("Buổi học:", self.session_var),
            ("Điểm Toán (0-10):", self.math_var),
            ("Điểm Văn (0-10):", self.literature_var),
            ("Điểm Anh (0-10):", self.english_var),
        ]

        for row_idx, (label_text, var) in enumerate(fields):
            ttk.Label(form_frame, text=label_text).grid(
                row=row_idx, column=0, sticky=tk.W, pady=5
            )
            entry = ttk.Entry(form_frame, textvariable=var, width=26)
            entry.grid(row=row_idx, column=1, sticky=tk.EW, padx=(8, 0), pady=5)

        btn_grid = ttk.Frame(form_frame, padding=(0, 12, 0, 0))
        btn_grid.grid(row=len(fields), column=0, columnspan=2, sticky=tk.EW)
        btn_grid.columnconfigure(0, weight=1)
        btn_grid.columnconfigure(1, weight=1)

        ttk.Button(btn_grid, text="Thêm mới", command=self._on_add).grid(
            row=0, column=0, sticky=tk.EW, padx=(0, 4), pady=4
        )
        ttk.Button(btn_grid, text="Cập nhật", command=self._on_update).grid(
            row=0, column=1, sticky=tk.EW, padx=(4, 0), pady=4
        )
        ttk.Button(btn_grid, text="Xóa học sinh", command=self._on_delete).grid(
            row=1, column=0, sticky=tk.EW, padx=(0, 4), pady=4
        )
        ttk.Button(btn_grid, text="Làm mới form", command=self._clear_form).grid(
            row=1, column=1, sticky=tk.EW, padx=(4, 0), pady=4
        )

        ttk.Separator(form_frame, orient=tk.HORIZONTAL).grid(
            row=len(fields) + 1, column=0, columnspan=2, sticky=tk.EW, pady=12
        )

        ttk.Label(
            form_frame,
            text="Tích hợp API (Đa luồng – không đơ UI):",
            style="Subtitle.TLabel",
        ).grid(row=len(fields) + 2, column=0, columnspan=2, sticky=tk.W, pady=(0, 6))

        self.api_btn = ttk.Button(
            form_frame,
            text="Nhập 5 học sinh mẫu từ API",
            command=self._on_import_api,
        )
        self.api_btn.grid(row=len(fields) + 3, column=0, columnspan=2, sticky=tk.EW)

        # Right panel: Search + Treeview
        right_frame = ttk.Frame(content)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        toolbar = ttk.Frame(right_frame, padding=(0, 0, 0, 8))
        toolbar.pack(fill=tk.X)

        ttk.Label(toolbar, text="Tìm theo tên:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=26)
        search_entry.pack(side=tk.LEFT, padx=(6, 6))
        search_entry.bind("<KeyRelease>", lambda _event: self._refresh_table())

        ttk.Button(toolbar, text="Tìm", command=self._on_search_button).pack(
            side=tk.LEFT, padx=(0, 12)
        )

        ttk.Label(toolbar, text="Buổi học:").pack(side=tk.LEFT)
        self.session_filter_var = tk.StringVar(value="Tất cả")
        self.session_combo = ttk.Combobox(
            toolbar,
            textvariable=self.session_filter_var,
            state="readonly",
            width=16,
        )
        self.session_combo.pack(side=tk.LEFT, padx=(6, 6))
        self.session_combo.bind(
            "<<ComboboxSelected>>", lambda _event: self._refresh_table()
        )

        ttk.Button(toolbar, text="Đặt lại lọc", command=self._reset_filters).pack(
            side=tk.LEFT
        )

        # Treeview table
        table_container = ttk.Frame(right_frame)
        table_container.pack(fill=tk.BOTH, expand=True)

        columns = (
            "id",
            "name",
            "age_or_class",
            "session",
            "math",
            "literature",
            "english",
            "average",
            "rank",
        )
        self.tree = ttk.Treeview(
            table_container, columns=columns, show="headings", selectmode="browse"
        )

        headings = [
            ("id", "ID", 45, tk.CENTER),
            ("name", "Họ và tên", 180, tk.W),
            ("age_or_class", "Tuổi/Lớp", 80, tk.CENTER),
            ("session", "Buổi học", 95, tk.CENTER),
            ("math", "Toán", 60, tk.CENTER),
            ("literature", "Văn", 60, tk.CENTER),
            ("english", "Anh", 60, tk.CENTER),
            ("average", "ĐTB", 65, tk.CENTER),
            ("rank", "Xếp loại", 95, tk.CENTER),
        ]
        for col, text, width, anchor in headings:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor=anchor)

        y_scroll = ttk.Scrollbar(
            table_container, orient=tk.VERTICAL, command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=y_scroll.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        # Status bar
        self.status_var = tk.StringVar(value="Sẵn sàng.")
        status_bar = ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            padding=(10, 4),
        )
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def _parse_form_inputs(self) -> tuple[str, str, str, float, float, float]:
        name = self.name_var.get().strip()
        age_or_class = self.age_class_var.get().strip()
        session = self.session_var.get().strip() or "Buổi 1"

        try:
            math = float(self.math_var.get().strip())
            literature = float(self.literature_var.get().strip())
            english = float(self.english_var.get().strip())
        except ValueError as exc:
            raise ValueError("Điểm Toán, Văn, Anh phải là số hợp lệ (0 - 10).") from exc

        return name, age_or_class, session, math, literature, english

    def _on_add(self) -> None:
        try:
            name, age_or_class, session, math, literature, english = self._parse_form_inputs()
            student = self.manager.add_student(
                name=name,
                age_or_class=age_or_class,
                math=math,
                literature=literature,
                english=english,
                session=session,
            )
        except ValueError as exc:
            messagebox.showerror("Dữ liệu không hợp lệ", str(exc))
            return

        self._clear_form()
        self._refresh_table()
        self.status_var.set(
            f"Đã thêm '{student.name}' (ĐTB: {student.average:.2f} - {student.rank})."
        )

    def _on_update(self) -> None:
        if self.selected_student_id is None:
            messagebox.showwarning(
                "Chưa chọn học sinh", "Vui lòng chọn một học sinh trong bảng để cập nhật."
            )
            return

        try:
            name, age_or_class, session, math, literature, english = self._parse_form_inputs()
            updated = self.manager.update_student(
                student_id=self.selected_student_id,
                name=name,
                age_or_class=age_or_class,
                math=math,
                literature=literature,
                english=english,
                session=session,
            )
        except ValueError as exc:
            messagebox.showerror("Dữ liệu không hợp lệ", str(exc))
            return

        if updated:
            self._clear_form()
            self._refresh_table()
            self.status_var.set("Đã cập nhật thông tin học sinh thành công.")
        else:
            messagebox.showerror("Lỗi", "Không tìm thấy học sinh để cập nhật.")

    def _on_delete(self) -> None:
        if self.selected_student_id is None:
            messagebox.showwarning(
                "Chưa chọn học sinh", "Vui lòng chọn một học sinh trong bảng để xóa."
            )
            return

        confirmed = messagebox.askyesno(
            "Xác nhận xóa",
            f"Bạn có chắc chắn muốn xóa học sinh ID {self.selected_student_id}?",
        )
        if not confirmed:
            return

        if self.manager.delete_student(self.selected_student_id):
            self._clear_form()
            self._refresh_table()
            self.status_var.set("Đã xóa học sinh khỏi danh sách.")
        else:
            messagebox.showerror("Lỗi", "Không thể xóa học sinh đã chọn.")

    def _on_search_button(self) -> None:
        count = self._refresh_table()
        if count == 0 and self.search_var.get().strip():
            messagebox.showinfo("Kết quả tìm kiếm", "Không tìm thấy học sinh phù hợp.")

    def _reset_filters(self) -> None:
        self.search_var.set("")
        self.session_filter_var.set("Tất cả")
        self._refresh_table()
        self.status_var.set("Đã đặt lại bộ lọc.")

    def _clear_form(self) -> None:
        self.selected_student_id = None
        self.name_var.set("")
        self.age_class_var.set("")
        self.session_var.set("Buổi 1")
        self.math_var.set("")
        self.literature_var.set("")
        self.english_var.set("")
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def _on_tree_select(self, _event: object) -> None:
        selection = self.tree.selection()
        if not selection:
            return
        values = self.tree.item(selection[0], "values")
        if not values:
            return

        self.selected_student_id = int(values[0])
        self.name_var.set(values[1])
        self.age_class_var.set(values[2])
        self.session_var.set(values[3])
        self.math_var.set(values[4])
        self.literature_var.set(values[5])
        self.english_var.set(values[6])

    def _refresh_table(self) -> int:
        # Update session dropdown choices
        sessions = ["Tất cả"] + self.manager.get_sessions()
        self.session_combo["values"] = sessions
        if self.session_filter_var.get() not in sessions:
            self.session_filter_var.set("Tất cả")

        active_session = self.session_filter_var.get()
        keyword = self.search_var.get().strip()
        students = self.manager.search_by_name(
            keyword=keyword,
            session=None if active_session == "Tất cả" else active_session,
        )

        for item in self.tree.get_children():
            self.tree.delete(item)

        for student in students:
            self.tree.insert("", tk.END, values=student.to_tuple())

        stats = self.manager.get_statistics(students)
        self.stats_var.set(
            f"Tổng: {stats['total']} HS | ĐTB: {stats['class_average']:.2f} | "
            f"Giỏi: {stats['gioi']} | Khá: {stats['kha']} | "
            f"TB: {stats['trung_binh']} | Yếu: {stats['yeu']}"
        )
        return len(students)

    def _on_import_api(self) -> None:
        # Fetch sample students from API on a worker thread to keep UI responsive
        self.api_btn.configure(state=tk.DISABLED)
        self.status_var.set("Đang tải dữ liệu học sinh mẫu từ API...")

        def worker() -> None:
            try:
                imported = self.manager.import_from_api(limit=5, session="Buổi API")
                self.root.after(0, lambda: self._on_api_success(len(imported)))
            except Exception as exc:
                error_msg = str(exc)
                self.root.after(0, lambda: self._on_api_error(error_msg))

        threading.Thread(target=worker, daemon=True).start()

    def _on_api_success(self, count: int) -> None:
        self.api_btn.configure(state=tk.NORMAL)
        self._refresh_table()
        self.status_var.set(f"Đã nhập thành công {count} học sinh mẫu từ API.")
        messagebox.showinfo("Thành công", f"Đã nhập {count} học sinh mẫu từ API!")

    def _on_api_error(self, error_msg: str) -> None:
        self.api_btn.configure(state=tk.NORMAL)
        self.status_var.set("Tải dữ liệu từ API thất bại.")
        messagebox.showerror("Lỗi API", error_msg)


def run_gui(manager: Optional[StudentManager] = None) -> None:
    # Launch the Tkinter desktop application
    root = tk.Tk()
    StudentTrackerApp(root, manager=manager)
    root.mainloop()

