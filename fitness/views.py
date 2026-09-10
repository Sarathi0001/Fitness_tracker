from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .decorators import admin_required
from .email_utils import send_monthly_report_email
from .forms import AddUserForm, EditUserProfileForm, FitnessActivityForm
from .models import FitnessActivity, UserProfile
from .report_utils import build_monthly_report


def get_profile_defaults(user):
    profile = getattr(user, 'profile', None)
    if not profile:
        return {}
    full_name = user.get_full_name() or user.username
    return {
        'name': full_name,
        'age': profile.age,
        'weight': profile.weight,
        'height': profile.height,
    }


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, f'Welcome back, {request.user.get_full_name() or request.user.username}!')
            return redirect('home')
    else:
        form = AuthenticationForm()

    return render(request, 'fitness/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')


@login_required
def home(request):
    initial = get_profile_defaults(request.user)

    if request.method == 'POST':
        form = FitnessActivityForm(request.POST)
        if form.is_valid():
            activity = form.save(commit=False)
            activity.user = request.user
            activity.save()
            messages.success(request, 'Fitness activity saved successfully!')
            return redirect('home')
    else:
        form = FitnessActivityForm(initial=initial)

    if request.user.is_staff:
        records = FitnessActivity.objects.select_related('user').all()
    else:
        records = FitnessActivity.objects.filter(user=request.user)

    return render(request, 'fitness/home.html', {
        'form': form,
        'records': records,
    })


@login_required
def reports(request):
    today = timezone.localdate()
    year = int(request.GET.get('year', today.year))
    month = int(request.GET.get('month', today.month))

    if request.user.is_staff and request.GET.get('user_id'):
        report_user = get_object_or_404(User, pk=request.GET.get('user_id'))
    else:
        report_user = request.user

    report = build_monthly_report(report_user, year, month)
    users = User.objects.filter(is_active=True).order_by('username') if request.user.is_staff else None

    return render(request, 'fitness/reports.html', {
        'report': report,
        'report_user': report_user,
        'selected_year': year,
        'selected_month': month,
        'users': users,
    })


@admin_required
def edit_activity(request, pk):
    activity = get_object_or_404(FitnessActivity, pk=pk)

    if request.method == 'POST':
        form = FitnessActivityForm(request.POST, instance=activity)
        if form.is_valid():
            form.save()
            messages.success(request, 'Activity record updated successfully!')
            return redirect('home')
    else:
        form = FitnessActivityForm(instance=activity)

    return render(request, 'fitness/edit_activity.html', {
        'form': form,
        'activity': activity,
    })


@admin_required
def delete_activity(request, pk):
    activity = get_object_or_404(FitnessActivity, pk=pk)

    if request.method == 'POST':
        activity.delete()
        messages.success(request, 'Activity record deleted successfully!')
        return redirect('home')

    return render(request, 'fitness/delete_activity.html', {'activity': activity})


@admin_required
def delete_user(request, pk):
    user_obj = get_object_or_404(User, pk=pk)

    if request.method == 'POST':
        username = user_obj.username
        user_obj.delete()
        messages.success(request, f'User "{username}" deleted successfully!')
        return redirect('manage_users')

    return render(request, 'fitness/delete_user.html', {'user_obj': user_obj})


@admin_required
def manage_users(request):
    users = User.objects.select_related('profile').filter(is_active=True).order_by('username')
    return render(request, 'fitness/manage_users.html', {'users': users})


@admin_required
def add_user(request):
    if request.method == 'POST':
        form = AddUserForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User "{user.username}" added successfully!')
            return redirect('manage_users')
        messages.error(request, 'Could not add user. Please fix the errors below.')
    else:
        form = AddUserForm()

    return render(request, 'fitness/add_user.html', {'form': form})


@admin_required
def user_detail(request, pk):
    user_obj = get_object_or_404(User.objects.select_related('profile'), pk=pk)
    profile = getattr(user_obj, 'profile', None)
    activities = FitnessActivity.objects.filter(user=user_obj)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'send_report' and user_obj.email:
            today = timezone.localdate()
            report = build_monthly_report(user_obj, today.year, today.month)
            try:
                send_monthly_report_email(user_obj, report)
                messages.success(request, f'Monthly report emailed to {user_obj.email}.')
            except Exception:
                messages.error(request, 'Failed to send email. Check email settings in settings.py.')
            return redirect('user_detail', pk=user_obj.pk)

        if profile:
            form = EditUserProfileForm(request.POST, instance=profile, user=user_obj)
            if form.is_valid():
                form.save()
                messages.success(request, 'User details updated successfully!')
                return redirect('user_detail', pk=user_obj.pk)
        else:
            form = None
    elif profile:
        form = EditUserProfileForm(instance=profile, user=user_obj)
    else:
        form = None

    return render(request, 'fitness/user_detail.html', {
        'user_obj': user_obj,
        'profile': profile,
        'form': form,
        'activities': activities,
    })
