# Event Registration System — Backend API

A production-style REST API backend built with **Django** and **Django REST Framework** for managing events and attendee registrations.

Built as a backend developer internship project demonstrating clean architecture, proper validation, and REST API best practices.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| Framework | Django 4.2 |
| API Layer | Django REST Framework |
| Database (Dev) | SQLite |
| Database (Prod) | PostgreSQL (Render) |
| Deployment | Render |

---

## Features

- Create and view events with capacity limits
- Register attendees for events
- Cancel registrations (soft delete — history preserved)
- Prevent duplicate registrations at DB + application level
- Prevent registration for past or full events
- Search events by title or description
- Filter events by date
- Filter registrations by attendee, event, or status
- Consistent JSON response format across all endpoints
- Proper HTTP status codes (200, 201, 400, 404, 409, 500)
- Django admin panel with colored badges and bulk actions

---

## Project Structure
- event-registration-backend/
- ├── core/                  # Project configuration
- │   ├── settings.py        # Environment-aware settings
- │   ├── urls.py            # Root URL router
- │   └── wsgi.py
- ├── events/                # Main application
- │   ├── models.py          # Database models
- │   ├── serializers.py     # Request/response serialization
- │   ├── views.py           # API logic
- │   ├── urls.py            # App URL routes
- │   └── admin.py           # Admin panel config
- ├── requirements.txt
- ├── build.sh               # Render build script
- └── manage.py

---

## Local Setup

### 1. Clone the repository
```bash
git clone https://github.com/vanshapple/event-registration-backend.git
cd event-registration-backend
```

### 2. Create and activate virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create `.env` file

SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

### 5. Run migrations
```bash
python manage.py migrate
```

### 6. Create superuser (for admin panel)
```bash
python manage.py createsuperuser
```

### 7. Start development server
```bash
python manage.py runserver
```

API is available at: `http://127.0.0.1:8000/api/`
Admin panel at: `http://127.0.0.1:8000/admin/`

---

## API Endpoints

### Events

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/events/` | List all upcoming events |
| POST | `/api/events/` | Create a new event |
| GET | `/api/events/<id>/` | Get single event details |

**Query Parameters for GET `/api/events/`**

| Param | Example | Description |
|---|---|---|
| `search` | `?search=django` | Search by title or description |
| `date` | `?date=2024-06-15` | Filter by specific date |
| `show_past` | `?show_past=true` | Include past events |

---

### Attendees

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/attendees/` | List all attendees |
| POST | `/api/attendees/` | Create a new attendee |
| GET | `/api/attendees/<id>/` | Get single attendee details |

---

### Registrations

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/register/` | Register attendee for event |
| GET | `/api/registrations/` | List all registrations |
| GET | `/api/registrations/<id>/` | Get single registration |
| DELETE | `/api/registrations/<id>/` | Cancel a registration |

**Query Parameters for GET `/api/registrations/`**

| Param | Example | Description |
|---|---|---|
| `attendee` | `?attendee=1` | Filter by attendee ID |
| `event` | `?event=2` | Filter by event ID |
| `status` | `?status=active` | Filter by status |

---

## Example Requests & Responses

### Create an Attendee
**POST** `/api/attendees/`
```json
{
    "name": "Ravi Sharma",
    "email": "ravi@example.com",
    "phone": "9876543210"
}
```
**Response 201**
```json
{
    "success": true,
    "message": "Attendee created successfully.",
    "attendee": {
        "id": 1,
        "name": "Ravi Sharma",
        "email": "ravi@example.com",
        "phone": "9876543210",
        "created_at": "2024-03-15T10:30:00Z"
    }
}
```

---

### Create an Event
**POST** `/api/events/`
```json
{
    "title": "Django Workshop",
    "description": "Hands-on Django REST Framework tutorial",
    "location": "Ahmedabad, Gujarat",
    "event_date": "2025-06-15T10:00:00Z",
    "capacity": 50
}
```
**Response 201**
```json
{
    "success": true,
    "message": "Event created successfully.",
    "event": {
        "id": 1,
        "title": "Django Workshop",
        "event_date": "2025-06-15T10:00:00Z",
        "capacity": 50,
        "available_slots": 50,
        "total_registrations": 0,
        "is_full": false,
        "is_past": false
    }
}
```

---

### Register for an Event
**POST** `/api/register/`
```json
{
    "attendee": 1,
    "event": 1
}
```
**Response 201**
```json
{
    "success": true,
    "message": "Registration successful.",
    "registration": {
        "id": 1,
        "attendee": 1,
        "event": 1,
        "status": "active",
        "registered_at": "2024-03-15T10:35:00Z"
    }
}
```

---

### Cancel a Registration
**DELETE** `/api/registrations/1/`

**Response 200**
```json
{
    "success": true,
    "message": "Registration cancelled successfully.",
    "registration_id": 1,
    "event": "Django Workshop",
    "attendee": "Ravi Sharma"
}
```

---

## Admin Panel

Visit `/admin/` and log in with superuser credentials.

Features:
- Color-coded event status badges (Open / Full / Past)
- Inline registrations visible inside each event
- Bulk cancel / activate registrations
- Search and filter across all models


---

## Author

**Vansh k bhanushali**
Backend Developer Intern Candidate
[GitHub](https://github.com/vanshapple) · [LinkedIn](https://linkedin.com/in/vanshbhanushali)