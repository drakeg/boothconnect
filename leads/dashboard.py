"""Owner setup and the booth team's pages."""
import csv
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.forms import BaseUserCreationForm
from django.contrib.auth.decorators import user_passes_test
from django import forms
from django.db import connection, transaction
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify
from django.views.decorators.http import require_POST
from .models import Event, Lead, Workspace

staff_only = user_passes_test(lambda u: u.is_active and u.is_staff)


class OwnerForm(BaseUserCreationForm):
    email = forms.EmailField(max_length=150, label="Email")

    class Meta:
        model = get_user_model()
        fields = ("email",)


class EventForm(forms.Form):
    name = forms.CharField(max_length=160, label="Event name")
    booth = forms.CharField(max_length=160, label="Booth or business name")


def setup(request):
    """Create the owner. Open only until the first account exists."""
    if settings.DATABASE_MISSING:
        return render(request, "no_database.html", status=503)
    users = get_user_model().objects
    if users.exists():
        return redirect("login")
    form = OwnerForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            if connection.vendor == "postgresql":  # two people submitting at once: one wins
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_xact_lock(8097)")
            if users.exists():
                return redirect("login")
            email = form.cleaned_data["email"].lower()
            owner = users.create_superuser(username=email, email=email, password=form.cleaned_data["password1"])
        login(request, owner)
        return redirect("home")
    return render(request, "setup.html", {"form": form})


def home(request):
    if settings.DATABASE_MISSING:
        return render(request, "no_database.html", status=503)
    if not request.user.is_authenticated:
        return redirect("login" if get_user_model().objects.exists() else "setup")
    return events(request)


@staff_only
def events(request):
    form = EventForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        base = slugify(form.cleaned_data["name"])[:40] or "event"
        slug, n = base, 2
        while Event.objects.filter(slug=slug).exists():
            slug, n = f"{base}-{n}", n + 1
        host = settings.PUBLIC_HOST
        origin = f"https://{host}" if host else request.build_absolute_uri("/").rstrip("/")
        with transaction.atomic():
            created = Event.objects.create(name=form.cleaned_data["name"], slug=slug)
            Workspace.objects.create(event=created, name=form.cleaned_data["booth"], stable_url=f"{origin}/e/{slug}/")
        return redirect("event", slug=slug)
    rows = Event.objects.annotate(total=Count("workspace__lead"), new=Count("workspace__lead", filter=Q(workspace__lead__reviewed=False))).order_by("-pk")
    return render(request, "home.html", {"form": form, "events": rows})


@staff_only
def event(request, slug):
    item = get_object_or_404(Event, slug=slug)
    if request.method == "POST":
        item.active = not item.active
        item.save(update_fields=["active"])
        messages.success(request, "The form is open." if item.active else "The form is closed.")
        return redirect("event", slug=slug)
    return render(request, "event.html", {"event": item, "workspace": item.workspace_set.first(), "leads": Lead.objects.filter(workspace__event=item)})


@staff_only
@require_POST
def reviewed(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    lead.reviewed = not lead.reviewed
    lead.save(update_fields=["reviewed"])
    return redirect("event", slug=lead.workspace.event.slug)


def safe_cell(value):
    """Visitors type these values; stop spreadsheets from running them as formulas."""
    value = str(value)
    return "'" + value if value.lstrip()[:1] in ("=", "+", "-", "@") or value[:1] in ("\t", "\r") else value


@staff_only
def export(request, slug):
    item = get_object_or_404(Event, slug=slug)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{item.slug}-leads.csv"'
    response.write("\ufeff")
    out = csv.writer(response)
    out.writerow(["Name", "Email", "Phone", "Message", "Received (UTC)", "Reviewed"])
    for lead in Lead.objects.filter(workspace__event=item):
        out.writerow([safe_cell(v) for v in (lead.name, lead.email, lead.phone, lead.message)] + [lead.created_at.strftime("%Y-%m-%d %H:%M"), "yes" if lead.reviewed else "no"])
    return response
