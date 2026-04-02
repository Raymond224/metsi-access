from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='water/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('join-queue/', views.join_queue, name='join_queue'),
    path('proxies/', views.manage_proxies, name='manage_proxies'),
    path('proxies/delete/<int:proxy_id>/', views.delete_proxy, name='delete_proxy'),
    path('operator/', views.operator_dashboard, name='operator_dashboard'),
    path('notifications/', views.notifications, name='notifications'),
]