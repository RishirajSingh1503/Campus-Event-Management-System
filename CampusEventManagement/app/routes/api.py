from flask import Blueprint, jsonify, request, current_app
from flask_login import current_user, login_required
from app.models import User, Event, Registration, Attendance, Feedback, College
from app import db
from datetime import datetime
from functools import wraps
import jwt
import os

api_bp = Blueprint('api', __name__)

# JWT Authentication with Flask-Login fallback
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        user = None
        
        # First check for JWT token
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]
        
        if token:
            try:
                # Decode token
                data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
                user = User.query.get(data['user_id'])
                if not user:
                    return jsonify({'message': 'User not found!'}), 401
            except:
                return jsonify({'message': 'Token is invalid!'}), 401
        else:
            # Fallback to Flask-Login session authentication
            from flask_login import current_user
            if current_user.is_authenticated:
                user = current_user
            else:
                return jsonify({'message': 'Authentication required!'}), 401
        
        return f(user, *args, **kwargs)
    
    return decorated

# Authentication endpoints
@api_bp.route('/login', methods=['POST'])
def login():
    """API login endpoint"""
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'message': 'Missing username or password'}), 400
    
    user = User.query.filter_by(username=data.get('username')).first()
    
    if not user or not user.check_password(data.get('password')):
        return jsonify({'message': 'Invalid credentials'}), 401
    
    # Generate token
    token = jwt.encode(
        {'user_id': user.id, 'exp': datetime.utcnow() + datetime.timedelta(hours=24)},
        current_app.config['SECRET_KEY'],
        algorithm='HS256'
    )
    
    return jsonify({
        'token': token,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role,
            'first_name': user.first_name,
            'last_name': user.last_name
        }
    })

# Event endpoints
@api_bp.route('/events', methods=['GET'])
def get_events():
    """Get all published events"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    event_type = request.args.get('type')
    college_id = request.args.get('college', type=int)
    
    # Base query
    query = Event.query.filter(Event.is_published == True)
    
    # Apply filters if provided
    if event_type:
        query = query.filter(Event.event_type == event_type)
    
    if college_id:
        query = query.filter(Event.college_id == college_id)
    
    # Get events
    events_pagination = query.order_by(Event.start_time).paginate(
        page=page, 
        per_page=per_page,
        error_out=False
    )
    
    events = []
    for event in events_pagination.items:
        events.append({
            'id': event.id,
            'title': event.title,
            'description': event.description,
            'location': event.location,
            'start_time': event.start_time.isoformat(),
            'end_time': event.end_time.isoformat(),
            'event_type': event.event_type,
            'capacity': event.capacity,
            'image_url': event.image_url,
            'college_id': event.college_id,
            'registration_count': event.get_registration_count(),
            'is_full': event.is_full(),
            'is_upcoming': event.is_upcoming(),
            'is_ongoing': event.is_ongoing(),
            'is_past': event.is_past()
        })
    
    # For API compatibility, return simple list if no pagination params
    if 'page' not in request.args and 'per_page' not in request.args:
        return jsonify(events)
    
    return jsonify({
        'events': events,
        'total': events_pagination.total,
        'pages': events_pagination.pages,
        'current_page': events_pagination.page
    })

@api_bp.route('/events', methods=['POST'])
@token_required
def create_event(current_user):
    """Create a new event"""
    from datetime import datetime
    
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['title', 'description', 'event_type', 'start_time', 'end_time', 'location', 'capacity', 'college_id']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400
    
    try:
        # Parse datetime strings
        start_time = datetime.fromisoformat(data['start_time'].replace('Z', '+00:00'))
        end_time = datetime.fromisoformat(data['end_time'].replace('Z', '+00:00'))
        
        # Create new event
        event = Event(
            title=data['title'],
            description=data['description'],
            event_type=data['event_type'],
            start_time=start_time,
            end_time=end_time,
            location=data['location'],
            capacity=data['capacity'],
            college_id=data['college_id'],
            organizer_id=data.get('organizer_id', current_user.id),
            is_published=data.get('is_published', False)
        )
        
        db.session.add(event)
        db.session.commit()
        
        return jsonify({
            'id': event.id,
            'title': event.title,
            'description': event.description,
            'event_type': event.event_type,
            'start_time': event.start_time.isoformat(),
            'end_time': event.end_time.isoformat(),
            'location': event.location,
            'capacity': event.capacity,
            'college_id': event.college_id,
            'organizer_id': event.organizer_id,
            'is_published': event.is_published
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@api_bp.route('/events/<int:event_id>', methods=['GET'])
def get_event(event_id):
    """Get a specific event"""
    event = Event.query.get_or_404(event_id)
    
    if not event.is_published:
        return jsonify({'message': 'Event not found'}), 404
    
    return jsonify({
        'id': event.id,
        'title': event.title,
        'description': event.description,
        'location': event.location,
        'start_time': event.start_time.isoformat(),
        'end_time': event.end_time.isoformat(),
        'event_type': event.event_type,
        'capacity': event.capacity,
        'image_url': event.image_url,
        'college_id': event.college_id,
        'college_name': event.college.name if event.college else None,
        'registration_count': event.get_registration_count(),
        'attendance_count': event.get_attendance_count(),
        'average_rating': event.get_average_rating(),
        'is_full': event.is_full(),
        'is_upcoming': event.is_upcoming(),
        'is_ongoing': event.is_ongoing(),
        'is_past': event.is_past()
    })

@api_bp.route('/events/<int:event_id>', methods=['PUT'])
@token_required
def update_event(current_user, event_id):
    """Update an event"""
    event = Event.query.get_or_404(event_id)
    
    # Check if user is authorized to update this event
    if not (current_user.is_admin or current_user.is_staff or event.organizer_id == current_user.id):
        return jsonify({'message': 'Unauthorized'}), 403
    
    data = request.get_json()
    
    if 'title' in data:
        event.title = data['title']
    if 'description' in data:
        event.description = data['description']
    if 'location' in data:
        event.location = data['location']
    if 'start_time' in data:
        event.start_time = datetime.fromisoformat(data['start_time'])
    if 'end_time' in data:
        event.end_time = datetime.fromisoformat(data['end_time'])
    if 'event_type' in data:
        event.event_type = data['event_type']
    if 'capacity' in data:
        event.capacity = data['capacity']
    if 'image_url' in data:
        event.image_url = data['image_url']
    if 'is_published' in data:
        event.is_published = data['is_published']
    
    event.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        return jsonify({
            'id': event.id,
            'title': event.title,
            'description': event.description,
            'location': event.location,
            'start_time': event.start_time.isoformat(),
            'end_time': event.end_time.isoformat(),
            'event_type': event.event_type,
            'capacity': event.capacity,
            'image_url': event.image_url,
            'is_published': event.is_published,
            'updated_at': event.updated_at.isoformat()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error updating event'}), 500

@api_bp.route('/events/<int:event_id>', methods=['DELETE'])
@token_required
def delete_event(current_user, event_id):
    """Delete an event"""
    event = Event.query.get_or_404(event_id)
    
    # Check if user is authorized to delete this event
    if not (current_user.is_admin or current_user.is_staff or event.organizer_id == current_user.id):
        return jsonify({'message': 'Unauthorized'}), 403
    
    try:
        db.session.delete(event)
        db.session.commit()
        return jsonify({'message': 'Event deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Error deleting event'}), 500

@api_bp.route('/events/<int:event_id>/registrations', methods=['GET'])
def get_event_registrations(event_id):
    """Get registrations for an event"""
    event = Event.query.get_or_404(event_id)
    
    registrations = Registration.query.filter_by(event_id=event_id).all()
    
    return jsonify([
        {
            'id': reg.id,
            'user_id': reg.user_id,
            'username': reg.user.username,
            'full_name': reg.user.get_full_name(),
            'registration_time': reg.registration_time.isoformat(),
            'status': reg.status
        }
        for reg in registrations
    ])

# Registration endpoints
@api_bp.route('/events/<int:event_id>/register', methods=['POST'])
@token_required
def register_event(current_user, event_id):
    """Register for an event"""
    event = Event.query.get_or_404(event_id)
    
    # Check if already registered
    existing_registration = Registration.query.filter_by(
        user_id=current_user.id,
        event_id=event.id
    ).first()
    
    if existing_registration:
        return jsonify({'message': 'Already registered for this event'}), 400
    
    # Check if event is full
    if event.is_full():
        return jsonify({'message': 'Event is at full capacity'}), 400
    
    # Create registration
    registration = Registration(user_id=current_user.id, event_id=event.id)
    db.session.add(registration)
    db.session.commit()
    
    return jsonify({'message': 'Registration successful', 'registration_id': registration.id}), 201

@api_bp.route('/events/<int:event_id>/cancel', methods=['POST'])
@token_required
def cancel_registration(current_user, event_id):
    """Cancel event registration"""
    registration = Registration.query.filter_by(
        user_id=current_user.id,
        event_id=event_id
    ).first_or_404()
    
    registration.cancel()
    
    return jsonify({'message': 'Registration cancelled successfully'})

# Attendance endpoints
@api_bp.route('/events/<int:event_id>/attend', methods=['POST'])
@token_required
def mark_attendance(current_user, event_id):
    """Mark attendance for an event"""
    event = Event.query.get_or_404(event_id)
    
    # Check if registered
    registration = Registration.query.filter_by(
        user_id=current_user.id,
        event_id=event.id,
        status='registered'
    ).first()
    
    if not registration:
        return jsonify({'message': 'You are not registered for this event'}), 400
    
    # Check if already marked attendance
    existing_attendance = Attendance.query.filter_by(
        user_id=current_user.id,
        event_id=event.id
    ).first()
    
    if existing_attendance:
        return jsonify({'message': 'Attendance already marked'}), 400
    
    # Check if event is ongoing
    if not event.is_ongoing():
        return jsonify({'message': 'Attendance can only be marked during the event'}), 400
    
    # Create attendance record
    attendance = Attendance(
        user_id=current_user.id,
        event_id=event.id,
        verification_method='qr_code'
    )
    db.session.add(attendance)
    db.session.commit()
    
    return jsonify({'message': 'Attendance marked successfully', 'attendance_id': attendance.id})

# Feedback endpoints
@api_bp.route('/events/<int:event_id>/feedback', methods=['POST'])
@token_required
def submit_feedback(current_user, event_id):
    """Submit feedback for an event"""
    event = Event.query.get_or_404(event_id)
    
    # Check if attended
    attendance = Attendance.query.filter_by(
        user_id=current_user.id,
        event_id=event.id
    ).first()
    
    if not attendance:
        return jsonify({'message': 'You must attend an event before submitting feedback'}), 400
    
    data = request.get_json()
    
    if not data or 'rating' not in data:
        return jsonify({'message': 'Rating is required'}), 400
    
    rating = data.get('rating')
    comment = data.get('comment', '')
    
    if not isinstance(rating, int) or rating < 1 or rating > 5:
        return jsonify({'message': 'Rating must be an integer between 1 and 5'}), 400
    
    # Check if already submitted feedback
    existing_feedback = Feedback.query.filter_by(
        user_id=current_user.id,
        event_id=event.id
    ).first()
    
    if existing_feedback:
        # Update existing feedback
        existing_feedback.rating = rating
        existing_feedback.comment = comment
        existing_feedback.updated_at = datetime.utcnow()
        db.session.commit()
        return jsonify({'message': 'Feedback updated successfully', 'feedback_id': existing_feedback.id})
    else:
        # Create new feedback
        feedback = Feedback(
            user_id=current_user.id,
            event_id=event.id,
            rating=rating,
            comment=comment
        )
        db.session.add(feedback)
        db.session.commit()
        return jsonify({'message': 'Feedback submitted successfully', 'feedback_id': feedback.id})

# User endpoints
@api_bp.route('/user/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    """Get user profile"""
    return jsonify({
        'id': current_user.id,
        'username': current_user.username,
        'email': current_user.email,
        'first_name': current_user.first_name,
        'last_name': current_user.last_name,
        'role': current_user.role,
        'college_id': current_user.college_id,
        'college_name': current_user.college.name if current_user.college else None
    })

@api_bp.route('/user/events', methods=['GET'])
@token_required
def get_user_events(current_user):
    """Get user's registered events"""
    # Get upcoming registered events
    upcoming_registrations = Registration.query.join(Event).filter(
        Registration.user_id == current_user.id,
        Registration.status == 'registered',
        Event.start_time > datetime.utcnow()
    ).order_by(Event.start_time).all()
    
    # Get past attended events
    past_attendances = Attendance.query.join(Event).filter(
        Attendance.user_id == current_user.id,
        Event.end_time < datetime.utcnow()
    ).order_by(Event.start_time.desc()).all()
    
    upcoming_events = []
    for reg in upcoming_registrations:
        event = reg.event
        upcoming_events.append({
            'id': event.id,
            'title': event.title,
            'description': event.description,
            'location': event.location,
            'start_time': event.start_time.isoformat(),
            'end_time': event.end_time.isoformat(),
            'event_type': event.event_type,
            'image_url': event.image_url,
            'registration_id': reg.id,
            'registration_time': reg.registration_time.isoformat()
        })
    
    past_events = []
    for att in past_attendances:
        event = att.event
        feedback = Feedback.query.filter_by(
            user_id=current_user.id,
            event_id=event.id
        ).first()
        
        past_events.append({
            'id': event.id,
            'title': event.title,
            'description': event.description,
            'location': event.location,
            'start_time': event.start_time.isoformat(),
            'end_time': event.end_time.isoformat(),
            'event_type': event.event_type,
            'image_url': event.image_url,
            'attendance_id': att.id,
            'check_in_time': att.check_in_time.isoformat(),
            'has_feedback': feedback is not None,
            'feedback_rating': feedback.rating if feedback else None
        })
    
    return jsonify({
        'upcoming_events': upcoming_events,
        'past_events': past_events
    })

# College endpoints
@api_bp.route('/colleges', methods=['GET'])
def get_colleges():
    """Get all colleges"""
    colleges = College.query.all()
    
    college_list = []
    for college in colleges:
        college_list.append({
            'id': college.id,
            'name': college.name,
            'address': college.address,
            'city': college.city,
            'state': college.state,
            'country': college.country
        })
    
    return jsonify({'colleges': college_list})

# Report endpoints
@api_bp.route('/reports/event-types', methods=['GET'])
def get_event_types():
    """Get event types for filtering"""
    event_types = db.session.query(Event.event_type)\
                  .distinct()\
                  .order_by(Event.event_type)\
                  .all()
    
    return jsonify({'event_types': [et[0] for et in event_types if et[0]]})

@api_bp.route('/reports/top-students', methods=['GET'])
@token_required
def get_top_students(current_user):
    """Get top 3 active students"""
    # Only staff can access this endpoint
    if not current_user.is_staff_user():
        return jsonify({'message': 'Unauthorized'}), 403
    
    # Get students with event attendance counts
    students = db.session.query(
        User,
        db.func.count(Attendance.id).label('attendance_count')
    ).join(Attendance, User.id == Attendance.user_id)\
     .filter(User.role == 'student')\
     .group_by(User.id)\
     .order_by(db.text('attendance_count DESC'))\
     .limit(3)\
     .all()
    
    top_students = []
    for student, count in students:
        top_students.append({
            'id': student.id,
            'username': student.username,
            'first_name': student.first_name,
            'last_name': student.last_name,
            'email': student.email,
            'college_id': student.college_id,
            'college_name': student.college.name if student.college else None,
            'attendance_count': count
        })
    
    return jsonify({'top_students': top_students})