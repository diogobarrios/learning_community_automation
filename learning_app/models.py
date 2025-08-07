from django.db import models
from django.utils import timezone

class Question(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    published_date = models.DateField()
    topic = models.CharField(max_length=100, null=True)
    description = models.TextField(blank=True)
    link = models.URLField(max_length=300, blank=True)
    replied = models.BooleanField(default=False)
    answer = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.title} ({self.topic})"
