from django.db import models
from accounts.models import User
from apis.models import API

class Subscription(models.Model):
    PLAN_CHOICES = (
        ("FREE", "Free"),
        ("PREMIUM", "Premium"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    api = models.ForeignKey(API, on_delete=models.CASCADE)
    plan = models.CharField(max_length=10, choices=PLAN_CHOICES)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE)
    amount = models.IntegerField()
    status = models.CharField(max_length=20)  # success / failed
    created_at = models.DateTimeField(auto_now_add=True)
