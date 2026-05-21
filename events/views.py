from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Q
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from .models import Attendee, Event, Registration
from .serializers import (
    AttendeeSerializer,
    EventSerializer,
    RegistrationSerializer,
    RegistrationListSerializer,
)


# ─────────────────────────────────────────
# Helper: standard error response builder
# ─────────────────────────────────────────
def error_response(message, errors=None, http_status=status.HTTP_400_BAD_REQUEST):
    """
    Returns a consistent error response shape across all views.
    """
    payload = {'success': False, 'message': message}
    if errors:
        payload['errors'] = errors
    return Response(payload, status=http_status)


def success_response(message, data=None, http_status=status.HTTP_200_OK):
    """
    Returns a consistent success response shape across all views.
    """
    payload = {'success': True, 'message': message}
    if data:
        payload.update(data)
    return Response(payload, status=http_status)


# ─────────────────────────────────────────
# Event Views
# ─────────────────────────────────────────

class EventListView(APIView):
    """
    GET  /api/events/  → List all events (with search + filters)
    POST /api/events/  → Create a new event
    """

    def get(self, request):
        try:
            events = Event.objects.all()

            # ── Filter: hide past events by default ──
            show_past = request.query_params.get('show_past', 'false').lower()
            if show_past != 'true':
                events = events.filter(event_date__gte=timezone.now())

            # ── Filter: search by title or description ──
            search = request.query_params.get('search', None)
            if search:
                events = events.filter(
                    Q(title__icontains=search) |
                    Q(description__icontains=search)
                )

            # ── Filter: filter by specific date ──
            date = request.query_params.get('date', None)
            if date:
                events = events.filter(event_date__date=date)

            serializer = EventSerializer(events, many=True)
            return success_response(
                message='Events fetched successfully.',
                data={'count': events.count(), 'events': serializer.data}
            )

        except Exception as e:
            return error_response(
                message='An unexpected error occurred while fetching events.',
                errors=str(e),
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def post(self, request):
        try:
            serializer = EventSerializer(data=request.data)

            if serializer.is_valid():
                serializer.save()
                return success_response(
                    message='Event created successfully.',
                    data={'event': serializer.data},
                    http_status=status.HTTP_201_CREATED
                )

            return error_response(
                message='Event creation failed. Please fix the errors below.',
                errors=serializer.errors
            )

        except Exception as e:
            return error_response(
                message='An unexpected error occurred while creating the event.',
                errors=str(e),
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# ─────────────────────────────────────────

class EventDetailView(APIView):
    """
    GET /api/events/<id>/  → Retrieve a single event
    """

    def get(self, request, pk):
        try:
            event = get_object_or_404(Event, pk=pk)
            serializer = EventSerializer(event)
            return success_response(
                message='Event fetched successfully.',
                data={'event': serializer.data}
            )

        except Exception as e:
            return error_response(
                message='An unexpected error occurred while fetching the event.',
                errors=str(e),
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# ─────────────────────────────────────────
# Attendee Views
# ─────────────────────────────────────────

class AttendeeListView(APIView):
    """
    GET  /api/attendees/  → List all attendees
    POST /api/attendees/  → Create a new attendee
    """

    def get(self, request):
        try:
            attendees = Attendee.objects.all()
            serializer = AttendeeSerializer(attendees, many=True)
            return success_response(
                message='Attendees fetched successfully.',
                data={'count': attendees.count(), 'attendees': serializer.data}
            )

        except Exception as e:
            return error_response(
                message='An unexpected error occurred while fetching attendees.',
                errors=str(e),
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def post(self, request):
        try:
            serializer = AttendeeSerializer(data=request.data)

            if serializer.is_valid():
                serializer.save()
                return success_response(
                    message='Attendee created successfully.',
                    data={'attendee': serializer.data},
                    http_status=status.HTTP_201_CREATED
                )

            return error_response(
                message='Attendee creation failed. Please fix the errors below.',
                errors=serializer.errors
            )

        except IntegrityError:
            return error_response(
                message='An attendee with this email already exists.',
                http_status=status.HTTP_409_CONFLICT
            )

        except Exception as e:
            return error_response(
                message='An unexpected error occurred while creating the attendee.',
                errors=str(e),
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# ─────────────────────────────────────────

class AttendeeDetailView(APIView):
    """
    GET /api/attendees/<id>/  → Retrieve a single attendee
    """

    def get(self, request, pk):
        try:
            attendee = get_object_or_404(Attendee, pk=pk)
            serializer = AttendeeSerializer(attendee)
            return success_response(
                message='Attendee fetched successfully.',
                data={'attendee': serializer.data}
            )

        except Exception as e:
            return error_response(
                message='An unexpected error occurred while fetching the attendee.',
                errors=str(e),
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# ─────────────────────────────────────────
# Registration Views
# ─────────────────────────────────────────

class RegistrationView(APIView):
    """
    POST /api/register/  → Register an attendee for an event
    """

    def post(self, request):
        try:
            serializer = RegistrationSerializer(data=request.data)

            if serializer.is_valid():
                registration = serializer.save()
                return success_response(
                    message='Registration successful.',
                    data={'registration': RegistrationSerializer(registration).data},
                    http_status=status.HTTP_201_CREATED
                )

            return error_response(
                message='Registration failed. Please fix the errors below.',
                errors=serializer.errors
            )

        except IntegrityError:
            return error_response(
                message='This attendee is already registered for this event.',
                http_status=status.HTTP_409_CONFLICT
            )

        except Exception as e:
            return error_response(
                message='An unexpected error occurred during registration.',
                errors=str(e),
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# ─────────────────────────────────────────

class RegistrationListView(APIView):
    """
    GET /api/registrations/  → List all registrations
    Filters: ?attendee=1  ?event=2  ?status=active
    """

    def get(self, request):
        try:
            registrations = Registration.objects.select_related(
                'attendee', 'event'
            ).all()

            # ── Filter by attendee ID ──
            attendee_id = request.query_params.get('attendee', None)
            if attendee_id:
                if not attendee_id.isdigit():
                    return error_response(
                        message='Attendee ID must be a valid number.'
                    )
                registrations = registrations.filter(attendee__id=attendee_id)

            # ── Filter by event ID ──
            event_id = request.query_params.get('event', None)
            if event_id:
                if not event_id.isdigit():
                    return error_response(
                        message='Event ID must be a valid number.'
                    )
                registrations = registrations.filter(event__id=event_id)

            # ── Filter by status ──
            reg_status = request.query_params.get('status', None)
            if reg_status:
                valid_statuses = ['active', 'cancelled']
                if reg_status not in valid_statuses:
                    return error_response(
                        message=f'Invalid status. Choose from: {", ".join(valid_statuses)}.'
                    )
                registrations = registrations.filter(status=reg_status)

            serializer = RegistrationListSerializer(registrations, many=True)
            return success_response(
                message='Registrations fetched successfully.',
                data={'count': registrations.count(), 'registrations': serializer.data}
            )

        except Exception as e:
            return error_response(
                message='An unexpected error occurred while fetching registrations.',
                errors=str(e),
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# ─────────────────────────────────────────

class RegistrationDetailView(APIView):
    """
    GET    /api/registrations/<id>/  → View a single registration
    DELETE /api/registrations/<id>/  → Cancel a registration
    """

    def get(self, request, pk):
        try:
            registration = get_object_or_404(
                Registration.objects.select_related('attendee', 'event'),
                pk=pk
            )
            serializer = RegistrationSerializer(registration)
            return success_response(
                message='Registration fetched successfully.',
                data={'registration': serializer.data}
            )

        except Exception as e:
            return error_response(
                message='An unexpected error occurred while fetching the registration.',
                errors=str(e),
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, pk):
        try:
            registration = get_object_or_404(Registration, pk=pk)

            # ── Check: already cancelled ──
            if registration.status == 'cancelled':
                return error_response(
                    message='This registration is already cancelled.',
                    http_status=status.HTTP_400_BAD_REQUEST
                )

            # ── Check: event already passed ──
            if registration.event.is_past():
                return error_response(
                    message='Cannot cancel a registration for an event that has already passed.',
                    http_status=status.HTTP_400_BAD_REQUEST
                )

            registration.status = 'cancelled'
            registration.save()

            return success_response(
                message='Registration cancelled successfully.',
                data={
                    'registration_id': registration.id,
                    'event': registration.event.title,
                    'attendee': registration.attendee.name,
                }
            )

        except Exception as e:
            return error_response(
                message='An unexpected error occurred while cancelling the registration.',
                errors=str(e),
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )