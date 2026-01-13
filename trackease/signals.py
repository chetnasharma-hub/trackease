

from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Courier


def send_status_email(courier, is_new=False):
    subject = ("Courier Created"
        if is_new
        else f"Courier Status Updated: {courier.status.title()}"
    )

    message = f"""Hello {courier.sender.sender_name},
    Your courier ({courier.courier_ref_id}) has been updated.
    Current Status: {courier.status.title()}
    Delivery Type: {courier.delivery_type.title()}
    Current Location: {courier.current_location}
    Thank you for using TrackEase"""

    recipient_email = courier.sender.sender_contact 

    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [recipient_email], fail_silently=True,)


@receiver(pre_save, sender=Courier)
def courier_pre_save(sender, instance, **kwargs):
    if instance.pk:
        old_instance = Courier.objects.get(pk=instance.pk)
        instance._old_status = old_instance.status
    else:
        instance._old_status = None


@receiver(post_save, sender=Courier)
def courier_post_save(sender, instance, created, **kwargs):
    if created:
        send_status_email(instance, is_new=True)
        return

    old_status = getattr(instance, "_old_status", None)

    if old_status != instance.status:
        send_status_email(instance)
