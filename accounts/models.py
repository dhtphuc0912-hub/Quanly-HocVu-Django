from django.db import models

class NguoiDung(models.Model):
    id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=255)
    quyen = models.IntegerField()
    trangThai = models.BooleanField(default=True)
    ngayTao = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'NguoiDung'


class Khoa(models.Model):
    maKhoa = models.CharField(primary_key=True, max_length=20)
    tenKhoa = models.CharField(max_length=100)
    dienThoai = models.CharField(max_length=20, null=True, blank=True)
    trangThai = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = 'Khoa'


class Lop(models.Model):
    maLop = models.CharField(primary_key=True, max_length=20)
    tenLop = models.CharField(max_length=100)
    maKhoa = models.ForeignKey(Khoa, models.DO_NOTHING, db_column='maKhoa')
    trangThai = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = 'Lop'


class SinhVien(models.Model):
    maSV = models.OneToOneField(
        NguoiDung,
        models.DO_NOTHING,
        db_column='maSV',
        primary_key=True,
        to_field='username'
    )
    hoTen = models.CharField(max_length=100)
    ngaySinh = models.DateField(null=True, blank=True)
    gioiTinh = models.CharField(max_length=10, null=True, blank=True)
    diaChi = models.CharField(max_length=255, null=True, blank=True)
    email = models.CharField(max_length=100, null=True, blank=True)
    soDienThoai = models.CharField(max_length=15, null=True, blank=True)
    soCMND = models.CharField(max_length=20, null=True, blank=True)
    maLop = models.ForeignKey(Lop, models.DO_NOTHING, db_column='maLop')
    trangThai = models.BooleanField(default=True)
    ngayTao = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'SinhVien'


class GiangVien(models.Model):
    maGV = models.OneToOneField(
        NguoiDung,
        models.DO_NOTHING,
        db_column='maGV',
        primary_key=True,
        to_field='username'
    )
    hoTen = models.CharField(max_length=100)
    email = models.CharField(max_length=100, null=True, blank=True)
    soDienThoai = models.CharField(max_length=15, null=True, blank=True)
    hocVi = models.CharField(max_length=50, null=True, blank=True)
    quocTich = models.CharField(max_length=50, null=True, blank=True)
    maKhoa = models.ForeignKey(Khoa, models.DO_NOTHING, db_column='maKhoa')
    lop_chu_nhiem = models.ForeignKey(
        Lop,
        models.DO_NOTHING,
        db_column='maLopChuNhiem',
        null=True,
        blank=True
    )
    trangThai = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = 'GiangVien'


class MonHoc(models.Model):
    maMon = models.CharField(primary_key=True, max_length=20)
    tenMon = models.CharField(max_length=100)
    soTinChi = models.IntegerField()
    maKhoa = models.ForeignKey(Khoa, models.DO_NOTHING, db_column='maKhoa')
    trangThai = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = 'MonHoc'


class LopHocPhan(models.Model):
    maLHP = models.CharField(primary_key=True, max_length=20)
    maMon = models.ForeignKey(MonHoc, models.DO_NOTHING, db_column='maMon')
    maGV = models.ForeignKey(GiangVien, models.DO_NOTHING, db_column='maGV')
    maLop = models.ForeignKey(Lop, models.DO_NOTHING, db_column='maLop')
    hocKy = models.IntegerField()
    namHoc = models.CharField(max_length=20)
    daKhoaDiem = models.BooleanField(default=False)
    trangThai = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = 'LopHocPhan'


class Diem(models.Model):
    id = models.AutoField(primary_key=True)
    maSV = models.ForeignKey(SinhVien, models.DO_NOTHING, db_column='maSV')
    maLHP = models.ForeignKey(LopHocPhan, models.DO_NOTHING, db_column='maLHP')
    diemChuyenCan = models.FloatField(null=True, blank=True)
    diemKiemTra = models.FloatField(null=True, blank=True)
    diemGiuaKy = models.FloatField(null=True, blank=True)
    diemThi = models.FloatField(null=True, blank=True)
    diemTongKet = models.FloatField(null=True, blank=True)
    ngayCapNhat = models.DateTimeField(auto_now=True)
    nguoiCapNhat = models.CharField(max_length=50, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'Diem'
        unique_together = (('maSV', 'maLHP'),)