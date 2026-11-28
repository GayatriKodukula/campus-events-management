import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.http import JsonResponse, HttpResponseForbidden
from django.utils import timezone

from .models import User, Event, EventRegistration, Notification
from .forms import (
    StudentSignUpForm, AdminSignUpForm, EventForm,
    EventRegistrationForm, SettingsForm
)
from .ml_engine import EventRecommender, AttendancePredictor
from .services import notify_students_new_event, notify_registration_success

recommender = EventRecommender()
attendance_predictor = AttendancePredictor()


def landing(request):
    """
    Landing / Login page matching Screenshot 9 (media_1788972558409.jpg).
    Features vibrant banner, list of events on left, Admin and Student login on right.
    """
    if request.user.is_authenticated:
        if request.user.is_admin_user():
            return redirect('admin_dashboard')
        return redirect('dashboard')

    events = Event.objects.all().order_by('date')[:10]

    if request.method == 'POST':
        login_type = request.POST.get('login_type')
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            if login_type == 'admin' and not user.is_admin_user():
                messages.error(request, "This account is not authorized for Admin login.")
            elif login_type == 'student' and user.is_admin_user():
                # Allow admin to login as student or direct to admin
                login(request, user)
                return redirect('admin_dashboard')
            else:
                login(request, user)
                if user.is_admin_user():
                    return redirect('admin_dashboard')
                return redirect('dashboard')
        else:
            messages.error(request, f"Invalid username or password for {login_type.capitalize()} login.")

    return render(request, 'landing.html', {'events': events})


@login_required
def dashboard(request):
    """
    Main Student Dashboard matching Screenshot 5 (media_1788972207003.png).
    Features search bar, Personalized for You (Recommended carousel),
    and Upcoming Events grid with category filtering.
    """
    category = request.GET.get('category', 'All')
    search_query = request.GET.get('q', '').strip()

    events_queryset = Event.objects.all()

    if search_query:
        events_queryset = events_queryset.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(tags__icontains=search_query) |
            Q(category__icontains=search_query) |
            Q(venue__icontains=search_query)
        )

    if category and category != 'All':
        events_queryset = events_queryset.filter(category=category)

    upcoming_events = events_queryset.order_by('date')

    # Run ML Content-Based Recommender for personalized section
    recommended_events = recommender.recommend_events(
        user=request.user,
        category_filter=category if category != 'All' else None,
        limit=4
    )

    # Set of registered event IDs for quick UI badge lookup
    registered_event_ids = set(
        request.user.registrations.values_list('event_id', flat=True)
    )

    return render(request, 'dashboard.html', {
        'selected_category': category,
        'search_query': search_query,
        'recommended_events': recommended_events,
        'upcoming_events': upcoming_events,
        'registered_event_ids': registered_event_ids,
    })


@login_required
def admin_dashboard(request):
    """
    Admin Dashboard matching Screenshot 8 (media_1788972680309.png).
    Displays metric summary cards, attendance donut distribution chart,
    and ML Actual vs Predicted Attendance bar chart + table.
    """
    if not request.user.is_admin_user():
        messages.error(request, "Access restricted to administrators.")
        return redirect('dashboard')

    events = Event.objects.all().order_by('-date')
    total_events = events.count()
    total_registrations = EventRegistration.objects.count()

    # Calculate average attendance rate
    total_capacity = sum(e.seats_available for e in events) or 1
    avg_attendance_rate = (total_registrations / total_capacity) * 100 if total_capacity else 0

    # ML Predictions for each event
    attendance_data = []
    category_counts = {}

    for event in events:
        actual = event.registered_count
        predicted = attendance_predictor.predict_attendance(event)
        attendance_data.append({
            'event': event,
            'actual': actual,
            'predicted': predicted,
        })
        category_counts[event.category] = category_counts.get(event.category, 0) + actual

    # Ensure donut has displayable data
    donut_labels = list(category_counts.keys())
    donut_values = list(category_counts.values())

    return render(request, 'admin_dashboard.html', {
        'total_events': total_events,
        'total_registrations': total_registrations,
        'avg_attendance_rate': f"{avg_attendance_rate:.2f}%",
        'attendance_data': attendance_data,
        'donut_labels_json': json.dumps(donut_labels),
        'donut_values_json': json.dumps(donut_values),
        'bar_labels_json': json.dumps([item['event'].title for item in attendance_data]),
        'bar_actual_json': json.dumps([item['actual'] for item in attendance_data]),
        'bar_predicted_json': json.dumps([item['predicted'] for item in attendance_data]),
    })


@login_required
def add_event(request):
    """
    Admin Add New Event & Manage Events matching Screenshot 4 (media_1788972206743.png).
    Two-column screen: Add Event form on left, Manage Events table on right.
    """
    if not request.user.is_admin_user():
        messages.error(request, "Access restricted to administrators.")
        return redirect('dashboard')

    events = Event.objects.all().order_by('-date')

    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            new_event = form.save(commit=False)
            new_event.created_by = request.user
            new_event.save()

            # Broadcast notifications to all students & trigger email alerts
            notify_students_new_event(new_event)

            messages.success(request, f"Event '{new_event.title}' created and notifications dispatched to all students!")
            return redirect('add_event')
    else:
        form = EventForm()

    return render(request, 'add_event.html', {
        'form': form,
        'events': events,
    })


@login_required
def edit_event(request, event_id):
    """Edit existing event (Admin only)."""
    if not request.user.is_admin_user():
        return HttpResponseForbidden()

    event = get_object_or_404(Event, id=event_id)
    events = Event.objects.all().order_by('-date')

    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, f"Event '{event.title}' updated successfully.")
            return redirect('add_event')
    else:
        form = EventForm(instance=event)

    return render(request, 'add_event.html', {
        'form': form,
        'events': events,
        'is_edit': True,
        'event': event,
    })


@login_required
def delete_event(request, event_id):
    """Delete an event (Admin only)."""
    if not request.user.is_admin_user():
        return HttpResponseForbidden()

    event = get_object_or_404(Event, id=event_id)
    title = event.title
    event.delete()
    messages.success(request, f"Event '{title}' deleted.")
    return redirect('add_event')


@login_required
def registrations_view(request):
    """
    Event Registrations view matching Screenshot 2 & 6 (media_1788972558271.png).
    Lists student registrations with Event Name, Student Name, Roll No, Branch, College, Date.
    """
    registrations = EventRegistration.objects.select_related('event', 'student').all().order_by('-registered_at')
    return render(request, 'registrations.html', {'registrations': registrations})


@login_required
def settings_view(request):
    """
    Settings panel matching Screenshot 2 (media_1788972206707.png).
    Allows uploading avatar, editing full name, change password link, and account deletion.
    """
    user = request.user
    if request.method == 'POST':
        form = SettingsForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Settings updated successfully.")
            return redirect('settings')
    else:
        form = SettingsForm(instance=user)

    return render(request, 'settings.html', {'form': form, 'user': user})


@login_required
def change_password_view(request):
    """Change user password."""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Your password has been changed successfully.")
            return redirect('settings')
    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'change_password.html', {'form': form})


@login_required
def delete_account_view(request):
    """Delete user account."""
    if request.method == 'POST':
        user = request.user
        logout(request)
        user.delete()
        messages.success(request, "Your account has been deleted.")
        return redirect('landing')
    return render(request, 'delete_account_confirm.html')


def event_detail(request, event_id):
    """Event detail view showing full description, venue, tags, conditions, and pros/cons."""
    event = get_object_or_404(Event, id=event_id)
    is_registered = False
    if request.user.is_authenticated:
        is_registered = request.user.registrations.filter(event=event).exists()

    return render(request, 'event_detail.html', {
        'event': event,
        'is_registered': is_registered,
    })


@login_required
def event_register(request, event_id):
    """
    Event Registration page matching Screenshot 10 (media_1788972558414.jpg).
    Displays 'Before You Register' with Pros and Cons, condition agreement checkbox,
    and student details form.
    """
    event = get_object_or_404(Event, id=event_id)

    # Check if already registered
    if request.user.registrations.filter(event=event).exists():
        messages.info(request, f"You are already registered for {event.title}.")
        return redirect('event_detail', event_id=event.id)

    if event.is_full:
        messages.error(request, "Sorry, this event has reached maximum capacity.")
        return redirect('event_detail', event_id=event.id)

    if request.method == 'POST':
        form = EventRegistrationForm(request.POST)
        if form.is_valid():
            reg = EventRegistration.objects.create(
                event=event,
                student=request.user,
                student_name=form.cleaned_data['name'],
                roll_no=form.cleaned_data['roll_no'],
                branch=form.cleaned_data['branch'],
                year=form.cleaned_data.get('year', ''),
                college=form.cleaned_data['college'],
            )

            # Update student profile if empty
            if not request.user.roll_no:
                request.user.roll_no = form.cleaned_data['roll_no']
            if not request.user.branch:
                request.user.branch = form.cleaned_data['branch']
            if not request.user.year:
                request.user.year = form.cleaned_data.get('year', '')
            request.user.save()

            # Create confirmation notification matching Screenshot 8/12
            notify_registration_success(request.user, event)

            messages.success(request, f"Successfully registered for {event.title}!")
            return redirect('dashboard')
    else:
        # Pre-fill with student profile info
        initial_data = {
            'name': request.user.display_name,
            'roll_no': request.user.roll_no or '',
            'branch': request.user.branch or '',
            'year': request.user.year or '',
            'college': request.user.college or 'HITAM',
        }
        form = EventRegistrationForm(initial=initial_data)

    return render(request, 'event_register.html', {
        'event': event,
        'form': form,
    })


@login_required
def my_events(request):
    """Displays all events the current student has registered for."""
    registrations = request.user.registrations.select_related('event').all().order_by('-registered_at')
    return render(request, 'my_events.html', {'registrations': registrations})


@login_required
def edit_interests(request):
    """
    Profile dropdown option: Edit Interests.
    Lets student pick preference categories which power the ML recommender engine.
    """
    all_categories = [c[0] for c in Event.CATEGORY_CHOICES]
    current_interests = set(request.user.interests or [])

    if request.method == 'POST':
        selected = request.POST.getlist('interests')
        request.user.interests = selected
        request.user.save()
        messages.success(request, "Interests updated! Your recommendations have been refreshed.")
        return redirect('dashboard')

    return render(request, 'edit_interests.html', {
        'all_categories': all_categories,
        'current_interests': current_interests,
    })


@login_required
def notifications_view(request):
    """List of all student notifications."""
    notifications = request.user.notifications.all()
    # Mark as read
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, 'notifications.html', {'notifications': notifications})


@login_required
def mark_notification_read(request, notification_id):
    """Mark a specific notification as read."""
    notification = get_object_or_404(Notification, id=notification_id, recipient=request.user)
    notification.is_read = True
    notification.save()
    if notification.event:
        return redirect('event_detail', event_id=notification.event.id)
    return redirect('notifications')


def signup(request):
    """
    Student registration view with authorized email domain validation (@hitam.org).
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = StudentSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to CampusEvents, {user.display_name}! Your account is created.")
            return redirect('dashboard')
    else:
        form = StudentSignUpForm()

    return render(request, 'signup.html', {'form': form, 'role': 'Student'})


def admin_signup(request):
    """
    Admin registration view with admin authorization secret code.
    """
    if request.user.is_authenticated and not request.user.is_admin_user():
        messages.error(request, "Already logged in as a student.")
        return redirect('dashboard')

    if request.method == 'POST':
        form = AdminSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Admin account created for {user.username}!")
            return redirect('admin_dashboard')
    else:
        form = AdminSignUpForm()

    return render(request, 'signup.html', {'form': form, 'role': 'Admin', 'is_admin': True})


def user_logout(request):
    """Log out the current user."""
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('landing')
