from django.core.mail import send_mail
from django.conf import settings
from .models import User, Notification


def notify_students_new_event(event):
    """
    Broadcasts in-app notification and email alerts to all students
    when a new event is published by an admin.
    """
    students = User.objects.filter(role='student', is_active=True)
    notifications = []
    student_emails = []

    for student in students:
        notifications.append(
            Notification(
                recipient=student,
                event=event,
                title=f"New Event: {event.title}",
                message=f"A new {event.category} event '{event.title}' has been scheduled for {event.date.strftime('%b %d, %Y %I:%M %p')}. Register now!",
                is_read=False,
            )
        )
        if student.email:
            student_emails.append(student.email)

    if notifications:
        Notification.objects.bulk_create(notifications)

    # Send simulated notification email
    if student_emails:
        try:
            subject = f"CampusEvents: New Event Added - {event.title}"
            message = (
                f"Hello Students,\n\n"
                f"A new event has been announced on CampusEvents!\n\n"
                f"Event: {event.title}\n"
                f"Category: {event.category}\n"
                f"Date & Time: {event.date.strftime('%b %d, %Y, %I:%M %p')}\n"
                f"Venue: {event.venue}\n"
                f"Seats: {event.seats_available}\n\n"
                f"Log in to CampusEvents to view details and register.\n\n"
                f"- CampusEvents Team"
            )
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=student_emails,
                fail_silently=True,
            )
        except Exception as e:
            # Non-blocking for offline environments
            pass


def notify_registration_success(student, event):
    """
    Creates confirmation notification when a student registers for an event.
    Matches the screenshot: 'You have registered for Euphoria 2025: Cultural Night. Go attend!'
    """
    notification = Notification.objects.create(
        recipient=student,
        event=event,
        title=f"Registration Confirmed",
        message=f"You have registered for {event.title}. Go attend!",
        is_read=False,
    )
    return notification
