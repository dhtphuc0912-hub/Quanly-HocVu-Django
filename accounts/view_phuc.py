from django.shortcuts import render, redirect
from django.contrib import messages
from .models import *
from django.http import JsonResponse,HttpResponse
import openpyxl

# --- XÁC THỰC NGƯỜI DÙNG ---
def dang_nhap(request):
    if request.method == 'POST':
        ten_dang_nhap = request.POST.get('username')
        mat_khau = request.POST.get('password')

        try:
            user = NguoiDung.objects.get(username=ten_dang_nhap, password=mat_khau)
            request.session['user_quyen'] = int(user.quyen)
            request.session['username'] = user.username 
            quyen = int(user.quyen)
            if quyen == 1 and user.trangThai==1:
                return redirect('admin_dashboard')
            elif quyen == 2 and user.trangThai ==1:
                return redirect('ho_so_giang_vien')
            elif quyen == 3 and user.trangThai==1:
                return redirect('ho_so_sinh_vien')
            else:
                messages.error(request, 'Tài khoản của bạn đã bị khóa. Vui lòng liên hệ quản trị viên!')
                return render(request, 'login.html')

        except NguoiDung.DoesNotExist:
            messages.error(request, 'Tài khoản hoặc mật khẩu không chính xác!')
            return render(request, 'login.html')
    return render(request, 'login.html')

def dang_xuat(request):
    request.session.flush()
    return redirect('login')

def quan_ly_diem(request):
    danh_sach_sv = SinhVien.objects.all()
    tu_khoa_khoa = request.GET.get('search_khoa', '')
    tu_khoa_lop = request.GET.get('search_lop', '')
    tu_khoa_mssv = request.GET.get('search_mssv', '')
    if tu_khoa_khoa:
        danh_sach_sv = danh_sach_sv.filter(maLop__maKhoa=tu_khoa_khoa) 
    if tu_khoa_lop:
        danh_sach_sv = danh_sach_sv.filter(maLop=tu_khoa_lop)
        
    if tu_khoa_mssv:
        # SỬA DÒNG NÀY: Dùng maSV__username__icontains
        danh_sach_sv = danh_sach_sv.filter(maSV__username__icontains=tu_khoa_mssv)
    danh_sach_khoa = Khoa.objects.all()
    danh_sach_lop = Lop.objects.all()

    context = {
        'danh_sach_sv': danh_sach_sv,
        'danh_sach_khoa': danh_sach_khoa,
        'danh_sach_lop': danh_sach_lop,
    }
    
    return render(request, 'dashboards/admin/quan_ly_diem.html', context)


def quan_ly_monhoc(request):
    if request.method == 'POST':
        action_type = request.POST.get('action_type')
        ma_mon = request.POST.get('maMon')
        ten_mon = request.POST.get('tenMon')
        so_tin_chi = request.POST.get('soTinChi')
        
        # ---> ĐÂY LÀ DÒNG BẠN BỊ THIẾU <---
        # Ép kiểu '1' thành True (Đang giảng dạy) và '0' thành False (Ngưng giảng dạy)
        trang_thai = True if request.POST.get('trangThai') == '1' else False
        
        khoa_obj = Khoa.objects.first() 
        ma_khoa_form = request.POST.get('maKhoa')
        if ma_khoa_form:
            khoa_obj = Khoa.objects.get(maKhoa=ma_khoa_form)

        # XỬ LÝ THÊM MỚI
        if action_type == 'add':
            # Kiểm tra xem mã môn đã tồn tại chưa để tránh lỗi trùng lặp
            if not MonHoc.objects.filter(maMon=ma_mon).exists():
                MonHoc.objects.create(
                    maMon=ma_mon,
                    tenMon=ten_mon,
                    soTinChi=so_tin_chi if so_tin_chi else 0, # Nếu trống thì gán là 0
                    trangThai=trang_thai,
                    maKhoa=khoa_obj
                )

        elif action_type == 'edit':
            try:
                mon_hoc = MonHoc.objects.get(maMon=ma_mon)
                mon_hoc.tenMon = ten_mon
                mon_hoc.soTinChi = so_tin_chi if so_tin_chi else 0
                mon_hoc.trangThai = trang_thai
                if khoa_obj:
                    mon_hoc.maKhoa = khoa_obj
                mon_hoc.save() # Lưu đè thay đổi xuống CSDL
            except MonHoc.DoesNotExist:
                pass
        return redirect(request.path)

    tat_ca_mon_hoc = MonHoc.objects.all()
    danh_sach_mh = MonHoc.objects.all()
    
    search_ma = request.GET.get('search_ma', '')
    search_ten = request.GET.get('search_ten', '')
    search_tc = request.GET.get('search_tc', '')
    
    if search_ma:
        danh_sach_mh = danh_sach_mh.filter(maMon=search_ma)
    if search_ten:
        danh_sach_mh = danh_sach_mh.filter(tenMon=search_ten)
    if search_tc:
        danh_sach_mh = danh_sach_mh.filter(soTinChi=search_tc)
        
    context = {
        'danh_sach_mh': danh_sach_mh,
        'tat_ca_mon_hoc': tat_ca_mon_hoc,
    }
    return render(request, 'dashboards/admin/quan_ly_monhoc.html', context)

def api_diem_sinh_vien(request):
    try:
        # 1. Bắt mã Sinh viên từ Javascript gửi lên
        ma_sv = request.GET.get('maSV')
        
        # 2. Truy xuất điểm & Tối ưu hóa bằng select_related (dựa trên models.py mới)
        danh_sach_diem = Diem.objects.filter(maSV_id=ma_sv).select_related('maLHP__maMon')
        
        # 3. Đóng gói dữ liệu
        data_diem = []
        for diem in danh_sach_diem:
            # Tính toán đánh giá Đạt / Không đạt
            tong_ket = diem.diemTongKet
            danh_gia_html = '<span class="badge bg-secondary">Chưa có</span>'
            if tong_ket is not None:
                if tong_ket >= 4.0: # Điểm chuẩn qua môn
                    danh_gia_html = '<span class="badge bg-success">Qua môn</span>'
                else:
                    danh_gia_html = '<span class="badge bg-danger">Học lại</span>'

            data_diem.append({
                'tenMonHoc': diem.maLHP.maMon.tenMon if diem.maLHP and diem.maLHP.maMon else 'N/A',
                'diemChuyenCan': diem.diemChuyenCan,
                'diemKiemTra': diem.diemKiemTra,
                'diemGiuaKy': diem.diemGiuaKy,
                'diemThi': diem.diemThi,
                'diemTongKet': diem.diemTongKet,
                'danhGia': danh_gia_html
            })
            
        # 4. Trả kết quả
        return JsonResponse({'danh_sach_diem': data_diem})
    except Exception as e:
        print("LỖI API XEM ĐIỂM:", str(e))
        return JsonResponse({'error': str(e)}, status=500)

# --- PHÂN HỆ ADMIN (Dashboards/Admin/) ---
def admin_dashboard(request):
    if request.session.get('user_quyen') != 1: return redirect('login')
    danh_sach_sv = SinhVien.objects.all()
    danh_sach_gv = GiangVien.objects.all()
    context = {
        'danh_sach_sv': danh_sach_sv,
        'danh_sach_gv': danh_sach_gv
    }
    # 3. Gửi cái hộp context (chứa cả 2 mảng) sang HTML
    return render(request, 'dashboards/admin/admin.html', context)

def quan_ly_khoa(request):
    # 1. Kiểm tra quyền Admin
    if request.session.get('user_quyen') != 1: 
        return redirect('login')

    if request.method == 'POST':
        action_type = request.POST.get('action_type')
        # .strip() để loại bỏ khoảng trắng dư thừa (lỗi hay gặp ở SQL Server CHAR field)
        ma_khoa = request.POST.get('ma_khoa', '').strip()
        ten_khoa = request.POST.get('ten_khoa')
        dien_thoai = request.POST.get('dien_thoai', '')

        # TẤT CẢ LOGIC PHẢI NẰM TRONG KHỐI IF POST NÀY
        if action_type == 'delete':
            khoa_obj = Khoa.objects.filter(maKhoa=ma_khoa).first()
            if khoa_obj:
                # Đảo trạng thái: True thành False, False thành True
                khoa_obj.trangThai = not khoa_obj.trangThai 
                khoa_obj.save()
        
        elif action_type == 'add':
            if not Khoa.objects.filter(maKhoa=ma_khoa).exists():
                Khoa.objects.create(
                    maKhoa=ma_khoa,
                    tenKhoa=ten_khoa,
                    dienThoai=dien_thoai,
                    trangThai=True
                )
                
        elif action_type == 'edit':
            Khoa.objects.filter(maKhoa=ma_khoa).update(
                tenKhoa=ten_khoa,
                dienThoai=dien_thoai
            )
        
        # Sau khi xử lý xong POST thì mới redirect
        return redirect(request.path)

    # --- ĐOẠN NÀY LÀ DÀNH CHO GET (HIỂN THỊ TRANG) ---
    danh_sach_khoa = Khoa.objects.all().order_by('maKhoa')
    
    tim_kiem = request.GET.get('tim_kiem', '').strip()
    if tim_kiem:
        danh_sach_khoa = danh_sach_khoa.filter(
            models.Q(tenKhoa__icontains=tim_kiem) | models.Q(maKhoa__icontains=tim_kiem)
        )

    context = {
        'danh_sach_khoa': danh_sach_khoa,
        'tim_kiem': tim_kiem
    }
    return render(request, 'dashboards/admin/quan_ly_khoa.html', context)

def quan_ly_lop(request):
    if request.session.get('user_quyen') != 1: 
        return redirect('login')

    # ==========================================
    # 1. XỬ LÝ POST (THÊM, SỬA, XÓA)
    # ==========================================
    if request.method == 'POST':
        action_type = request.POST.get('action_type')
        ma_lop = request.POST.get('ma_lop')
        
        # Xử lý Đổi trạng thái (Xóa / Khôi phục)
        if action_type == 'toggle_status':
            try:
                lop_obj = Lop.objects.get(maLop=ma_lop)
                lop_obj.trangThai = not lop_obj.trangThai
                lop_obj.save()
            except Lop.DoesNotExist:
                pass
            return redirect(request.path)
        
        # Hứng dữ liệu Thêm / Sửa
        ten_lop = request.POST.get('ten_lop')
        ma_khoa = request.POST.get('ma_khoa')
        
        khoa_obj = Khoa.objects.filter(maKhoa=ma_khoa).first() if ma_khoa else None

        if action_type == 'add':
            if not Lop.objects.filter(maLop=ma_lop).exists():
                Lop.objects.create(
                    maLop=ma_lop,
                    tenLop=ten_lop,
                    maKhoa=khoa_obj,
                    trangThai=True # Mặc định mở
                )
        elif action_type == 'edit':
            try:
                lop_obj = Lop.objects.get(maLop=ma_lop)
                lop_obj.tenLop = ten_lop
                if khoa_obj:
                    lop_obj.maKhoa = khoa_obj
                lop_obj.save()
            except Lop.DoesNotExist:
                pass
                
        return redirect(request.path)

    # ==========================================
    # 2. XỬ LÝ GET (HIỂN THỊ & TÌM KIẾM)
    # ==========================================
    danh_sach_khoa = Khoa.objects.all()
    # Dùng select_related để tối ưu việc load tên Khoa
    danh_sach_lop = Lop.objects.all().select_related('maKhoa')
    
    tim_kiem = request.GET.get('tim_kiem', '')
    if tim_kiem:
        # Tìm theo Tên Lớp HOẶC Mã Lớp (Dấu | nghĩa là HOẶC)
        danh_sach_lop = danh_sach_lop.filter(tenLop__icontains=tim_kiem) | danh_sach_lop.filter(maLop__icontains=tim_kiem)

    context = {
        'danh_sach_lop': danh_sach_lop,
        'danh_sach_khoa': danh_sach_khoa, # Gửi danh sách Khoa sang để đổ vào thẻ Select
    }
    return render(request, 'dashboards/admin/quan_ly_lop.html', context)


def quan_ly_sinh_vien(request):
    # Kiểm tra quyền đăng nhập
    if request.session.get('user_quyen') != 1: 
        return redirect('login')

    if request.method == 'POST':
        # Bắt biến action_type để biết form nào đang gửi lên
        action_type = request.POST.get('action_type')
        ma_sv = request.POST.get('ma_sv')
        
        # ==========================================
        # 1. XỬ LÝ XÓA / KHÔI PHỤC (ĐỔI TRẠNG THÁI)
        # ==========================================
        if action_type == 'toggle_status':
            try:
                nguoi_dung = NguoiDung.objects.get(username=ma_sv)
                nguoi_dung.trangThai = not nguoi_dung.trangThai # Đảo ngược trạng thái True <-> False
                nguoi_dung.save()
            except NguoiDung.DoesNotExist:
                pass
            return redirect(request.path)

        # ==========================================
        # Hứng các dữ liệu form (Dùng chung cho Thêm và Sửa)
        # ==========================================
        ten_sv = request.POST.get('ten_sv')
        ngay_sinh = request.POST.get('ngay_sinh')
        gioi_tinh = request.POST.get('gioi_tinh')
        cmnd = request.POST.get('cmnd', '')
        sdt = request.POST.get('sdt', '')
        email = request.POST.get('email', '')
        dia_chi = request.POST.get('dia_chi', '')
        ma_lop = request.POST.get('ma_lop')
        
        # Lấy object Lớp học
        lop_obj = None
        if ma_lop:
            lop_obj = Lop.objects.filter(maLop=ma_lop).first()

        # ==========================================
        # 2. XỬ LÝ THÊM MỚI
        # ==========================================
        if action_type == 'add':
            if not NguoiDung.objects.filter(username=ma_sv).exists():
                nguoi_dung_moi = NguoiDung.objects.create(
                    username=ma_sv, 
                    password=ma_sv, # Mặc định lấy Mã SV làm mật khẩu
                    quyen=3, 
                    trangThai=True
                )
                SinhVien.objects.create(
                    maSV=nguoi_dung_moi, 
                    hoTen=ten_sv, 
                    ngaySinh=ngay_sinh,
                    gioiTinh=gioi_tinh, 
                    soCMND=cmnd,      # Đã chèn CMND của bạn vào đây
                    soDienThoai=sdt, 
                    email=email,
                    diaChi=dia_chi, 
                    maLop=lop_obj
                )
                
        # ==========================================
        # 3. XỬ LÝ CẬP NHẬT (SỬA)
        # ==========================================
        elif action_type == 'edit':
            try:
                # Tìm đúng sinh viên đang cần sửa
                sv_obj = SinhVien.objects.get(maSV_id=ma_sv)
                # Ghi đè dữ liệu mới
                sv_obj.hoTen = ten_sv
                sv_obj.ngaySinh = ngay_sinh
                sv_obj.gioiTinh = gioi_tinh
                sv_obj.soCMND = cmnd
                sv_obj.soDienThoai = sdt
                sv_obj.email = email
                sv_obj.diaChi = dia_chi
                if lop_obj:
                    sv_obj.maLop = lop_obj
                
                sv_obj.save() # Lưu lại xuống CSDL
            except SinhVien.DoesNotExist:
                pass
                
        return redirect(request.path)

    # ==========================================
    # PHẦN GET: LỌC VÀ HIỂN THỊ DANH SÁCH BẢNG
    # ==========================================
    # Thêm 'maSV' vào select_related để tối ưu việc lấy trạng thái tài khoản
    danh_sach_sv = SinhVien.objects.all().select_related('maLop__maKhoa', 'maSV') 
    danh_sach_khoa = Khoa.objects.all()
    danh_sach_lop = Lop.objects.all()

    loc_ngay_sinh = request.GET.get('loc_ngay_sinh', '')
    loc_khoa = request.GET.get('loc_khoa', '')
    loc_lop = request.GET.get('loc_lop', '')
    loc_ma_sv = request.GET.get('loc_ma_sv', '')
    loc_ten_sv = request.GET.get('loc_ten_sv', '')

    if loc_ngay_sinh:
        danh_sach_sv = danh_sach_sv.filter(ngaySinh=loc_ngay_sinh)
    if loc_khoa:
        danh_sach_sv = danh_sach_sv.filter(maLop__maKhoa=loc_khoa)
    if loc_lop:
        danh_sach_sv = danh_sach_sv.filter(maLop=loc_lop)
    if loc_ma_sv:
        danh_sach_sv = danh_sach_sv.filter(maSV__username__icontains=loc_ma_sv)
    if loc_ten_sv:
        danh_sach_sv = danh_sach_sv.filter(hoTen__icontains=loc_ten_sv)

    context = {
        'danh_sach_sv': danh_sach_sv,
        'danh_sach_khoa': danh_sach_khoa,
        'danh_sach_lop': danh_sach_lop,
    }
    
    return render(request, 'dashboards/admin/quan_ly_sinhvien.html', context)

def export_sinhvien_excel(request):
    # 1. Hứng các bộ lọc từ URL (để xuất đúng dữ liệu đang hiển thị)
    loc_ma_sv = request.GET.get('loc_ma_sv', '')
    loc_ten_sv = request.GET.get('loc_ten_sv', '')
    loc_khoa = request.GET.get('loc_khoa', '')
    loc_lop = request.GET.get('loc_lop', '')
    loc_ngay_sinh = request.GET.get('loc_ngay_sinh', '')

    # 2. Truy vấn dữ liệu y hệt như hàm quan_ly_sinhvien
    danh_sach = SinhVien.objects.all().select_related('maLop__maKhoa')
    
    if loc_ma_sv:
        danh_sach = danh_sach.filter(maSV__username__icontains=loc_ma_sv)
    if loc_ten_sv:
        danh_sach = danh_sach.filter(hoTen__icontains=loc_ten_sv)
    if loc_khoa:
        danh_sach = danh_sach.filter(maLop__maKhoa=loc_khoa)
    if loc_lop:
        danh_sach = danh_sach.filter(maLop=loc_lop)
    if loc_ngay_sinh:
        danh_sach = danh_sach.filter(ngaySinh=loc_ngay_sinh)

    # 3. Khởi tạo file Excel
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Danh Sách Sinh Viên"

    # Định dạng tiêu đề cột (Header)
    headers = ['STT', 'Mã SV', 'Họ Tên', 'Ngày Sinh', 'Lớp', 'Khoa']
    ws.append(headers)

    # 4. Đổ dữ liệu từ SQL vào Excel
    for i, sv in enumerate(danh_sach, start=1):
        ws.append([
            i,
            sv.maSV_id,
            sv.hoTen,
            sv.ngaySinh.strftime('%d/%m/%Y') if sv.ngaySinh else '',
            sv.maLop.tenLop if sv.maLop else '',
            sv.maLop.maKhoa.tenKhoa if (sv.maLop and sv.maLop.maKhoa) else ''
        ])

    # 5. Cấu hình để trình duyệt tự động tải file về
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = 'attachment; filename=DanhSachSinhVien.xlsx'
    wb.save(response)
    return response

def quan_ly_giangvien(request):
    if request.session.get('user_quyen') != 1: 
        return redirect('login')
    if request.method == 'POST':
        action_type = request.POST.get('action_type')
        ma_gv = request.POST.get('ma_gv')

        # 1. XỬ LÝ XÓA (ĐỔI TRẠNG THÁI)
        if action_type == 'toggle_status':
            try:
                nguoi_dung = NguoiDung.objects.get(username=ma_gv)
                nguoi_dung.trangThai = not nguoi_dung.trangThai # Đảo trạng thái (True <-> False)
                nguoi_dung.save()
            except NguoiDung.DoesNotExist:
                pass
            return redirect(request.path)

        # Hứng các dữ liệu dùng chung cho Thêm và Sửa
        ho_ten = request.POST.get('ho_ten')
        ma_khoa = request.POST.get('ma_khoa')
        ma_lop = request.POST.get('ma_lop')
        so_dien_thoai = request.POST.get('so_dien_thoai', '')
        email = request.POST.get('email', '')
        hoc_vi = request.POST.get('hoc_vi', '')
        quoc_tich = request.POST.get('quoc_tich', '')

        # Lấy Object từ CSDL
        khoa_obj = Khoa.objects.filter(maKhoa=ma_khoa).first() if ma_khoa else None
        lop_obj = Lop.objects.filter(maLop=ma_lop).first() if ma_lop else None

        # 2. XỬ LÝ THÊM MỚI
        if action_type == 'add':
            if not NguoiDung.objects.filter(username=ma_gv).exists():
                nguoi_dung_moi = NguoiDung.objects.create(
                    username=ma_gv, password=ma_gv, quyen=2, trangThai=True
                )
                GiangVien.objects.create(
                    maGV=nguoi_dung_moi, hoTen=ho_ten, maKhoa=khoa_obj, lop_chu_nhiem=lop_obj,
                    soDienThoai=so_dien_thoai, email=email, hocVi=hoc_vi, quocTich=quoc_tich
                )
                
        # 3. XỬ LÝ CẬP NHẬT (SỬA)
        elif action_type == 'edit':
            try:
                gv_obj = GiangVien.objects.get(maGV_id=ma_gv)
                gv_obj.hoTen = ho_ten
                gv_obj.soDienThoai = so_dien_thoai
                gv_obj.email = email
                gv_obj.hocVi = hoc_vi
                gv_obj.quocTich = quoc_tich
                gv_obj.maKhoa = khoa_obj
                gv_obj.lop_chu_nhiem = lop_obj # Cho phép cập nhật cả trường hợp hủy lớp chủ nhiệm
                gv_obj.save()
            except GiangVien.DoesNotExist:
                pass

        return redirect(request.path)
    danh_sach_khoa = Khoa.objects.all()
    danh_sach_lop = Lop.objects.all()

    danh_sach_gv = GiangVien.objects.all().select_related('maKhoa', 'lop_chu_nhiem', 'maGV')
    
    tu_khoa = request.GET.get('tim_kiem', '')
    if tu_khoa:
        danh_sach_gv = danh_sach_gv.filter(hoTen__icontains=tu_khoa)

    context = {
        'danh_sach_gv': danh_sach_gv,
        'danh_sach_khoa': danh_sach_khoa, # Gửi qua HTML
        'danh_sach_lop': danh_sach_lop,   # Gửi qua HTML
    }
    
    return render(request, 'dashboards/admin/quan_ly_giangvien.html', context)
# --- PHÂN HỆ GIẢNG VIÊN (Dashboards/Giangvien/) ---
def giang_vien_dashboard(request):
    if request.session.get('user_quyen') != 2: return redirect('login')
    return render(request, 'dashboards/giangvien/gv.html')

def danh_sach_lop_day(request):
    return render(request, 'dashboards/giangvien/danh_sach_lop_day.html')

def nhap_diem_lop(request):
    return render(request, 'dashboards/giangvien/nhap_diem_lop.html')

def ho_so_giang_vien(request):
    return render(request, 'dashboards/giangvien/ho_so_giang_vien.html')

def thong_ke_diem(request):
    return render(request, 'dashboards/giangvien/thong_ke_diem.html')


# --- PHÂN HỆ SINH VIÊN (Dashboards/Sinhvien/) ---
def sinh_vien_dashboard(request):
    if request.session.get('user_quyen') != 3: return redirect('login')
    return render(request, 'dashboards/sinhvien/sv.html')

def xem_ket_qua(request):
    # Khi nào làm Backend thì lấy MSSV từ session để truy vấn SQL
    return render(request, 'dashboards/sinhvien/xem_diem.html')

def lop_hoc_phan(request):
    # Sau này query SQL: SELECT * FROM LopHocPhan WHERE SinhVienID = ...
    return render(request, 'dashboards/sinhvien/lop_hoc_phan.html')

def ho_so_sinh_vien(request):
    # Sau này sếp lấy data từ session hoặc SQL đưa vào đây
    return render(request, 'dashboards/sinhvien/ho_so_sinh_vien.html')
