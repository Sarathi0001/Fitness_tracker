from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

from fitness.models import UserProfile


class Command(BaseCommand):
    help = 'Create a default admin user for the fitness tracker'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset-password',
            action='store_true',
            help='Reset the admin password to admin123',
        )

    def handle(self, *args, **options):
        username = 'admin'
        password = 'admin123'
        user = User.objects.filter(username=username).first()

        if user:
            if options['reset_password']:
                user.set_password(password)
                user.is_staff = True
                user.is_superuser = True
                user.save()
                self.stdout.write(self.style.SUCCESS(
                    f'Admin password reset — username: {username}, password: {password}'
                ))
            else:
                self.stdout.write(self.style.WARNING('Admin user already exists.'))
                self.stdout.write(f'  Username: {username}')
                self.stdout.write(f'  Password: {password} (default, unless changed)')
                self.stdout.write('  To reset password, run: python manage.py create_admin --reset-password')
            return

        user = User.objects.create_superuser(
            username=username,
            email='admin@example.com',
            password=password,
            first_name='Admin',
            last_name='User',
        )
        UserProfile.objects.create(user=user, age=30, weight=70, height=175)
        self.stdout.write(self.style.SUCCESS(
            f'Admin user created — username: {username}, password: {password}'
        ))
