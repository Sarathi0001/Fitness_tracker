from django.contrib import admin

from .models import FitnessActivity, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'age', 'weight', 'height')
    search_fields = ('user__username', 'user__first_name', 'user__last_name')


@admin.register(FitnessActivity)
class FitnessActivityAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'user',
        'age',
        'date',
        'weight',
        'height',
        'steps',
        'water_intake',
        'exercise_type',
        'exercise_duration',
    )
    list_filter = ('date', 'exercise_type')
    search_fields = ('name', 'user__username')
