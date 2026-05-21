from rest_framework import serializers
from django.utils import timezone
from .models import Attendee, Event, Registration


# ─────────────────────────────────────────
# Attendee Serializer
# ─────────────────────────────────────────
class AttendeeSerializer(serializers.ModelSerializer):
    """
    Handles serialization and validation for Attendee model.
    """

    class Meta:
        model = Attendee
        fields = ['id', 'name', 'email', 'phone', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_email(self, value):
        """Ensure email is stored in lowercase."""
        return value.lower()

    def validate_phone(self, value):
        """Ensure phone contains only digits, +, -, spaces."""
        cleaned = value.replace(' ', '').replace('-', '').replace('+', '')
        if value and not cleaned.isdigit():
            raise serializers.ValidationError(
                "Phone number must contain only digits, spaces, + or -."
            )
        return value


# ─────────────────────────────────────────
# Event Serializer
# ─────────────────────────────────────────
class EventSerializer(serializers.ModelSerializer):
    """
    Handles serialization and validation for Event model.
    """
    is_full = serializers.SerializerMethodField()
    is_past = serializers.SerializerMethodField()
    available_slots = serializers.SerializerMethodField()
    total_registrations = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            'id',
            'title',
            'description',
            'location',
            'event_date',
            'capacity',
            'available_slots',
            'total_registrations',
            'is_full',
            'is_past',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    # ── Computed Fields ──────────────────

    def get_is_full(self, obj):
        """Returns True if event has reached capacity."""
        return obj.is_full()

    def get_is_past(self, obj):
        """Returns True if event date has passed."""
        return obj.is_past()

    def get_available_slots(self, obj):
        """Returns how many slots are still open."""
        registered = obj.registrations.filter(status='active').count()
        return max(obj.capacity - registered, 0)

    def get_total_registrations(self, obj):
        """Returns count of active registrations."""
        return obj.registrations.filter(status='active').count()

    # ── Validation ───────────────────────

    def validate_event_date(self, value):
        """Prevent creating events in the past."""
        if value < timezone.now():
            raise serializers.ValidationError(
                "Event date cannot be in the past."
            )
        return value

    def validate_capacity(self, value):
        """Capacity must be at least 1."""
        if value < 1:
            raise serializers.ValidationError(
                "Capacity must be at least 1."
            )
        return value

    def validate_title(self, value):
        """Title must not be blank or whitespace only."""
        if not value.strip():
            raise serializers.ValidationError(
                "Title cannot be blank."
            )
        return value.strip()


# ─────────────────────────────────────────
# Registration Serializer
# ─────────────────────────────────────────
class RegistrationSerializer(serializers.ModelSerializer):
    """
    Handles registration creation and display.
    Shows nested attendee and event details in responses.
    Accepts attendee and event IDs in requests.
    """

    # Nested read-only details shown in GET responses
    attendee_detail = AttendeeSerializer(source='attendee', read_only=True)
    event_detail = EventSerializer(source='event', read_only=True)

    class Meta:
        model = Registration
        fields = [
            'id',
            'attendee',
            'event',
            'attendee_detail',
            'event_detail',
            'status',
            'registered_at',
        ]
        read_only_fields = ['id', 'status', 'registered_at']

    def validate(self, data):
        """
        Object-level validation — checks that involve
        multiple fields at once.
        """
        attendee = data.get('attendee')
        event = data.get('event')

        # ── Check 1: Prevent duplicate registration ──
        if Registration.objects.filter(
            attendee=attendee,
            event=event
        ).exists():
            raise serializers.ValidationError(
                "This attendee is already registered for this event."
            )

        # ── Check 2: Prevent registration for past events ──
        if event.is_past():
            raise serializers.ValidationError(
                "Cannot register for an event that has already passed."
            )

        # ── Check 3: Prevent registration for full events ──
        if event.is_full():
            raise serializers.ValidationError(
                f"This event is full. No slots available."
            )

        return data


# ─────────────────────────────────────────
# Registration List Serializer (lightweight)
# ─────────────────────────────────────────
class RegistrationListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for listing registrations.
    Shows just enough info without heavy nesting.
    """
    attendee_name = serializers.CharField(source='attendee.name', read_only=True)
    attendee_email = serializers.CharField(source='attendee.email', read_only=True)
    event_title = serializers.CharField(source='event.title', read_only=True)
    event_date = serializers.DateTimeField(source='event.event_date', read_only=True)

    class Meta:
        model = Registration
        fields = [
            'id',
            'attendee_name',
            'attendee_email',
            'event_title',
            'event_date',
            'status',
            'registered_at',
        ]