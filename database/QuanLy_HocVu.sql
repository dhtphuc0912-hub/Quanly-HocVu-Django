/* =====================================================================
   QuanLy_HocVu - Script tạo cơ sở dữ liệu và dữ liệu mẫu (SQL Server)

   Cách dùng:
     1. Mở file này trong SQL Server Management Studio (SSMS), kết nối
        vào SQL Server Express của bạn.
     2. Bấm Execute (F5). Script tự tạo database QuanLy_HocVu nếu chưa có.

   CẢNH BÁO: script XÓA và TẠO LẠI toàn bộ các bảng của database
   QuanLy_HocVu. Nếu database này đã có dữ liệu bạn muốn giữ, hãy sao lưu
   trước, hoặc đổi tên database trong file (tìm và thay QuanLy_HocVu).

   Lưu ý: các model Django trong ứng dụng đặt managed = False, nên
   "python manage.py migrate" KHÔNG tạo các bảng này. Phải chạy script này.

   Tài khoản mẫu (mật khẩu đều là 123, lưu chữ thường vì ứng dụng so sánh
   trực tiếp; chỉ dùng để thử, không dùng cho hệ thống thật):
     admin / 123      quyền 1: quản trị
     gv_hung / 123    quyền 2: giảng viên
     24001 / 123      quyền 3: sinh viên
   Toàn bộ họ tên, ngày sinh, số CMND trong file là dữ liệu giả.
   ===================================================================== */

IF DB_ID(N'QuanLy_HocVu') IS NULL
    CREATE DATABASE QuanLy_HocVu;
GO

USE QuanLy_HocVu;
GO

-- =============================================
-- 1. XÓA BẢNG CŨ (theo thứ tự phụ thuộc khóa ngoại)
-- =============================================
DROP TABLE IF EXISTS Diem;
DROP TABLE IF EXISTS LopHocPhan;
DROP TABLE IF EXISTS MonHoc;
DROP TABLE IF EXISTS SinhVien;
DROP TABLE IF EXISTS GiangVien;
DROP TABLE IF EXISTS Lop;
DROP TABLE IF EXISTS Khoa;
DROP TABLE IF EXISTS NguoiDung;
GO

-- =============================================
-- 2. TẠO BẢNG
-- =============================================

-- Bảng Người dùng
CREATE TABLE NguoiDung (
    id INT IDENTITY(1,1) PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    quyen INT NOT NULL, -- 1: Admin, 2: Giảng viên, 3: Sinh viên
    trangThai BIT DEFAULT 1,
    ngayTao DATETIME DEFAULT GETDATE()
);

-- Bảng Khoa
CREATE TABLE Khoa (
    maKhoa VARCHAR(20) PRIMARY KEY,
    tenKhoa NVARCHAR(100) NOT NULL,
    dienThoai VARCHAR(20),
    trangThai BIT DEFAULT 1
);

-- Bảng Lớp Hành chính
CREATE TABLE Lop (
    maLop VARCHAR(20) PRIMARY KEY,
    tenLop NVARCHAR(100) NOT NULL,
    maKhoa VARCHAR(20) FOREIGN KEY REFERENCES Khoa(maKhoa),
    trangThai BIT DEFAULT 1
);

-- Bảng Sinh Viên
CREATE TABLE SinhVien (
    maSV VARCHAR(50) PRIMARY KEY FOREIGN KEY REFERENCES NguoiDung(username),
    hoTen NVARCHAR(100) NOT NULL,
    ngaySinh DATE,
    gioiTinh NVARCHAR(10),
    diaChi NVARCHAR(255),
    email VARCHAR(100),
    soDienThoai VARCHAR(15),
    maLop VARCHAR(20) FOREIGN KEY REFERENCES Lop(maLop),
    trangThai BIT DEFAULT 1,
    ngayTao DATETIME DEFAULT GETDATE(),
    soCMND VARCHAR(20) NULL
);

-- Bảng Giảng Viên
CREATE TABLE GiangVien (
    maGV VARCHAR(50) PRIMARY KEY FOREIGN KEY REFERENCES NguoiDung(username),
    hoTen NVARCHAR(100) NOT NULL,
    email VARCHAR(100),
    soDienThoai VARCHAR(15),
    hocVi NVARCHAR(50),
    maKhoa VARCHAR(20) FOREIGN KEY REFERENCES Khoa(maKhoa),
    maLopChuNhiem VARCHAR(20) FOREIGN KEY REFERENCES Lop(maLop),
    trangThai BIT DEFAULT 1,
    quocTich NVARCHAR(100) NULL
);

-- Bảng Môn Học
CREATE TABLE MonHoc (
    maMon VARCHAR(20) PRIMARY KEY,
    tenMon NVARCHAR(100) NOT NULL,
    soTinChi INT CHECK (soTinChi > 0),
    maKhoa VARCHAR(20) FOREIGN KEY REFERENCES Khoa(maKhoa),
    trangThai BIT DEFAULT 1
);

-- Bảng Lớp Học Phần
CREATE TABLE LopHocPhan (
    maLHP VARCHAR(20) PRIMARY KEY,
    maMon VARCHAR(20) FOREIGN KEY REFERENCES MonHoc(maMon),
    maGV VARCHAR(50) FOREIGN KEY REFERENCES GiangVien(maGV),
    maLop VARCHAR(20) FOREIGN KEY REFERENCES Lop(maLop),
    hocKy INT NOT NULL,
    namHoc VARCHAR(20) NOT NULL,
    daKhoaDiem BIT DEFAULT 0,
    trangThai BIT DEFAULT 1
);

-- Bảng Điểm
CREATE TABLE Diem (
    id INT IDENTITY(1,1) PRIMARY KEY,
    maSV VARCHAR(50) FOREIGN KEY REFERENCES SinhVien(maSV),
    maLHP VARCHAR(20) FOREIGN KEY REFERENCES LopHocPhan(maLHP),
    diemChuyenCan FLOAT DEFAULT 0 CHECK (diemChuyenCan BETWEEN 0 AND 10),
    diemKiemTra FLOAT DEFAULT 0 CHECK (diemKiemTra BETWEEN 0 AND 10),
    diemGiuaKy FLOAT DEFAULT 0 CHECK (diemGiuaKy BETWEEN 0 AND 10),
    diemThi FLOAT DEFAULT 0 CHECK (diemThi BETWEEN 0 AND 10),
    diemTongKet FLOAT,
    ngayCapNhat DATETIME DEFAULT GETDATE(),
    nguoiCapNhat VARCHAR(50),
    UNIQUE (maSV, maLHP)
);
GO

-- =============================================
-- 3. DỮ LIỆU MẪU (toàn bộ là dữ liệu giả)
-- =============================================

-- 3.1. NguoiDung (24 tài khoản: 1 admin, 10 giảng viên, 13 sinh viên)
INSERT INTO NguoiDung (username, password, quyen) VALUES
('admin', '123', 1),
-- 10 Giảng viên
('gv_hung', '123', 2), ('gv_lan', '123', 2), ('gv_minh', '123', 2), ('gv_huong', '123', 2), ('gv_tuan', '123', 2),
('gv_thao', '123', 2), ('gv_duc', '123', 2), ('gv_nguyet', '123', 2), ('gv_phong', '123', 2), ('gv_linh', '123', 2),
-- 13 Sinh viên
('24001', '123', 3), ('24002', '123', 3), ('24003', '123', 3), ('24004', '123', 3), ('24005', '123', 3),
('24006', '123', 3), ('24007', '123', 3), ('24008', '123', 3), ('24009', '123', 3), ('24010', '123', 3),
('24011', '123', 3), ('24012', '123', 3), ('24013', '123', 3);

-- 3.2. Khoa
INSERT INTO Khoa (maKhoa, tenKhoa, dienThoai) VALUES
('CNTT', N'Công nghệ thông tin', '0283844028'),
('CK', N'Cơ khí', '0283844029'),
('DDT', N'Điện - Điện tử', '0283844030'),
('KTE', N'Kinh tế', '0283844031');

-- 3.3. Lop
INSERT INTO Lop (maLop, tenLop, maKhoa) VALUES
('CDTH24A', N'CĐ Tin học 24A', 'CNTT'),
('CDTH24B', N'CĐ Tin học 24B', 'CNTT'),
('CDCK24A', N'CĐ Cơ khí 24A', 'CK'),
('CDDT24A', N'CĐ Điện tử 24A', 'DDT'),
('CDKT24A', N'CĐ Kế toán 24A', 'KTE');

-- 3.4. GiangVien
INSERT INTO GiangVien (maGV, hoTen, maKhoa, hocVi) VALUES
('gv_hung', N'Nguyễn Mạnh Hùng', 'CNTT', N'Thạc sĩ'),
('gv_lan', N'Phạm Thị Lan', 'CNTT', N'Tiến sĩ'),
('gv_minh', N'Trần Quang Minh', 'CK', N'Thạc sĩ'),
('gv_huong', N'Lê Thu Hương', 'CK', N'Kỹ sư'),
('gv_tuan', N'Phan Anh Tuấn', 'DDT', N'Thạc sĩ'),
('gv_thao', N'Vũ Phương Thảo', 'DDT', N'Kỹ sư'),
('gv_duc', N'Đỗ Minh Đức', 'KTE', N'Thạc sĩ'),
('gv_nguyet', N'Hoàng Minh Nguyệt', 'KTE', N'Thạc sĩ'),
('gv_phong', N'Bùi Thanh Phong', 'CNTT', N'Tiến sĩ'),
('gv_linh', N'Mai Trúc Linh', 'CNTT', N'Thạc sĩ');

-- 3.5. SinhVien (số CMND là chuỗi số giả theo thứ tự)
INSERT INTO SinhVien (maSV, hoTen, ngaySinh, gioiTinh, maLop, soCMND) VALUES
('24001', N'Nguyễn Văn An', '2006-05-20', N'Nam', 'CDTH24A', '001206000001'),
('24002', N'Lê Thị Bình', '2006-02-15', N'Nữ', 'CDTH24A', '001206000002'),
('24003', N'Trần Hữu Cường', '2006-08-10', N'Nam', 'CDTH24A', '001206000003'),
('24004', N'Phạm Minh Dũng', '2006-12-01', N'Nam', 'CDTH24B', '001206000004'),
('24005', N'Võ Văn Nam', '2006-03-25', N'Nam', 'CDTH24B', '001206000005'),
('24006', N'Trương Quốc Bảo', '2006-07-14', N'Nam', 'CDCK24A', '001206000006'),
('24007', N'Đặng Hồng Ngọc', '2006-09-30', N'Nữ', 'CDDT24A', '001206000007'),
('24008', N'Phạm Gia Khiêm', '2006-11-11', N'Nam', 'CDDT24A', '001206000008'),
('24009', N'Lý Hải Yến', '2006-01-05', N'Nữ', 'CDKT24A', '001206000009'),
('24010', N'Chu Đình Trọng', '2006-04-18', N'Nam', 'CDKT24A', '001206000010'),
('24011', N'Nguyễn Hoàng Nam', '2006-06-12', N'Nam', 'CDTH24B', '001206000011'),
('24012', N'Lê Minh Anh', '2006-11-20', N'Nữ', 'CDCK24A', '001206000012'),
('24013', N'Đỗ Bảo Long', '2006-04-05', N'Nam', 'CDDT24A', '001206000013');

-- 3.6. MonHoc
INSERT INTO MonHoc (maMon, tenMon, soTinChi, maKhoa) VALUES
('CSDL', N'Cơ sở dữ liệu', 3, 'CNTT'),
('PYTHON', N'Lập trình Python', 3, 'CNTT'),
('WEB_DJ', N'Lập trình Django', 4, 'CNTT'),
('AUTOCAD', N'Vẽ AutoCAD', 2, 'CK'),
('PLC', N'Lập trình PLC', 3, 'DDT'),
('KTQT', N'Kế toán quản trị', 3, 'KTE'),
('TRIET', N'Triết học MLN', 3, 'KTE');

-- 3.7. LopHocPhan
INSERT INTO LopHocPhan (maLHP, maMon, maGV, maLop, hocKy, namHoc) VALUES
('LHP01', 'CSDL', 'gv_hung', 'CDTH24A', 2, '2025-2026'),
('LHP02', 'PYTHON', 'gv_lan', 'CDTH24A', 2, '2025-2026'),
('LHP03', 'WEB_DJ', 'gv_phong', 'CDTH24A', 2, '2025-2026'),
('LHP04', 'PYTHON', 'gv_linh', 'CDTH24B', 2, '2025-2026'),
('LHP05', 'AUTOCAD', 'gv_minh', 'CDCK24A', 2, '2025-2026'),
('LHP06', 'PLC', 'gv_tuan', 'CDDT24A', 2, '2025-2026'),
('LHP07', 'KTQT', 'gv_duc', 'CDKT24A', 2, '2025-2026'),
('LHP08', 'TRIET', 'gv_nguyet', 'CDTH24A', 2, '2025-2026');

-- 3.8. Diem (46 dòng; cột diemTongKet để trống, ứng dụng tính khi cập nhật)
INSERT INTO Diem (maSV, maLHP, diemChuyenCan, diemKiemTra, diemGiuaKy, diemThi, nguoiCapNhat) VALUES
-- LHP01: Cơ sở dữ liệu (gv_hung)
('24001', 'LHP01', 10, 9, 9.5, 9, 'gv_hung'), ('24002', 'LHP01', 9, 8, 7.5, 8, 'gv_hung'),
('24003', 'LHP01', 8, 8.5, 7, 7.5, 'gv_hung'), ('24004', 'LHP01', 7, 6, 5.5, 4, 'gv_hung'),
('24005', 'LHP01', 9, 9, 8, 9, 'gv_hung'), ('24006', 'LHP01', 6, 5, 4.5, 3.5, 'gv_hung'),
('24007', 'LHP01', 10, 10, 9.5, 10, 'gv_hung'), ('24008', 'LHP01', 8, 7, 6.5, 6, 'gv_hung'),
('24009', 'LHP01', 9, 9, 8.5, 9, 'gv_hung'), ('24010', 'LHP01', 7, 6, 5, 4.5, 'gv_hung'),
('24011', 'LHP01', 8.5, 8, 7.5, 7, 'gv_hung'), ('24012', 'LHP01', 7.5, 6, 6.5, 5, 'gv_hung'),
('24013', 'LHP01', 9, 9, 9, 8.5, 'gv_hung'),

-- LHP02: Python (gv_lan)
('24001', 'LHP02', 10, 10, 9.5, 9.5, 'gv_lan'), ('24002', 'LHP02', 8, 7.5, 7, 6.5, 'gv_lan'),
('24003', 'LHP02', 9, 8.5, 8, 8, 'gv_lan'), ('24004', 'LHP02', 6, 5, 4, 3, 'gv_lan'),
('24005', 'LHP02', 10, 9, 9, 10, 'gv_lan'),

-- LHP03: Django (gv_phong)
('24001', 'LHP03', 10, 10, 10, 10, 'gv_phong'), ('24002', 'LHP03', 9, 9, 8, 8.5, 'gv_phong'),
('24003', 'LHP03', 9, 8.5, 8.5, 9, 'gv_phong'), ('24004', 'LHP03', 8, 7, 6, 5.5, 'gv_phong'),
('24005', 'LHP03', 10, 9, 9.5, 9, 'gv_phong'), ('24011', 'LHP03', 9, 8, 8.5, 8, 'gv_phong'),

-- LHP05: AutoCAD (gv_minh)
('24006', 'LHP05', 10, 9, 9, 8.5, 'gv_minh'), ('24012', 'LHP05', 8, 7, 7.5, 6.5, 'gv_minh'),
('24001', 'LHP05', 10, 10, 9.5, 9, 'gv_minh'), ('24002', 'LHP05', 9, 8, 8, 7.5, 'gv_minh'),

-- LHP06: PLC (gv_tuan)
('24007', 'LHP06', 10, 10, 9, 10, 'gv_tuan'), ('24008', 'LHP06', 8, 7.5, 7, 6, 'gv_tuan'),
('24013', 'LHP06', 9, 8.5, 8, 7.5, 'gv_tuan'),

-- LHP07: Kế toán quản trị (gv_duc)
('24009', 'LHP07', 10, 9, 9, 9, 'gv_duc'), ('24010', 'LHP07', 7, 6, 5, 4.5, 'gv_duc'),

-- LHP08: Triết học (gv_nguyet), đủ 13 sinh viên
('24001', 'LHP08', 10, 8, 8, 8, 'gv_nguyet'), ('24002', 'LHP08', 9, 7, 7, 7, 'gv_nguyet'),
('24003', 'LHP08', 8, 6, 6, 6, 'gv_nguyet'), ('24004', 'LHP08', 7, 5, 5, 5, 'gv_nguyet'),
('24005', 'LHP08', 8, 7, 7, 7, 'gv_nguyet'), ('24006', 'LHP08', 9, 8, 8, 8, 'gv_nguyet'),
('24007', 'LHP08', 10, 9, 9, 9, 'gv_nguyet'), ('24008', 'LHP08', 8, 7, 7, 7, 'gv_nguyet'),
('24009', 'LHP08', 7, 6, 6, 6, 'gv_nguyet'), ('24010', 'LHP08', 6, 5, 5, 5, 'gv_nguyet'),
('24011', 'LHP08', 9, 8, 8, 8, 'gv_nguyet'), ('24012', 'LHP08', 8, 7, 7, 7, 'gv_nguyet'),
('24013', 'LHP08', 7, 6, 6, 6, 'gv_nguyet');
GO
