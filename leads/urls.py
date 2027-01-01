from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import dashboard, views
urlpatterns = [
    path("", dashboard.home, name="home"),
    path("setup/", dashboard.setup, name="setup"),
    path("login/", LoginView.as_view(template_name="login.html", redirect_authenticated_user=True), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("events/<slug:slug>/", dashboard.event, name="event"),
    path("events/<slug:slug>/leads.csv", dashboard.export, name="export"),
    path("leads/<int:pk>/reviewed/", dashboard.reviewed, name="reviewed"),
    path("e/<slug:slug>/", views.inquiry, name="inquiry"),
    path("e/<slug:slug>/qr.<str:fmt>", views.qr_code, name="qr-code"),
]

