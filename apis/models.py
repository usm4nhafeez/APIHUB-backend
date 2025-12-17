# apis/models.py
from django.db import models
from accounts.models import User

class API(models.Model):
    STATUS_CHOICES = (
        ("DRAFT", "Draft"),
        ("PENDING", "Pending"),
        ("PUBLISHED", "Published"),
        ("REJECTED", "Rejected"),
    )

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    base_url = models.URLField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="DRAFT")
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class APIEndpoint(models.Model):
    api = models.ForeignKey(API, on_delete=models.CASCADE, related_name="endpoints")
    path = models.CharField(max_length=255)
    method = models.CharField(max_length=10)
    description = models.TextField(blank=True)


class APIKey(models.Model):
    api = models.ForeignKey(API, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    key = models.CharField(max_length=64, unique=True)
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
