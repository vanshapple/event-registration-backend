from django.db import models


# ─────────────────────────────────────────
# Attendee Model
# ─────────────────────────────────────────
class Attendee(models.Model):
    """
    Represents a person who can register for events.
    We keep this separate from Django's built-in User
    to keep things simple and beginner-friendly.
    """
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.email})"

    class Meta:
        ordering = ['name']


# ─────────────────────────────────────────
# Event Model
# ─────────────────────────────────────────
class Event(models.Model):
    """
    Represents an event that attendees can register for.
    """
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=300, blank=True)
    event_date = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=100)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} on {self.event_date.strftime('%Y-%m-%d')}"

    def is_full(self):
        """Returns True if event has reached its capacity."""
        return self.registrations.count() >= self.capacity

    def is_past(self):
        """Returns True if the event date has already passed."""
        from django.utils import timezone
        return self.event_date < timezone.now()

    class Meta:
        ordering = ['event_date']


# ─────────────────────────────────────────
# Registration Model
# ─────────────────────────────────────────
class Registration(models.Model):
    """
    Links an Attendee to an Event.
    One attendee cannot register for the same event twice.
    """

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('cancelled', 'Cancelled'),
    ]

    attendee = models.ForeignKey(
        Attendee,
        on_delete=models.CASCADE,
        related_name='registrations'
    )
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='registrations'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )

    registered_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.attendee.name} → {self.event.title} [{self.status}]"

    class Meta:
        ordering = ['-registered_at']
        # ✅ This prevents duplicate registrations at the database level
        constraints = [
            models.UniqueConstraint(
                fields=['attendee', 'event'],
                name='unique_attendee_event'
            )
        ]