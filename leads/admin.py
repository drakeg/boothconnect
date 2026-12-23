from django.contrib import admin, messages
from .models import Event, Workspace, Lead
@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = ("name", "event", "stable_url")
    def changelist_view(self, request, extra_context=None):
        if Workspace.objects.filter(stable_url="").exists():
            self.message_user(request, "Warning: one or more workspaces have no stable URL; QR generation is disabled for them.", messages.WARNING)
        return super().changelist_view(request, extra_context)

admin.site.register([Event, Lead])

