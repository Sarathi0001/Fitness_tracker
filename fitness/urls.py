from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('reports/', views.reports, name='reports'),
    path('activity/<int:pk>/edit/', views.edit_activity, name='edit_activity'),
    path('activity/<int:pk>/delete/', views.delete_activity, name='delete_activity'),
    path('users/', views.manage_users, name='manage_users'),
    path('users/add/', views.add_user, name='add_user'),
    path('users/<int:pk>/delete/', views.delete_user, name='delete_user'),
    path('users/<int:pk>/', views.user_detail, name='user_detail'),
]
