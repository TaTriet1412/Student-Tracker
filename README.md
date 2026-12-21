# Student Tracker – Quản lý học sinh & xếp loại

Ứng dụng Python nhỏ gọn hỗ trợ giáo viên nhập danh sách học sinh theo buổi học, tự động tính điểm trung bình, xếp loại học lực, tìm kiếm nhanh theo tên và lưu trữ dữ liệu bền vững bằng SQLite.

Dự án hỗ trợ **2 chế độ hoạt động**:
- **Giao diện đồ họa (Tkinter GUI)** – thao tác trực quan bằng click chuột (mặc định).
- **Giao diện dòng lệnh (CLI Menu)** – chạy trên Terminal với menu lặp, nhập danh sách `N` học sinh và tìm kiếm bằng biến cờ.

---

## 1. Tính năng sản phẩm

### A. Tính năng cốt lõi (Core – HP5)
- **Nhập danh sách học sinh**: Nhập số lượng học sinh `N` bằng vòng lặp `for`, gồm Họ tên, Tuổi/Lớp, Buổi học và điểm 3 môn (**Toán – Văn – Anh**), có kiểm tra hợp lệ (điểm từ `0` đến `10`).
- **Tính điểm trung bình (ĐTB)**: Tự động tính $\text{ĐTB} = \frac{\text{Toán} + \text{Văn} + \text{Anh}}{3}$ (làm tròn 2 chữ số thập phân).
- **Xếp loại học lực tự động**:
  | Điểm trung bình (ĐTB) | Xếp loại |
  | :--- | :--- |
  | `DTB >= 8.0` | **Giỏi** |
  | `6.5 <= DTB < 8.0` | **Khá** |
  | `5.0 <= DTB < 6.5` | **Trung bình** |
  | `DTB < 5.0` | **Yếu** |
- **Hiển thị danh sách tổng hợp**: Hiển thị bảng gồm `ID – Họ tên – Tuổi/Lớp – Buổi học – Toán – Văn – Anh – ĐTB – Xếp loại`.
- **Tìm kiếm học sinh theo tên**: Không phân biệt hoa/thường; sử dụng biến cờ (`found`) trong CLI và báo `"Không tìm thấy"` nếu không có kết quả.
- **Tổ chức chương trình bằng hàm** rõ ràng, dễ đọc.

### B. Tính năng nâng cao (Optional 1 – 5)
1. **Menu thao tác bằng vòng lặp (`while`)** trong CLI: Thêm danh sách `N` học sinh, Hiển thị (có lọc theo buổi học), Tìm theo tên, Sửa thông tin, Xóa học sinh, Nhập mẫu từ API, Xem thống kê, Thoát.
2. **Giao diện Tkinter (GUI)**: Form nhập liệu (`Entry`), các nút thao tác (`Button`), bảng hiển thị (`ttk.Treeview`), thanh tìm kiếm tức thì, bộ lọc theo buổi học và thanh thống kê tổng hợp.
3. **Lưu trữ dữ liệu bằng SQLite (HP6)**: Dữ liệu được lưu vào file `data/students.db` với đầy đủ CRUD (Thêm / Đọc / Sửa / Xóa). Mở lại chương trình vẫn giữ nguyên dữ liệu.
4. **Kiến trúc hướng đối tượng OOP (HP7)**: Tách biệt rõ ràng các tầng:
   - `Student` (`src/models.py`): Entity, validation, tính ĐTB và xếp loại.
   - `StudentRepository` (`src/database.py`): Tầng truy xuất dữ liệu SQLite.
   - `StudentManager` (`src/manager.py`): Tầng nghiệp vụ (CRUD, tìm kiếm, thống kê, import API).
5. **Tích hợp API + Threading + Đóng gói PyInstaller**:
   - **API**: Tải danh sách học sinh mẫu từ public REST API (`jsonplaceholder.typicode.com/users`) bằng thư viện chuẩn `urllib.request`.
   - **Threading**: Gọi API trên luồng nền (`threading.Thread`) và cập nhật giao diện an toàn qua `root.after(...)`, không làm đơ UI.
   - **PyInstaller**: Hỗ trợ đóng gói thành file `.exe` độc lập (tự động xử lý đường dẫn lưu file SQLite khi chạy từ bản build).

---

## 2. Cấu trúc thư mục

```text
Sample Student Tracker/
├── main.py                      # Điểm khởi chạy chính (--gui mặc định, --cli cho Terminal)
├── requirements.txt             # Thư viện tùy chọn (PyInstaller để đóng gói .exe)
├── .gitignore                   # Bỏ qua cache, DB cục bộ, thư mục build/dist
├── README.md                    # Tài liệu hướng dẫn sử dụng dự án
├── HUONG_DAN_LAM_VA_COMMIT.md   # Hướng dẫn tự làm lại từng bước & chia commit Git
├── src/
│   ├── __init__.py
│   ├── models.py                # Class Student, tính ĐTB, xếp loại & validate
│   ├── database.py              # Class StudentRepository (SQLite CRUD)
│   ├── manager.py               # Class StudentManager (nghiệp vụ & thống kê)
│   ├── api_service.py           # Gọi REST API lấy dữ liệu học sinh mẫu
│   ├── cli.py                   # Giao diện dòng lệnh (HP5 + Nâng cao 1)
│   └── gui.py                   # Giao diện Tkinter + Threading (Nâng cao 2 & 5)
└── tests/
    ├── __init__.py
    └── test_student_tracker.py  # Unit tests (unittest)
```

---

## 3. Yêu cầu môi trường & Cài đặt

- **Python 3.10+** (ứng dụng chạy hoàn toàn bằng thư viện chuẩn Python: `tkinter`, `sqlite3`, `threading`, `urllib.request`, `unittest` — **không cần cài thư viện ngoài** để chạy).
- Nếu muốn đóng gói thành file `.exe`, cài thêm `pyinstaller`:

```bash
pip install -r requirements.txt
```

---

## 4. Hướng dẫn chạy chương trình

### Chạy giao diện đồ họa Tkinter (mặc định)
```bash
python main.py
# hoặc
python main.py --gui
```

### Chạy giao diện dòng lệnh (Terminal Menu)
```bash
python main.py --cli
```

### Chạy bộ kiểm thử (Unit Tests)
```bash
python -m unittest discover -s tests -v
```

---

## 5. Đóng gói thành file thực thi (`.exe`) với PyInstaller

1. Cài đặt PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Build file `.exe` (chế độ GUI không hiện cửa sổ console đen):
   ```bash
    python -m PyInstaller --onefile --windowed --name StudentTracker main.py
   ```
3. File thành phẩm nằm tại `dist/StudentTracker.exe`. Khi chạy, chương trình sẽ tự động tạo thư mục `data/students.db` ngay cạnh file `.exe` để lưu dữ liệu.

---

## 6. Ghi chú kỹ thuật
- File dữ liệu SQLite (`data/students.db`) được bỏ qua trong `.gitignore` để không đẩy dữ liệu cá nhân lên Git.
- Tính năng **Nhập dữ liệu mẫu từ API** cần có kết nối Internet; nếu mất mạng, chương trình sẽ thông báo lỗi rõ ràng mà không bị thoát đột ngột.

