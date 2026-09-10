from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import FitnessActivity, UserProfile


class AdminDeleteUserTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='admin',
            password='adminpass123',
            is_staff=True,
            is_superuser=True,
        )
        self.user = User.objects.create_user(
            username='member',
            password='memberpass123'
        )
        self.profile = UserProfile.objects.create(
            user=self.user,
            age=25,
            weight=70,
            height=175,
        )
        self.activity = FitnessActivity.objects.create(
            user=self.user,
            name='Morning Walk',
            age=25,
            date='2026-06-20',
            weight=70,
            height=175,
            steps=5000,
            water_intake=2,
            exercise_type='walking',
            exercise_duration=30,
        )

    def test_admin_can_delete_user_and_related_data(self):
        self.client.login(username='admin', password='adminpass123')

        response = self.client.post(
            reverse('delete_user', args=[self.user.pk]),
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('manage_users'))
        self.assertFalse(User.objects.filter(pk=self.user.pk).exists())
        self.assertFalse(UserProfile.objects.filter(pk=self.profile.pk).exists())
        self.assertFalse(FitnessActivity.objects.filter(pk=self.activity.pk).exists())

    def test_non_admin_cannot_delete_user(self):
        self.client.login(username='member', password='memberpass123')

        response = self.client.post(
            reverse('delete_user', args=[self.user.pk]),
        )

        self.assertEqual(response.status_code, 403)
