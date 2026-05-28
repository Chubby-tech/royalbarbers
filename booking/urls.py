from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .forms import CustomLoginForm

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(
        template_name='booking/login.html',
        authentication_form=CustomLoginForm
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('book-redirect/', views.book_redirect, name='book_redirect'),
    path('book/', views.book_appointment, name='book'),
    path('success/', views.success, name='success'),

    # Staff dashboard (existing)
    path('dashboard/', views.dashboard, name='dashboard'),
    path('update-status/<int:appointment_id>/<str:new_status>/', views.update_status, name='update_status'),

    # Customer dashboard
    path('my-dashboard/', views.user_dashboard, name='user_dashboard'),
    path('submit-review/', views.submit_review, name='submit_review'),

    # Admin extras
    path('dashboard/analytics/', views.admin_analytics, name='admin_analytics'),
    path('dashboard/manage-staff/', views.manage_staff, name='manage_staff'),
    path('dashboard/manage-services/', views.manage_services, name='manage_services'),

    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('staff-dashboard/', views.staff_profile, name='staff_profile'),
    path('cancel-appointment/<int:appointment_id>/', views.cancel_appointment, name='cancel_appointment'),
    path('contact-support/', views.create_support_ticket, name='contact_support'),
path('support-tickets/', views.support_tickets, name='support_tickets'),
path('resolve-ticket/<int:ticket_id>/', views.resolve_ticket, name='resolve_ticket'),

]