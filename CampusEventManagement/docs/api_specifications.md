# Campus Event Management Platform - API Specifications

This document outlines the API endpoints available in the Campus Event Management Platform, along with request/response examples.

## Base URL

All API endpoints are prefixed with `/api`.

## Authentication

Most endpoints require authentication using JWT tokens. Include the token in the Authorization header:

```
Authorization: Bearer <token>
```

## Endpoints

### Authentication

#### Login

- **URL**: `/api/login`
- **Method**: `POST`
- **Auth Required**: No
- **Description**: Authenticates a user and returns a JWT token

**Request Body:**

```json
{
  "username": "student1",
  "password": "password123"
}
```

**Success Response:**

```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "username": "student1",
    "email": "student1@example.com",
    "role": "student",
    "first_name": "John",
    "last_name": "Doe"
  }
}
```

**Error Response:**

```json
{
  "message": "Invalid credentials"
}
```

### Events

#### Get All Events

- **URL**: `/api/events`
- **Method**: `GET`
- **Auth Required**: No
- **Description**: Returns a list of all published events
- **Query Parameters**:
  - `page`: Page number (default: 1)
  - `per_page`: Items per page (default: 10)
  - `type`: Filter by event type
  - `college`: Filter by college ID

**Success Response:**

```json
{
  "events": [
    {
      "id": 1,
      "title": "Tech Workshop",
      "description": "Learn about new technologies",
      "location": "Main Hall",
      "start_time": "2023-12-01T10:00:00",
      "end_time": "2023-12-01T12:00:00",
      "event_type": "workshop",
      "capacity": 50,
      "image_url": "/static/uploads/workshop.jpg",
      "college_id": 1,
      "registration_count": 25,
      "is_full": false,
      "is_upcoming": true,
      "is_ongoing": false,
      "is_past": false
    },
    // More events...
  ],
  "total": 42,
  "pages": 5,
  "current_page": 1
}
```

#### Get Event Details

- **URL**: `/api/events/<event_id>`
- **Method**: `GET`
- **Auth Required**: No
- **Description**: Returns details for a specific event

**Success Response:**

```json
{
  "id": 1,
  "title": "Tech Workshop",
  "description": "Learn about new technologies",
  "location": "Main Hall",
  "start_time": "2023-12-01T10:00:00",
  "end_time": "2023-12-01T12:00:00",
  "event_type": "workshop",
  "capacity": 50,
  "image_url": "/static/uploads/workshop.jpg",
  "college_id": 1,
  "college_name": "Example University",
  "registration_count": 25,
  "attendance_count": 0,
  "average_rating": 0,
  "is_full": false,
  "is_upcoming": true,
  "is_ongoing": false,
  "is_past": false
}
```

### Registration

#### Register for Event

- **URL**: `/api/events/<event_id>/register`
- **Method**: `POST`
- **Auth Required**: Yes
- **Description**: Registers the current user for an event

**Success Response:**

```json
{
  "message": "Registration successful",
  "registration_id": 42
}
```

**Error Response:**

```json
{
  "message": "Event is at full capacity"
}
```

#### Cancel Registration

- **URL**: `/api/events/<event_id>/cancel`
- **Method**: `POST`
- **Auth Required**: Yes
- **Description**: Cancels the current user's registration for an event

**Success Response:**

```json
{
  "message": "Registration cancelled successfully"
}
```

### Attendance

#### Mark Attendance

- **URL**: `/api/events/<event_id>/attend`
- **Method**: `POST`
- **Auth Required**: Yes
- **Description**: Marks the current user as attended for an event

**Success Response:**

```json
{
  "message": "Attendance marked successfully",
  "attendance_id": 42
}
```

**Error Response:**

```json
{
  "message": "Attendance can only be marked during the event"
}
```

### Feedback

#### Submit Feedback

- **URL**: `/api/events/<event_id>/feedback`
- **Method**: `POST`
- **Auth Required**: Yes
- **Description**: Submits or updates feedback for an event

**Request Body:**

```json
{
  "rating": 5,
  "comment": "Great event! Learned a lot."
}
```

**Success Response:**

```json
{
  "message": "Feedback submitted successfully",
  "feedback_id": 42
}
```

**Error Response:**

```json
{
  "message": "You must attend an event before submitting feedback"
}
```

### User

#### Get User Profile

- **URL**: `/api/user/profile`
- **Method**: `GET`
- **Auth Required**: Yes
- **Description**: Returns the current user's profile information

**Success Response:**

```json
{
  "id": 1,
  "username": "student1",
  "email": "student1@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "role": "student",
  "college_id": 1,
  "college_name": "Example University"
}
```

#### Get User Events

- **URL**: `/api/user/events`
- **Method**: `GET`
- **Auth Required**: Yes
- **Description**: Returns the current user's registered and attended events

**Success Response:**

```json
{
  "upcoming_events": [
    {
      "id": 1,
      "title": "Tech Workshop",
      "description": "Learn about new technologies",
      "location": "Main Hall",
      "start_time": "2023-12-01T10:00:00",
      "end_time": "2023-12-01T12:00:00",
      "event_type": "workshop",
      "image_url": "/static/uploads/workshop.jpg",
      "registration_id": 42,
      "registration_time": "2023-11-15T08:30:00"
    }
  ],
  "past_events": [
    {
      "id": 2,
      "title": "Career Fair",
      "description": "Meet potential employers",
      "location": "Exhibition Hall",
      "start_time": "2023-11-01T09:00:00",
      "end_time": "2023-11-01T17:00:00",
      "event_type": "career",
      "image_url": "/static/uploads/career.jpg",
      "attendance_id": 24,
      "check_in_time": "2023-11-01T09:15:00",
      "has_feedback": true,
      "feedback_rating": 4
    }
  ]
}
```

### Colleges

#### Get All Colleges

- **URL**: `/api/colleges`
- **Method**: `GET`
- **Auth Required**: No
- **Description**: Returns a list of all colleges

**Success Response:**

```json
{
  "colleges": [
    {
      "id": 1,
      "name": "Example University",
      "address": "123 University Ave",
      "city": "College Town",
      "state": "CA",
      "country": "USA"
    },
    // More colleges...
  ]
}
```

### Reports

#### Get Event Types

- **URL**: `/api/reports/event-types`
- **Method**: `GET`
- **Auth Required**: No
- **Description**: Returns a list of all event types for filtering

**Success Response:**

```json
{
  "event_types": ["workshop", "seminar", "career", "cultural", "sports"]
}
```

#### Get Top Students

- **URL**: `/api/reports/top-students`
- **Method**: `GET`
- **Auth Required**: Yes (Staff only)
- **Description**: Returns the top 3 most active students

**Success Response:**

```json
{
  "top_students": [
    {
      "id": 5,
      "username": "student5",
      "first_name": "Jane",
      "last_name": "Smith",
      "email": "jane.smith@example.com",
      "college_id": 1,
      "college_name": "Example University",
      "attendance_count": 15
    },
    // More students...
  ]
}
```

**Error Response:**

```json
{
  "message": "Unauthorized"
}
```

## Status Codes

- `200 OK`: Request succeeded
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Authentication required or failed
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error