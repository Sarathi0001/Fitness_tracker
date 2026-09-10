from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string


def send_monthly_report_email(user, report):
    if not user.email:
        return False

    subject = f'Your Fitness Report - {report["month_name"]}'
    message = render_to_string('fitness/emails/monthly_report.txt', {
        'user': user,
        'report': report,
    })
    html_message = render_to_string('fitness/emails/monthly_report.html', {
        'user': user,
        'report': report,
    })

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=False,
    )
    return True
