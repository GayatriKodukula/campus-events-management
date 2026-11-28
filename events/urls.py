from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing, name='landing'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('events/add/', views.add_event, name='add_event'),
    path('events/<int:event_id>/edit/', views.edit_event, name='edit_event'),
    path('events/<int:event_id>/delete/', views.delete_event, name='delete_event'),
    path('events/<int:event_id>/', views.event_detail, name='event_detail'),
    path('events/<int:event_id>/register/', views.event_register, name='event_register'),
    path('registrations/', views.registrations_view, name='registrations'),
    path('my-events/', views.my_events, name='my_events'),
    path('edit-interests/', views.edit_interests, name='edit_interests'),
    path('settings/', views.settings_view, name='settings'),
    path('settings/change-password/', views.change_password_view, name='change_password'),
    path('settings/delete-account/', views.delete_account_view, name='delete_account'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('notifications/<int:notification_id>/read/', views.mark_notification_read, name='mark_notification_read'),
    path('signup/', views.signup, name='signup'),
    path('admin-signup/', views.admin_signup, name='admin_signup'),
    path('logout/', views.user_logout, name='logout'),
]
