from django.contrib import admin
from django.urls import include, path
from leads import views
urlpatterns = [path("admin/", admin.site.urls), path("health/", views.health), path("", include("leads.urls"))]

