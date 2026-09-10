from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone

from fitness.email_utils import send_monthly_report_email
from fitness.report_utils import build_monthly_report


class Command(BaseCommand):
    help = 'Send monthly fitness report emails to all active users'

    def add_arguments(self, parser):
        parser.add_argument('--year', type=int, help='Report year (default: current year)')
        parser.add_argument('--month', type=int, help='Report month (default: current month)')
        parser.add_argument('--user', type=str, help='Send to one username only')

    def handle(self, *args, **options):
        today = timezone.localdate()
        year = options['year'] or today.year
        month = options['month'] or today.month

        users = User.objects.filter(is_active=True).exclude(email='')
        if options['user']:
            users = users.filter(username=options['user'])

        sent = 0
        skipped = 0
        for user in users:
            report = build_monthly_report(user, year, month)
            if report['record_count'] == 0:
                skipped += 1
                continue
            send_monthly_report_email(user, report)
            sent += 1
            self.stdout.write(f'Sent report to {user.username} ({user.email})')

        self.stdout.write(self.style.SUCCESS(
            f'Done. Sent: {sent}, Skipped (no data): {skipped}'
        ))
