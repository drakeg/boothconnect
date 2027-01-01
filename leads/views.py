from django.http import Http404, HttpResponse, JsonResponse
from django.urls import reverse
from django.shortcuts import get_object_or_404, render
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from .models import Event, Lead, Workspace
def health(request): return JsonResponse({"status":"ok"})
def inquiry(request, slug):
    event = get_object_or_404(Event, slug=slug, active=True)
    workspace = Workspace.objects.filter(event=event).first()
    form_data = request.POST if request.method == "POST" else None
    error = None
    if request.method == "POST" and workspace:
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        try:
            validate_email(email)
        except ValidationError:
            error = "Enter a valid email address."
        if not name:
            error = error or "Enter your name."
        if request.POST.get("website"):  # hidden from people; only bots fill it in
            return render(request, "thanks.html", {"event": event})
        if name and email and not error:
            Lead.objects.create(workspace=workspace, name=name[:160], email=email, phone=request.POST.get("phone", "").strip()[:40], message=request.POST.get("message", "").strip())
            return render(request, "thanks.html", {"event": event})
    return render(request, "inquiry.html", {"event": event, "workspace": workspace, "form_data": form_data, "email_error": error})

def qr_code(request, slug, fmt):
    event = get_object_or_404(Event, slug=slug, active=True)
    workspace = Workspace.objects.filter(event=event).first()
    if not workspace or not workspace.stable_url:
        return HttpResponse("A stable URL must be configured before generating a QR code.", status=400)
    target = workspace.stable_url
    import segno
    qr = segno.make(target)
    if fmt == "svg":
        from io import BytesIO
        stream = BytesIO()
        qr.save(stream, kind="svg")
        response = HttpResponse(stream.getvalue(), content_type="image/svg+xml")
        return response
    if fmt != "png":
        raise Http404("Unsupported QR format")
    from io import BytesIO
    stream = BytesIO()
    qr.save(stream, kind="png", scale=28)
    return HttpResponse(stream.getvalue(), content_type="image/png")

