from django.contrib import admin
from .models import Event, Workspace, Lead
admin.site.register([Event, Workspace, Lead])

