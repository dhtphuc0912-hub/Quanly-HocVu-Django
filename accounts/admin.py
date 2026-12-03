from django.contrib import admin
from .models import NguoiDung # Nhớ thay NguoiDung bằng tên class model của bạn nếu nó khác

admin.site.register(NguoiDung)
