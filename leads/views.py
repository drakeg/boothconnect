from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from .models import Event, Lead, Workspace
def health(request): return JsonResponse({"status":"ok"})
def inquiry(request, slug):
    event = get_object_or_404(Event, slug=slug, active=True)
    workspace = Workspace.objects.filter(event=event).first()
    if request.method == "POST" and workspace:
        Lead.objects.create(workspace=workspace, name=request.POST.get("name", "").strip(), email=request.POST.get("email", "").strip(), phone=request.POST.get("phone", "").strip(), message=request.POST.get("message", "").strip())
        return HttpResponse("Thanks — your inquiry was recorded.")
    return render(request, "inquiry.html", {"event": event, "workspace": workspace})

