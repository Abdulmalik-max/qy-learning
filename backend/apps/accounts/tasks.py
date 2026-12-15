from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail


@shared_task(name="accounts.send_password_reset_email")
def send_password_reset_email(
    email: str,
    first_name: str,
    reset_url: str,
    language: str = "ar",
) -> None:
    """Send password reset instructions asynchronously via Celery."""
    if language == "ar":
        subject = "إعادة تعيين كلمة المرور — qy-learning"
        message = (
            f"مرحباً {first_name}،\n\n"
            "تلقينا طلباً لإعادة تعيين كلمة المرور الخاصة بحسابك في qy-learning.\n"
            f"استخدم الرابط التالي لإكمال العملية:\n{reset_url}\n\n"
            "إذا لم تطلب ذلك، يمكنك تجاهل هذه الرسالة بأمان."
        )
    else:
        subject = "Reset your password — qy-learning"
        message = (
            f"Hello {first_name},\n\n"
            "We received a request to reset your qy-learning password.\n"
            f"Use the link below to set a new password:\n{reset_url}\n\n"
            "If you did not request this, you can safely ignore this email."
        )

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        fail_silently=False,
    )