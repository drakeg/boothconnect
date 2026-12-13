from django.http import Http404, HttpResponse, JsonResponse
from django.urls import reverse
from django.shortcuts import get_object_or_404, render
from .models import Event, Lead, Workspace
def health(request): return JsonResponse({"status":"ok"})
def inquiry(request, slug):
    event = get_object_or_404(Event, slug=slug, active=True)
    workspace = Workspace.objects.filter(event=event).first()
    if request.method == "POST" and workspace:
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        if name and email:
            Lead.objects.create(workspace=workspace, name=name, email=email, phone=request.POST.get("phone", "").strip(), message=request.POST.get("message", "").strip())
            return HttpResponse("Thanks — your inquiry was recorded.")
    return render(request, "inquiry.html", {"event": event, "workspace": workspace})

def qr_code(request, slug, fmt):
    event = get_object_or_404(Event, slug=slug, active=True)
    workspace = Workspace.objects.filter(event=event).first()
    target = (workspace.stable_url if workspace and workspace.stable_url else request.build_absolute_uri(reverse("inquiry", kwargs={"slug": event.slug})))
    if fmt == "svg":
        import qrcode
        from qrcode.image.svg import SvgPathImage
        image = qrcode.make(target, image_factory=SvgPathImage)
        response = HttpResponse(content_type="image/svg+xml")
        image.save(response, "SVG")
        return response
    if fmt != "png":
        raise Http404("Unsupported QR format")
    import qrcode
    from io import BytesIO
    image = qrcode.make(target)
    stream = BytesIO()
    image.save(stream, format="PNG")
    return HttpResponse(stream.getvalue(), content_type="image/png")

