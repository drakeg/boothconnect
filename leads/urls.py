from django.urls import path
from . import views
urlpatterns = [
    path("e/<slug:slug>/", views.inquiry, name="inquiry"),
    path("e/<slug:slug>/qr.<str:fmt>", views.qr_code, name="qr-code"),
]

