from calendar import monthrange
from datetime import date
from decimal import Decimal

from django.db.models import Avg, Count, Sum

from .models import FitnessActivity


def get_month_bounds(year, month):
    last_day = monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, last_day)


def get_user_activities(user, year, month):
    start, end = get_month_bounds(year, month)
    return FitnessActivity.objects.filter(
        user=user,
        date__gte=start,
        date__lte=end,
    ).order_by('date')


def build_monthly_report(user, year, month):
    activities = get_user_activities(user, year, month)
    totals = activities.aggregate(
        total_steps=Sum('steps'),
        total_water=Sum('water_intake'),
        total_duration=Sum('exercise_duration'),
        avg_steps=Avg('steps'),
        avg_water=Avg('water_intake'),
        record_count=Count('id'),
    )

    exercise_rows = activities.values('exercise_type').annotate(
        count=Count('id'),
        duration=Sum('exercise_duration'),
    ).order_by('-count')

    exercise_labels = []
    exercise_counts = []
    exercise_durations = []
    for row in exercise_rows:
        exercise_labels.append(
            dict(FitnessActivity.EXERCISE_CHOICES).get(row['exercise_type'], row['exercise_type'])
        )
        exercise_counts.append(row['count'])
        exercise_durations.append(row['duration'] or 0)

    total_duration = totals['total_duration'] or 0
    exercise_percentages = []
    for duration in exercise_durations:
        if total_duration:
            exercise_percentages.append(round((duration / total_duration) * 100, 1))
        else:
            exercise_percentages.append(0)

    daily_labels = []
    daily_steps = []
    daily_water = []
    for activity in activities:
        daily_labels.append(activity.date.strftime('%d %b'))
        daily_steps.append(activity.steps)
        daily_water.append(float(activity.water_intake))

    exercise_breakdown = [
        {
            'label': label,
            'percent': percent,
            'duration': duration,
        }
        for label, percent, duration in zip(
            exercise_labels, exercise_percentages, exercise_durations
        )
    ]

    return {
        'year': year,
        'month': month,
        'month_name': date(year, month, 1).strftime('%B %Y'),
        'record_count': totals['record_count'] or 0,
        'total_steps': totals['total_steps'] or 0,
        'total_water': float(totals['total_water'] or Decimal('0')),
        'total_duration': totals['total_duration'] or 0,
        'avg_steps': round(totals['avg_steps'] or 0),
        'avg_water': round(float(totals['avg_water'] or Decimal('0')), 1),
        'exercise_labels': exercise_labels,
        'exercise_counts': exercise_counts,
        'exercise_durations': exercise_durations,
        'exercise_percentages': exercise_percentages,
        'exercise_breakdown': exercise_breakdown,
        'daily_labels': daily_labels,
        'daily_steps': daily_steps,
        'daily_water': daily_water,
    }
