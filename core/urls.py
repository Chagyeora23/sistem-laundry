from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("daftar-member/", views.member_register, name="member_register"),
    path("pesanan/<str:code>/", views.order_detail_public, name="order_detail_public"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/pesanan-baru/", views.offline_order, name="offline_order"),
    path("dashboard/pesanan/<str:code>/", views.order_detail, name="order_detail"),
    path("dashboard/pesanan/<str:code>/status/", views.update_status, name="update_status"),
    path("dashboard/pesanan/<str:code>/bayar/", views.confirm_payment, name="confirm_payment"),
    path("dashboard/laporan/", views.report, name="report"),
]
