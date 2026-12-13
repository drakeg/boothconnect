from django.db import models
class Event(models.Model):
    name = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    active = models.BooleanField(default=True)
    def __str__(self): return self.name
class Workspace(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    name = models.CharField(max_length=160)
    stable_url = models.URLField(blank=True)
    def __str__(self): return self.name
class Lead(models.Model):
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE)
    name = models.CharField(max_length=160)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed = models.BooleanField(default=False)
    class Meta:
        ordering = ["-created_at"]

