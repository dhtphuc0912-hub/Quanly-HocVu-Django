# Quản lý học vụ (Django)

Ứng dụng web quản lý học vụ cho trường cao đẳng, xây dựng bằng **Django** và **SQL Server**. Hệ thống có ba nhóm người dùng (quản trị, giảng viên, sinh viên), mỗi nhóm có giao diện và chức năng riêng. Đồ án nhóm môn lập trình Python.

**Phần việc của tôi trong nhóm:** Chức năng nhập điểm theo lớp học phần, thống kê điểm của giảng viên (file `view_phuc.py`, template giảng viên).

**Thành viên:** Họ tên A, Họ tên B, Họ tên C

## Ảnh chụp màn hình

![Đăng nhập](docs/screenshots/dang-nhap.png)

![Quản trị](docs/screenshots/admin.png)

![Giảng viên](docs/screenshots/giang-vien.png)

![Sinh viên](docs/screenshots/sinh-vien.png)

## Chức năng

| Vai trò | Chức năng |
|---|---|
| Quản trị | Quản lý khoa, lớp, giảng viên, sinh viên, môn học, điểm |
| Giảng viên | Xem danh sách lớp dạy, nhập điểm theo lớp học phần, thống kê điểm, xem hồ sơ cá nhân |
| Sinh viên | Xem kết quả học tập, các lớp học phần, hồ sơ cá nhân |

Đăng nhập bằng tài khoản lưu trong bảng `NguoiDung` (quyền 1: quản trị, 2: giảng viên, 3: sinh viên). Có hỗ trợ đọc và ghi file Excel (`openpyxl`).

## Công nghệ

| Thành phần | Chi tiết |
|---|---|
| Ngôn ngữ | Python 3.12 trở lên (đã chạy với Python 3.14) |
| Framework | Django 6.1.1 |
| Cơ sở dữ liệu | Microsoft SQL Server (Express), qua `mssql-django` và `pyodbc` |
| Driver | ODBC Driver 17 for SQL Server |
| Giao diện | Django Templates (HTML) |

## Cấu trúc thư mục

```
Quanly-HocVu-Django/
├── accounts/                 Ứng dụng chính
│   ├── models.py             Model ánh xạ vào các bảng SQL Server
│   ├── view_huy.py           View của từng thành viên
│   ├── view_phuc.py
│   ├── view_quynh.py
│   └── migrations/
├── student_manager/          Cấu hình dự án (settings, urls)
├── templates/                Giao diện: login, dashboards (admin, giảng viên, sinh viên)
├── database/
│   └── QuanLy_HocVu.sql      Script tạo CSDL và dữ liệu mẫu
├── docs/                     Ảnh chụp màn hình
├── manage.py
└── requirements.txt
```

## Cài đặt và chạy

**Yêu cầu:** Windows, Python 3.12 trở lên, SQL Server Express, SQL Server Management Studio (SSMS) và **ODBC Driver 17 for SQL Server**.

**1. Tải mã nguồn và tạo môi trường ảo**

```powershell
git clone https://github.com/dhtphuc0912-hub/Quanly-HocVu-Django.git
cd Quanly-HocVu-Django
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Nếu PowerShell chặn `Activate.ps1`, chạy `Set-ExecutionPolicy -Scope Process Bypass` rồi kích hoạt lại.

**2. Dựng cơ sở dữ liệu.** Mở `database/QuanLy_HocVu.sql` trong SSMS, kết nối vào SQL Server Express của bạn và bấm Execute. Script tự tạo database `QuanLy_HocVu` cùng dữ liệu mẫu. **Lưu ý:** script xóa và tạo lại các bảng của database này, hãy sao lưu nếu bạn đã có dữ liệu cùng tên.

Các model của ứng dụng đặt `managed = False`, nên lệnh `python manage.py migrate` **không** tạo các bảng này. Bắt buộc phải chạy file SQL ở bước này.

**3. Cấu hình kết nối.** Đặt tên máy chủ SQL Server của bạn bằng biến môi trường (trong cùng cửa sổ PowerShell sẽ chạy ứng dụng):

```powershell
$env:DB_HOST = "localhost\SQLEXPRESS"
```

| Biến môi trường | Ý nghĩa | Mặc định |
|---|---|---|
| `DB_HOST` | Tên máy chủ SQL Server | `localhost\SQLEXPRESS` |
| `DB_NAME` | Tên database | `QuanLy_HocVu` |
| `DB_USER`, `DB_PASSWORD` | Tài khoản SQL (để trống nếu dùng đăng nhập Windows) | rỗng |
| `DB_DRIVER` | Tên ODBC driver | `ODBC Driver 17 for SQL Server` |
| `DJANGO_SECRET_KEY` | Khóa bí mật của Django | khóa chỉ dùng khi phát triển |

Ứng dụng mặc định kết nối bằng đăng nhập Windows (`Trusted_Connection=yes`). Nếu máy bạn đặt tên instance khác `SQLEXPRESS` (ví dụ `SQLEXPRESS01`) thì đổi `DB_HOST` cho khớp.

**4. Chạy ứng dụng**

```powershell
python manage.py runserver
```

Mở `http://127.0.0.1:8000/` trong trình duyệt. Nếu thấy cảnh báo "unapplied migrations" thì có thể bỏ qua: ứng dụng dùng bảng riêng và lưu phiên đăng nhập trong cookie.

## Tài khoản demo

| Vai trò | Tên đăng nhập | Mật khẩu |
|---|---|---|
| Quản trị | `admin` | `123` |
| Giảng viên | `gv_hung` | `123` |
| Sinh viên | `24001` | `123` |

Toàn bộ họ tên, ngày sinh, số CMND trong dữ liệu mẫu là dữ liệu giả. Đây là tài khoản dùng thử, không dùng cho hệ thống thật.

## Hạn chế và hướng phát triển

- **Mật khẩu lưu dạng chữ thường** trong bảng `NguoiDung` và so sánh trực tiếp. Hướng cải thiện: băm mật khẩu bằng `make_password`/`check_password` của Django hoặc dùng hệ thống xác thực có sẵn.
- Các model dùng `managed = False`, nên cấu trúc CSDL do script SQL quản lý, chưa dùng migration của Django.
- Cấu hình đang ở chế độ phát triển (`DEBUG = True`, `ALLOWED_HOSTS` rỗng), chưa sẵn sàng để triển khai thật.
- Kết nối SQL Server mặc định dùng đăng nhập Windows; chưa có hướng dẫn đầy đủ cho đăng nhập bằng tài khoản SQL.
- Chưa có kiểm thử tự động (unit test).

## Công nghệ sử dụng

Python, [Django](https://www.djangoproject.com), [mssql-django](https://github.com/microsoft/mssql-django), pyodbc, openpyxl, SQL Server.
