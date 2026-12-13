from django.db import migrations, models
import django.db.models.deletion
class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(name="Event", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("name", models.CharField(max_length=160)), ("slug", models.SlugField(unique=True)), ("active", models.BooleanField(default=True))]),
        migrations.CreateModel(name="Workspace", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("name", models.CharField(max_length=160)), ("stable_url", models.URLField(blank=True)), ("event", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="leads.event"))]),
        migrations.CreateModel(name="Lead", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("name", models.CharField(max_length=160)), ("email", models.EmailField(max_length=254)), ("phone", models.CharField(blank=True, max_length=40)), ("message", models.TextField(blank=True)), ("created_at", models.DateTimeField(auto_now_add=True)), ("reviewed", models.BooleanField(default=False)), ("workspace", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="leads.workspace"))]),
    ]
