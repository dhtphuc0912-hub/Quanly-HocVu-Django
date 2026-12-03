from django.urls import path
from accounts import views, view_huy, view_phuc, view_quynh

urlpatterns = [
    path('', view_phuc.dang_nhap, name='login'),
    path('logout/', view_phuc.dang_xuat, name='logout'),
    
    # URL Admin
    path('admin-dashboard/', view_phuc.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/khoa/', view_phuc.quan_ly_khoa, name='quan_ly_khoa'),
    path('admin-dashboard/lop/', view_phuc.quan_ly_lop, name='quan_ly_lop'),
    path('admin-dashboard/sinhvien/', view_phuc.quan_ly_sinh_vien, name='quan_ly_sinh_vien'),
    path('admin-dashboard/giangvien/', view_phuc.quan_ly_giangvien, name='quan_ly_giangvien'),
    path('admin-dashboard/monhoc/', view_phuc.quan_ly_monhoc, name='quan_ly_monhoc'),
    path('admin-dashboard/diem/', view_phuc.quan_ly_diem, name='quan_ly_diem'),
    path('admin-dashboard/api-diem-sinh-vien/', view_phuc.api_diem_sinh_vien, name='api_diem_sinh_vien'),
    path('admin-dashboard/sinhvien/export/', view_phuc.export_sinhvien_excel, name='export_sinhvien_excel'),

    
    # URL GV & SV
    path('giangvien/dashboard/', view_quynh.giang_vien_dashboard, name='danh_sach_lop_day'),
    path('giangvien/nhap-diem-lop/<str:lhp_id>/', view_quynh.nhap_diem_lop, name='nhap_diem_lop'),
    path('giangvien/xuat-excel/<str:lhp_id>/', view_quynh.xuat_excel_diem, name='xuat_excel_diem'),
    path('giangvien/ho-so-giang-vien/', view_quynh.ho_so_giang_vien, name='ho_so_giang_vien'),
    path('giangvien/thong-ke-diem/', view_quynh.thong_ke_diem, name='thong_ke_diem'),
    path('giangvien/doi-mat-khau/', view_quynh.doi_mat_khau_giang_vien, name='doi_mat_khau_giang_vien'),


    path('sinhvien/ho-so/', view_huy.ho_so_sinh_vien, name='ho_so_sinh_vien'),
    path('sinhvien/xem-ket-qua/', view_huy.ket_qua_hoc_tap, name='xem_ket_qua_hoc_tap'),
    path('sinhvien/lop-hoc/', view_huy.lop_hoc_phan, name='lop_hoc_phan'),
    path('sinhvien/doi-mat-khau/', view_huy.doi_mat_khau, name='doi_mat_khau'),
]