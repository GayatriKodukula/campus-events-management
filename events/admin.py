from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Event, EventRegistration, Notification


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Campus Info', {'fields': ('role', 'roll_no', 'branch', 'year', 'college', 'avatar', 'interests')}),
    )
    list_display = ('username', 'email', 'role', 'roll_no', 'branch', 'is_staff')
    list_filter = ('role', 'branch', 'college')


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'date', 'venue', 'seats_available', 'stay_required')
    list_filter = ('category', 'stay_required')
    search_fields = ('title', 'description', 'venue', 'tags')


@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ('event', 'student_name', 'roll_no', 'branch', 'college', 'registered_at')
    list_filter = ('branch', 'college', 'event__category')
    search_fields = ('student_name', 'roll_no', 'event__title')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'title', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
