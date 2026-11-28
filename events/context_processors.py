from django.conf import settings
from .models import Notification, Event


def common_context(request):
    unread_count = 0
    recent_notifications = []
    if request.user.is_authenticated:
        unread_count = Notification.objects.filter(recipient=request.user, is_read=False).count()
        recent_notifications = Notification.objects.filter(recipient=request.user)[:5]

    categories = [c[0] for c in Event.CATEGORY_CHOICES]

    return {
        'unread_notifications_count': unread_count,
        'recent_notifications': recent_notifications,
        'authorized_domains': settings.AUTHORIZED_EMAIL_DOMAINS,
        'event_categories': categories,
    }
