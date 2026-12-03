# view_huy.py
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import NguoiDung,SinhVien,Diem,LopHocPhan


def doi_mat_khau(request):
    if request.method == 'POST':
        # 1. Lấy đúng tên biến từ HTML sếp vừa gửi
        old_p = request.POST.get('old_pass')
        new_p = request.POST.get('new_pass')
        conf_p = request.POST.get('confirm_pass')

        # 2. Lấy username từ session (mã SV lúc login)
        u_name = request.session.get('username')
        
        try:
            # Tìm ông người dùng trong DB
            user = NguoiDung.objects.get(username=u_name)
            
            # --- DEBUG: Xem dữ liệu chạy vào Terminal ---
            print(f"--- ĐANG ĐỔI MK CHO: {u_name} ---")
            print(f"MK cũ nhập: {old_p} | MK trong DB: {user.password}")

            # 3. Các bước kiểm tra logic
            if user.password != old_p:
                messages.error(request, "Mật khẩu hiện tại không đúng!")
            elif new_p != conf_p:
                messages.error(request, "Xác nhận mật khẩu mới không khớp!")
            elif len(new_p) < 8:
                messages.error(request, "Mật khẩu mới phải từ 8 ký tự trở lên!")
            else:
                # 4. Lưu vào SQL Server
                user.password = new_p
                user.save()
                messages.success(request, "Đổi mật khẩu thành công!")
                request.session.flush()
                return redirect('login')
                
        except NguoiDung.DoesNotExist:
            messages.error(request, "Lỗi: Không tìm thấy tài khoản sinh viên.")

    # Sau khi xử lý xong, quay lại trang hồ sơ
    return redirect('ho_so_sinh_vien')

def ho_so_sinh_vien(request):
    ma_so = request.session.get('username') 
    try:
        student = SinhVien.objects.select_related('maLop', 'maLop__maKhoa').get(maSV=ma_so)
    except SinhVien.DoesNotExist:
        student = None
    return render(request, 'dashboards/sinhvien/ho_so_sinh_vien.html', {'sv': student})

from django.db.models import Sum, Avg, F
from .models import Diem, LopHocPhan, SinhVien

def ket_qua_hoc_tap(request):
    ma_so = request.session.get('username')
    ds_diem = Diem.objects.filter(maSV=ma_so).select_related('maLHP__maMon')

    tong_diem_he_10 = 0.0
    tong_tc_dk = 0
    tong_tc_dat = 0

    for d in ds_diem:
        tc = d.maLHP.maMon.soTinChi or 0
        tong_tc_dk += tc

        if d.diemTongKet is not None:
            diem = float(d.diemTongKet)
            if diem >= 4.0:
                tong_tc_dat += tc
            tong_diem_he_10 += diem * tc

    gpa = round(tong_diem_he_10 / tong_tc_dk, 2) if tong_tc_dk > 0 else 0

    if gpa >= 8.0:
        xep_loai = "GIỎI"
    elif gpa >= 6.5:
        xep_loai = "KHÁ"
    elif gpa >= 5.0:
        xep_loai = "TRUNG BÌNH"
    else:
        xep_loai = "YẾU"

    return render(request, 'dashboards/sinhvien/ket_qua_hoc_tap.html', {
        'ds_diem': ds_diem,
        'gpa': gpa,
        'tong_tc_dat': tong_tc_dat,
        'tong_tc_dk': tong_tc_dk,
        'xep_loai': xep_loai,
    })

from django.shortcuts import render
from .models import LopHocPhan, SinhVien

def lop_hoc_phan(request):
    ma_so = request.session.get('username')

    try:
        sv = SinhVien.objects.select_related('maLop').get(maSV=ma_so)
        ds_lhp = LopHocPhan.objects.filter(
            maLop=sv.maLop,
            trangThai=True
        ).select_related('maMon', 'maGV')
        soluong = ds_lhp.count()

    except SinhVien.DoesNotExist:
        ds_lhp = []
        soluong = 0

    return render(request, 'dashboards/sinhvien/lop_hoc_phan.html', {
        'ds_lhp': ds_lhp,
        'soluong': soluong,
    })