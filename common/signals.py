from django.db.models.signals import post_save
from django.dispatch import receiver

from apis.models import API
from billing.models import Subscription, Payment
from common.services.email_service import send_email


@receiver(post_save, sender=API)
def notify_api_status_change(sender, instance, **kwargs):
    if instance.status == "PUBLISHED":
        send_email(
            to=instance.owner.email,
            subject="Your API has been approved!",
            html=f"<p>Congratulations! Your API <strong>{instance.name}</strong> is now live on the marketplace.</p>",
        )
    elif instance.status == "REJECTED":
        send_email(
            to=instance.owner.email,
            subject="API Review Update",
            html=f"<p>Your API <strong>{instance.name}</strong> was not approved. Please review and resubmit.</p>",
        )


@receiver(post_save, sender=Subscription)
def notify_subscription_created(sender, instance, created, **kwargs):
    if created:
        send_email(
            to=instance.user.email,
            subject=f"Subscribed to {instance.api.name}",
            html=f"<p>You are now subscribed to <strong>{instance.api.name}</strong> ({instance.plan} plan).</p>",
        )


@receiver(post_save, sender=Payment)
def notify_payment_success(sender, instance, created, **kwargs):
    if created and instance.status == "success":
        send_email(
            to=instance.user.email,
            subject="Payment Received",
            html=f"<p>Thank you! We received your payment of ${instance.amount / 100:.2f}.</p>",
        )