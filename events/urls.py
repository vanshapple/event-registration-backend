from django.urls import path
from .views import (
    EventListView,
    EventDetailView,
    AttendeeListView,
    AttendeeDetailView,
    RegistrationView,
    RegistrationListView,
    RegistrationDetailView,
)

urlpatterns = [

    # ─────────────────────────────────────
    # Event Endpoints
    # ─────────────────────────────────────
    # GET  /api/events/       → list all events + filters
    # POST /api/events/       → create a new event
    path('events/', EventListView.as_view(), name='event-list'),

    # GET  /api/events/<id>/  → retrieve single event
    path('events/<int:pk>/', EventDetailView.as_view(), name='event-detail'),


    # ─────────────────────────────────────
    # Attendee Endpoints
    # ─────────────────────────────────────
    # GET  /api/attendees/       → list all attendees
    # POST /api/attendees/       → create a new attendee
    path('attendees/', AttendeeListView.as_view(), name='attendee-list'),

    # GET  /api/attendees/<id>/  → retrieve single attendee
    path('attendees/<int:pk>/', AttendeeDetailView.as_view(), name='attendee-detail'),


    # ─────────────────────────────────────
    # Registration Endpoints
    # ─────────────────────────────────────
    # POST /api/register/  → register attendee for event
    path('register/', RegistrationView.as_view(), name='register'),

    # GET  /api/registrations/  → list all registrations + filters
    path('registrations/', RegistrationListView.as_view(), name='registration-list'),

    # GET    /api/registrations/<id>/  → view single registration
    # DELETE /api/registrations/<id>/  → cancel registration
    path('registrations/<int:pk>/', RegistrationDetailView.as_view(), name='registration-detail'),

]