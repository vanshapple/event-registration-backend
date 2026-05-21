from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import Attendee, Event, Registration


# ─────────────────────────────────────────
# Attendee Admin
# ─────────────────────────────────────────
@admin.register(Attendee)
class AttendeeAdmin(admin.ModelAdmin):
    """
    Admin configuration for Attendee model.
    """

    # Columns shown in the list view
    list_display = [
        'id',
        'name',
        'email',
        'phone',
        'total_registrations',
        'created_at',
    ]

    # Clickable link column
    list_display_links = ['id', 'name']

    # Search box — searches these fields
    search_fields = ['name', 'email', 'phone']

    # Right sidebar filters
    list_filter = ['created_at']

    # Read-only fields in detail view
    readonly_fields = ['created_at', 'updated_at']

    # Field layout in the detail/edit form
    fieldsets = (
        ('Personal Information', {
            'fields': ('name', 'email', 'phone')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),  # collapsible section
        }),
    )

    # Default sort order
    ordering = ['name']

    # Number of records per page
    list_per_page = 25

    def total_registrations(self, obj):
        """Shows how many events this attendee has registered for."""
        count = obj.registrations.filter(status='active').count()
        return count
    total_registrations.short_description = 'Active Registrations'


# ─────────────────────────────────────────
# Event Admin
# ─────────────────────────────────────────
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    """
    Admin configuration for Event model.
    """

    list_display = [
        'id',
        'title',
        'event_date',
        'location',
        'capacity',
        'registered_count',
        'available_slots',
        'event_status',
        'created_at',
    ]

    list_display_links = ['id', 'title']

    search_fields = ['title', 'description', 'location']

    list_filter = ['event_date', 'created_at']

    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Event Details', {
            'fields': ('title', 'description', 'location')
        }),
        ('Schedule & Capacity', {
            'fields': ('event_date', 'capacity')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    ordering = ['event_date']
    list_per_page = 25

    # ── Custom Computed Columns ──────────

    def registered_count(self, obj):
        """Shows number of active registrations."""
        return obj.registrations.filter(status='active').count()
    registered_count.short_description = 'Registered'

    def available_slots(self, obj):
        """Shows remaining slots."""
        active = obj.registrations.filter(status='active').count()
        remaining = obj.capacity - active
        return remaining
    available_slots.short_description = 'Slots Left'

    def event_status(self, obj):
        """
        Shows a colored badge based on event state.
        Green = upcoming, Red = past, Orange = full
        """
        if obj.is_past():
            return format_html(
                '<span style="color: white; background: #e74c3c; '
                'padding: 3px 10px; border-radius: 4px; font-size: 12px;">Past</span>'
            )
        elif obj.is_full():
            return format_html(
                '<span style="color: white; background: #e67e22; '
                'padding: 3px 10px; border-radius: 4px; font-size: 12px;">Full</span>'
            )
        else:
            return format_html(
                '<span style="color: white; background: #27ae60; '
                'padding: 3px 10px; border-radius: 4px; font-size: 12px;">Open</span>'
            )
    event_status.short_description = 'Status'


# ─────────────────────────────────────────
# Registration Inline (used inside Event)
# ─────────────────────────────────────────
class RegistrationInline(admin.TabularInline):
    """
    Shows registrations directly inside the Event detail page.
    No need to leave the event to see who registered.
    """
    model = Registration
    extra = 0  # Don't show empty extra rows
    readonly_fields = ['attendee', 'registered_at', 'updated_at']
    fields = ['attendee', 'status', 'registered_at']
    can_delete = False  # Prevent accidental hard deletes from inline


# Add inline to EventAdmin
EventAdmin.inlines = [RegistrationInline]


# ─────────────────────────────────────────
# Registration Admin
# ─────────────────────────────────────────
@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    """
    Admin configuration for Registration model.
    """

    list_display = [
        'id',
        'attendee',
        'event',
        'status',
        'status_badge',
        'registered_at',
    ]

    list_display_links = ['id', 'attendee']

    search_fields = [
        'attendee__name',
        'attendee__email',
        'event__title',
    ]

    list_filter = ['status', 'registered_at', 'event']

    readonly_fields = ['registered_at', 'updated_at']

    fieldsets = (
        ('Registration Details', {
            'fields': ('attendee', 'event', 'status')
        }),
        ('Timestamps', {
            'fields': ('registered_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    ordering = ['-registered_at']
    list_per_page = 25

    def status_badge(self, obj):
        """Shows a colored badge for registration status."""
        if obj.status == 'active':
            return format_html(
                '<span style="color: white; background: #27ae60; '
                'padding: 3px 10px; border-radius: 4px; font-size: 12px;">Active</span>'
            )
        else:
            return format_html(
                '<span style="color: white; background: #e74c3c; '
                'padding: 3px 10px; border-radius: 4px; font-size: 12px;">Cancelled</span>'
            )
    status_badge.short_description = 'Status Badge'

    # ── Bulk Actions ─────────────────────

    actions = ['cancel_registrations', 'activate_registrations']

    def cancel_registrations(self, request, queryset):
        """Bulk cancel selected registrations."""
        updated = queryset.filter(status='active').update(status='cancelled')
        self.message_user(
            request,
            f'{updated} registration(s) successfully cancelled.'
        )
    cancel_registrations.short_description = 'Cancel selected registrations'

    def activate_registrations(self, request, queryset):
        """Bulk reactivate selected registrations."""
        updated = queryset.filter(status='cancelled').update(status='active')
        self.message_user(
            request,
            f'{updated} registration(s) successfully activated.'
        )
    activate_registrations.short_description = 'Activate selected registrations'


# ─────────────────────────────────────────
# Customize Admin Site Header
# ─────────────────────────────────────────
admin.site.site_header = 'Event Registration System'
admin.site.site_title = 'Event Admin'
admin.site.index_title = 'Welcome to the Event Registration Admin Panel'