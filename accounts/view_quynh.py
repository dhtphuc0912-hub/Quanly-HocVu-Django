from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponse
import openpyxl

# Gom toàn bộ model vào 1 dòng import
from .models import NguoiDung, SinhVien, Diem, LopHocPhan, GiangVien


from . import view_phuc
def giang_vien_dashboard(request):
    # 1. Lấy mã giảng viên từ Session
    ma_gv_logged = request.session.get('username')
    if not ma_gv_logged:
        ma_gv_logged = 'gv_hung' # Dùng tạm để test

    # 2. Truy vấn thông tin Giảng viên
    try:
        gv_info = GiangVien.objects.get(pk=ma_gv_logged)
        ten_giang_vien = f"{getattr(gv_info, 'hocVi', '')} {getattr(gv_info, 'hoTen', '')}".strip()
    except GiangVien.DoesNotExist:
        gv_info = None
        ten_giang_vien = "Giảng viên (Chưa xác định)"

    # 3. LẤY THÔNG TIN LỌC TỪ THANH ĐỊA CHỈ (URL)
    # Ví dụ khi người dùng bấm Lọc, URL sẽ là: ?hoc_ky=HK1_2526
    hoc_ky_duoc_chon = request.GET.get('hoc_ky', 'HK2_2526') # Mặc định lấy HK2 nếu mới vào web

    # 4. Truy vấn danh sách Lớp học phần
    classes_data = []
    if gv_info:
        # Lọc cơ bản: Chỉ lấy lớp của giảng viên này
        danh_sach_lhp = LopHocPhan.objects.filter(maGV=gv_info)
        
        # --- LOGIC LỌC THEO HỌC KỲ ---
        # LƯU Ý: Nếu trong Model LopHocPhan của bạn có trường lưu học kỳ (VD: ten_truong_hoc_ky), 
        # bạn hãy xóa dấu # ở dòng dưới và thay tên trường vào nhé:
        
        # danh_sach_lhp = danh_sach_lhp.filter(hocKy=hoc_ky_duoc_chon) 
        
        # ------------------------------

        for lhp in danh_sach_lhp:
            # Đếm sĩ số
            si_so_sv = SinhVien.objects.filter(maLop=lhp.maLop).count() if hasattr(lhp, 'maLop') and lhp.maLop else 0
            
            # Lấy lịch học và phòng học (nếu database của bạn có)
            lich_hoc = getattr(lhp, 'lichHoc', 'Chưa cập nhật')
            phong_hoc = f" | Phòng {getattr(lhp, 'phongHoc', '')}" if getattr(lhp, 'phongHoc', None) else ""

            classes_data.append({
                'ma_lhp': lhp.pk,
                'ten_mon': lhp.maMon.tenMon if hasattr(lhp, 'maMon') and lhp.maMon else "Chưa rõ môn",
                'ma_lop': lhp.maLop.pk if hasattr(lhp, 'maLop') and lhp.maLop else "Chưa rõ lớp",
                'si_so': si_so_sv,
                'da_khoa': getattr(lhp, 'daKhoaDiem', False),
                'lich_hoc_day_du': f"{lich_hoc}{phong_hoc}" # Nối chuỗi lịch học và phòng
            })

    # 5. Đẩy ra HTML
    context = {
        'ten_giang_vien': ten_giang_vien,
        'classes': classes_data,
        'hoc_ky_hien_tai': hoc_ky_duoc_chon # Truyền ngược lại HTML để select box hiển thị đúng cái đang chọn
    }
    
    return render(request, 'dashboards/giangvien/danh_sach_lop_day.html', context)


def nhap_diem_lop(request, lhp_id):
    # 1. Lấy thông tin Lớp Học Phần
    lhp = get_object_or_404(LopHocPhan, pk=lhp_id)
    
    # 2. XỬ LÝ LẤY DANH SÁCH & TÌM KIẾM (Phần GET)
    # Khai báo danh sách gốc trước
    danh_sach_diem = Diem.objects.filter(
        maLHP=lhp, 
        maSV__maLop=lhp.maLop # CHÌA KHÓA: Bắt buộc sinh viên phải thuộc lớp CDTH24A (hoặc lớp mà LHP này quản lý)
    ).select_related('maSV')
    
    # Hứng từ khóa từ thanh Search (name="tim_kiem")
    query = request.GET.get('tim_kiem', '').strip()
    
    # Nếu giảng viên gõ MSSV thì tiến hành lọc
    if query:
        danh_sach_diem = danh_sach_diem.filter(maSV__maSV__username__icontains=query)
    
    # 3. XỬ LÝ LƯU ĐIỂM (Phần POST)
    if request.method == 'POST':
        danh_sach_ma_sv = request.POST.getlist('maSV[]')
        danh_sach_cc = request.POST.getlist('cc[]')
        danh_sach_kt = request.POST.getlist('kt[]')
        danh_sach_gk = request.POST.getlist('gk[]')
        danh_sach_thi = request.POST.getlist('thi[]')

        for i in range(len(danh_sach_ma_sv)):
            mssv = danh_sach_ma_sv[i]
            # Truy vấn đúng dòng điểm của sinh viên trong lớp học phần này
            diem_record = Diem.objects.filter(maLHP=lhp, maSV_id=mssv).first()
            
            if diem_record:
                # Ép kiểu dữ liệu an toàn
                try: cc = float(danh_sach_cc[i]) if danh_sach_cc[i].strip() else None
                except: cc = None
                
                try: kt = float(danh_sach_kt[i]) if danh_sach_kt[i].strip() else None
                except: kt = None
                
                try: gk = float(danh_sach_gk[i]) if danh_sach_gk[i].strip() else None
                except: gk = None
                
                try: thi = float(danh_sach_thi[i]) if danh_sach_thi[i].strip() else None
                except: thi = None

                # Gán điểm thành phần
                diem_record.diemChuyenCan = cc
                diem_record.diemKiemTra = kt
                diem_record.diemGiuaKy = gk
                diem_record.diemThi = thi

                # Tự động tính điểm tổng kết (Công thức Cao Thắng)
                if None not in [cc, kt, gk, thi]:
                    dqt = (kt + (gk * 2)) / 3
                    tk = (cc * 0.1) + (dqt * 0.4) + (thi * 0.5)
                    diem_record.diemTongKet = round(tk, 1)
                else:
                    diem_record.diemTongKet = None

                diem_record.save()
        
        messages.success(request, f"Đã lưu bảng điểm lớp {lhp_id} thành công!")
        return redirect('nhap_diem_lop', lhp_id=lhp_id)

    # 4. TRUYỀN DỮ LIỆU RA GIAO DIỆN
    context = {
        'lhp': lhp,
        'danh_sach_diem': danh_sach_diem,
        'si_so': danh_sach_diem.count(),
        'query': query,
    }
    return render(request, 'dashboards/giangvien/nhap_diem_lop.html', context)

def ho_so_giang_vien(request):
    # 1. Kiểm tra đăng nhập
    ma_gv_session = request.session.get('username')
    if not ma_gv_session:
        messages.warning(request, "Vui lòng đăng nhập để xem hồ sơ.")
        return redirect('login')

    # 2. Lấy thông tin Giảng viên hiển thị ra giao diện
    try:
        giang_vien = GiangVien.objects.get(maGV=ma_gv_session)
    except GiangVien.DoesNotExist:
        messages.error(request, "Không tìm thấy hồ sơ giảng viên trong hệ thống.")
        return redirect('login')

    # 3. Xử lý Cập nhật thông tin cá nhân (Chỉ xử lý phần Profile)
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'update_profile':
            email_moi = request.POST.get('email', '')
            sdt_moi = request.POST.get('soDienThoai', '')
            
            giang_vien.email = email_moi.strip() if email_moi.strip() else None
            giang_vien.soDienThoai = sdt_moi.strip() if sdt_moi.strip() else None
            giang_vien.save()
            
            messages.success(request, 'Đã cập nhật thông tin Email và Số điện thoại thành công!')
            return redirect('ho_so_giang_vien')

    # 4. Nếu là GET request, render giao diện hồ sơ
    context = {
        'giang_vien': giang_vien
    }
    return render(request, 'dashboards/giangvien/ho_so_giang_vien.html', context)


def doi_mat_khau_giang_vien(request):
    if request.method == 'POST':
        # Lấy dữ liệu người dùng nhập từ Form (giữ nguyên name cũ của bạn)
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        # Lấy username từ session
        ma_gv_session = request.session.get('username')
        if not ma_gv_session:
            return redirect('login')

        try:
            # Truy xuất tài khoản
            user_account = NguoiDung.objects.get(username=ma_gv_session)
            
            # Kiểm tra các điều kiện (Đã bổ sung rule 8 ký tự như sinh viên)
            if user_account.password != old_password:
                messages.error(request, 'Thất bại: Mật khẩu hiện tại không chính xác!')
            elif new_password != confirm_password:
                messages.error(request, 'Thất bại: Mật khẩu mới và Nhập lại mật khẩu không khớp!')
            elif len(new_password) < 8:
                messages.error(request, 'Thất bại: Mật khẩu mới phải từ 8 ký tự trở lên!')
            else:
                # Vượt qua mọi rào cản -> Lưu mật khẩu
                user_account.password = new_password
                user_account.save()
                messages.success(request, 'Đổi mật khẩu thành công! Vui lòng sử dụng mật khẩu mới để đăng nhập lại.')
                request.session.flush() 
                return redirect('login')
        except NguoiDung.DoesNotExist:
            messages.error(request, 'Lỗi hệ thống: Không tìm thấy tài khoản.')
    return redirect('ho_so_giang_vien')

    
def thong_ke_diem(request):
    # 1. Lấy thông tin Giảng viên
    ma_gv_logged = request.session.get('username')
    if not ma_gv_logged:
        ma_gv_logged = 'gv_hung' # Dùng tạm để test
        
    try:
        gv_info = GiangVien.objects.get(pk=ma_gv_logged)
    except GiangVien.DoesNotExist:
        gv_info = None

    # 2. Lấy danh sách Lớp học phần của Giảng viên này để đổ vào Select Box
    danh_sach_lhp = LopHocPhan.objects.filter(maGV=gv_info) if gv_info else []

    # 3. Lấy lớp được chọn từ Form (Mặc định lấy lớp đầu tiên nếu mới vào trang)
    lhp_chon = request.GET.get('ma_lhp')
    if not lhp_chon and danh_sach_lhp:
        lhp_chon = str(danh_sach_lhp[0].pk)

    # 4. KHỞI TẠO BIẾN THỐNG KÊ (Mặc định bằng 0)
    stats = {'si_so': 0, 'dat': 0, 'rot': 0, 'ti_le_qua': 0.0}
    chart_data = [0, 0, 0, 0] # Tương ứng: [Giỏi, Khá, TB, Rớt]
    top_sv = []

    # 5. XỬ LÝ TÍNH TOÁN NẾU CÓ CHỌN LỚP
    if lhp_chon:
        # BƯỚC QUAN TRỌNG: Lấy đối tượng LHP để biết nó quản lý lớp hành chính nào
        lhp_obj = LopHocPhan.objects.filter(pk=lhp_chon).first()
        
        if lhp_obj:
            # ÉP ĐIỀU KIỆN LỌC: Vừa đúng LHP, vừa đúng Lớp hành chính
            # Thêm select_related('maSV') để lát nữa in tên Top 5 SV web không bị chậm
            danh_sach_diem = Diem.objects.filter(
                maLHP=lhp_chon,
                maSV__maLop=lhp_obj.maLop  # <-- "Chốt chặn" sinh viên ngoại lai nằm ở đây
            ).select_related('maSV')
            
            stats['si_so'] = danh_sach_diem.count()
            
            if stats['si_so'] > 0:
                for d in danh_sach_diem:
                    tk = d.diemTongKet
                    
                    if tk is not None:
                        if tk >= 4.0:
                            stats['dat'] += 1
                            if tk >= 8.0: chart_data[0] += 1
                            elif tk >= 7.0: chart_data[1] += 1
                            else: chart_data[2] += 1
                        else:
                            stats['rot'] += 1
                            chart_data[3] += 1
                    else:
                        stats['rot'] += 1
                        chart_data[3] += 1

                stats['ti_le_qua'] = round((stats['dat'] / stats['si_so']) * 100, 1)
                
                # 6. Lấy TOP 5 Sinh viên điểm cao nhất (Đã xóa code bị lặp của sếp)
                top_sv = danh_sach_diem.filter(diemTongKet__isnull=False).order_by('-diemTongKet')[:5]

    # Đóng gói dữ liệu gửi ra HTML
    context = {
        'danh_sach_lhp': danh_sach_lhp,
        'lhp_chon': lhp_chon,
        'stats': stats,
        'chart_data': chart_data,
        'top_sv': top_sv
    }
    
    return render(request, 'dashboards/giangvien/thong_ke_diem.html', context)
import openpyxl
from django.http import HttpResponse
from .models import Diem, LopHocPhan # Nhớ kiểm tra lại đường dẫn import cho đúng

def xuat_excel_diem(request, lhp_id):
    # 1. Lấy thông tin lớp học phần
    lhp = LopHocPhan.objects.get(pk=lhp_id)
    
    # Lấy danh sách điểm của lớp này
    danh_sach_diem = Diem.objects.filter(maLHP=lhp).select_related('maSV')

    # 2. Khởi tạo một file Excel ảo trong bộ nhớ
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = f"Bang_Diem_{lhp_id}"

    # 3. Tạo dòng tiêu đề (Dòng đầu tiên trong Excel)
    headers = ['STT', 'MSSV', 'Họ Tên Sinh Viên', 'CC (10%)', 'KT (H1)', 'GK (H2)', 'Thi (50%)', 'Tổng kết']
    sheet.append(headers)

    # 4. Đổ dữ liệu từ Database vào từng dòng Excel
    for index, diem in enumerate(danh_sach_diem, start=1):
        sheet.append([
            index,
            diem.maSV.pk,
            diem.maSV.hoTen, # Giả sử tên cột trong model SinhVien là hoTen
            diem.diemChuyenCan if diem.diemChuyenCan is not None else '',
            diem.diemKiemTra if diem.diemKiemTra is not None else '',
            diem.diemGiuaKy if diem.diemGiuaKy is not None else '',
            diem.diemThi if diem.diemThi is not None else '',
            diem.diemTongKet if diem.diemTongKet is not None else '',
        ])

    # 5. Đóng gói file Excel và gửi về cho người dùng tải xuống
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=Danh_Sach_Diem_LHP_{lhp_id}.xlsx'
    
    workbook.save(response)
    
    return response