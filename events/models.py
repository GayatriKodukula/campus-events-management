from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('admin', 'Admin'),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    roll_no = models.CharField(max_length=50, blank=True, null=True)
    branch = models.CharField(max_length=50, blank=True, null=True)
    year = models.CharField(max_length=50, blank=True, null=True)
    college = models.CharField(max_length=100, default='HITAM')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    interests = models.JSONField(default=list, blank=True)

    def is_student_user(self):
        return self.role == 'student'

    def is_admin_user(self):
        return self.role == 'admin' or self.is_staff or self.is_superuser

    @property
    def display_name(self):
        if self.first_name or self.last_name:
            return f"{self.first_name} {self.last_name}".strip()
        return self.username

    def get_avatar_url(self):
        if self.avatar and hasattr(self.avatar, 'url'):
            return self.avatar.url
        return None


class Event(models.Model):
    CATEGORY_CHOICES = (
        ('AI_ML', 'AI_ML'),
        ('SPORTS', 'SPORTS'),
        ('CULTURAL', 'CULTURAL'),
        ('TECH_FEST', 'TECH_FEST'),
        ('WORKSHOP', 'WORKSHOP'),
        ('SEMINAR', 'SEMINAR'),
        ('HACKATHON', 'HACKATHON'),
        ('COMPETITION', 'COMPETITION'),
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    date = models.DateTimeField()
    venue = models.CharField(max_length=200)
    image = models.ImageField(upload_to='events/', blank=True, null=True)
    image_url_fallback = models.CharField(max_length=500, blank=True, null=True)
    seats_available = models.PositiveIntegerField(default=100)
    tags = models.CharField(
        max_length=300,
        blank=True,
        help_text="Comma-separated tags (e.g., #Free Entry, #Limited Seats)"
    )

    # Event Conditions
    stay_required = models.BooleanField(default=False)
    stay_duration = models.CharField(max_length=100, blank=True, help_text="e.g., 2 days, overnight")
    pros = models.TextField(blank=True, help_text="List benefits or highlights...")
    cons = models.TextField(blank=True, help_text="List conditions or drawbacks...")

    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_events')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['date']

    def __str__(self):
        return self.title

    @property
    def tag_list(self):
        if not self.tags:
            return []
        tags = [t.strip() for t in self.tags.split(',') if t.strip()]
        formatted = []
        for t in tags:
            if not t.startswith('#'):
                formatted.append(f"#{t}")
            else:
                formatted.append(t)
        return formatted

    @property
    def registered_count(self):
        return self.registrations.count()

    @property
    def remaining_seats(self):
        return max(0, self.seats_available - self.registered_count)

    @property
    def is_full(self):
        return self.remaining_seats <= 0

    @property
    def banner_image_url(self):
        if self.image and hasattr(self.image, 'url'):
            return self.image.url
        if self.image_url_fallback:
            return self.image_url_fallback
        return "/static/images/default_event.svg"


class EventRegistration(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='registrations')
    student_name = models.CharField(max_length=100)
    roll_no = models.CharField(max_length=50, blank=True, null=True)
    branch = models.CharField(max_length=50, blank=True, null=True)
    year = models.CharField(max_length=50, blank=True, null=True)
    college = models.CharField(max_length=100, default='HITAM')
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('event', 'student')
        ordering = ['-registered_at']

    def __str__(self):
        return f"{self.student_name} - {self.event.title}"


class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"To: {self.recipient.username} | {self.title}"
