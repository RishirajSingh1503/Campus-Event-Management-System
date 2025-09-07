from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app.models import User, Event, Registration, Attendance, Feedback, College
from app import db
from datetime import datetime
import os
from werkzeug.utils import secure_filename

admin_bp = Blueprint('admin', __name__)

# Admin access decorator
def admin_required(f):
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_staff_user():
            flash('You need staff privileges to access this page.', 'danger')
            from flask import abort
            return abort(403)
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Admin dashboard"""
    # Count statistics
    total_events = Event.query.count()
    total_users = User.query.filter_by(role='student').count()
    total_registrations = Registration.query.count()
    total_attendances = Attendance.query.count()
    
    # Recent events
    recent_events = Event.query.order_by(Event.created_at.desc()).limit(5).all()
    
    # Upcoming events
    upcoming_events = Event.query.filter(
        Event.start_time > datetime.utcnow()
    ).order_by(Event.start_time).limit(5).all()
    
    # Calculate average rating if there are feedbacks
    from sqlalchemy import func
    avg_rating = db.session.query(func.avg(Feedback.rating)).scalar()
    
    # Get event type distribution
    event_types = db.session.query(Event.event_type, func.count(Event.id)).\
        group_by(Event.event_type).all()
    event_type_labels = [et[0] for et in event_types] if event_types else []
    event_type_data = [et[1] for et in event_types] if event_types else []
    
    # Get top students by attendance
    top_students = db.session.query(User, func.count(Attendance.id).label('attendance_count')).\
        join(Attendance, User.id == Attendance.user_id).\
        filter(User.role == 'student').\
        group_by(User.id).\
        order_by(func.count(Attendance.id).desc()).\
        limit(5).all()
        
    # Get recent registrations
    recent_registrations = Registration.query.order_by(Registration.registration_time.desc()).limit(5).all()
    
    stats = {
        'total_events': total_events,
        'total_users': total_users,
        'total_registrations': total_registrations,
        'total_attendances': total_attendances,
        'average_rating': avg_rating if avg_rating else 0,
        'upcoming_events': len(upcoming_events),
        'registration_rate': round((total_registrations / total_events) * 100) if total_events > 0 else 0,
        'attendance_rate': round((total_attendances / total_registrations) * 100) if total_registrations > 0 else 0,
        'total_feedback': Feedback.query.count()
    }
    
    return render_template('admin/dashboard.html', 
                           title='Admin Dashboard',
                           stats=stats,
                           recent_events=recent_events,
                           upcoming_events=upcoming_events,
                           event_type_labels=event_type_labels,
                           event_type_data=event_type_data,
                           top_students=top_students,
                           recent_registrations=recent_registrations)

@admin_bp.route('/events')
@admin_required
def events():
    """Manage events"""
    page = request.args.get('page', 1, type=int)
    events = Event.query.order_by(Event.start_time.desc()).paginate(
        page=page, 
        per_page=current_app.config['EVENTS_PER_PAGE'],
        error_out=False
    )
    return render_template('admin/events.html', title='Manage Events', events=events)

@admin_bp.route('/events/create', methods=['GET', 'POST'])
@admin_required
def create_event():
    """Create a new event"""
    colleges = College.query.all()
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        location = request.form.get('location')
        start_time_str = request.form.get('start_time')
        end_time_str = request.form.get('end_time')
        event_type = request.form.get('event_type')
        capacity = request.form.get('capacity', type=int)
        college_id = request.form.get('college_id', type=int)
        is_published = 'is_published' in request.form
        
        # Convert datetime strings to datetime objects
        try:
            start_time = datetime.strptime(start_time_str, '%Y-%m-%dT%H:%M')
            end_time = datetime.strptime(end_time_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Invalid date format', 'danger')
            return redirect(url_for('admin.create_event'))
        
        # Validate form data
        if not title or not start_time or not end_time:
            flash('Title, start time, and end time are required', 'danger')
            return redirect(url_for('admin.create_event'))
        
        if start_time >= end_time:
            flash('End time must be after start time', 'danger')
            return redirect(url_for('admin.create_event'))
        
        # Handle image upload
        image_url = None
        if 'image' in request.files:
            file = request.files['image']
            if file.filename != '':
                # Check if the file extension is allowed
                ext = file.filename.rsplit('.', 1)[1].lower()
                if ext in current_app.config['ALLOWED_EXTENSIONS']:
                    filename = secure_filename(file.filename)
                    # Create a unique filename
                    unique_filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{filename}"
                    file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename))
                    image_url = f"/static/uploads/{unique_filename}"
                else:
                    flash('Invalid file extension. Allowed extensions are: png, jpg, jpeg, gif', 'danger')
                    return redirect(url_for('admin.create_event'))
        
        # Create new event
        event = Event(
            title=title,
            description=description,
            location=location,
            start_time=start_time,
            end_time=end_time,
            event_type=event_type,
            capacity=capacity,
            image_url=image_url,
            organizer_id=current_user.id,
            college_id=college_id,
            is_published=is_published
        )
        
        db.session.add(event)
        db.session.commit()
        
        flash('Event created successfully!', 'success')
        return redirect(url_for('admin.events'))
    
    return render_template('admin/create_event.html', title='Create Event', colleges=colleges)

@admin_bp.route('/events/<int:event_id>/view')
@admin_required
def view_event(event_id):
    """View event details"""
    event = Event.query.get_or_404(event_id)
    return render_template('admin/view_event.html', title=event.title, event=event)

@admin_bp.route('/events/<int:event_id>/registrations')
@admin_required
def event_registrations(event_id):
    """View event registrations"""
    event = Event.query.get_or_404(event_id)
    registrations = Registration.query.filter_by(event_id=event_id).all()
    return render_template('admin/event_registrations.html', title=f'{event.title} - Registrations', event=event, registrations=registrations)

@admin_bp.route('/events/<int:event_id>/attendances')
@admin_required
def event_attendances(event_id):
    """View event attendances"""
    event = Event.query.get_or_404(event_id)
    attendances = Attendance.query.filter_by(event_id=event_id).all()
    return render_template('admin/event_attendances.html', title=f'{event.title} - Attendances', event=event, attendances=attendances)

@admin_bp.route('/events/<int:event_id>/feedbacks')
@admin_required
def event_feedbacks(event_id):
    """View event feedbacks"""
    event = Event.query.get_or_404(event_id)
    feedbacks = Feedback.query.filter_by(event_id=event_id).all()
    return render_template('admin/event_feedbacks.html', title=f'{event.title} - Feedbacks', event=event, feedbacks=feedbacks)

@admin_bp.route('/events/<int:event_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_event(event_id):
    """Edit an existing event"""
    event = Event.query.get_or_404(event_id)
    colleges = College.query.all()
    
    if request.method == 'POST':
        event.title = request.form.get('title')
        event.description = request.form.get('description')
        event.location = request.form.get('location')
        event.event_type = request.form.get('event_type')
        event.capacity = request.form.get('capacity', type=int)
        event.college_id = request.form.get('college_id', type=int)
        event.is_published = 'is_published' in request.form
        
        # Convert datetime strings to datetime objects
        start_time_str = request.form.get('start_time')
        end_time_str = request.form.get('end_time')
        
        try:
            event.start_time = datetime.strptime(start_time_str, '%Y-%m-%dT%H:%M')
            event.end_time = datetime.strptime(end_time_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Invalid date format', 'danger')
            return redirect(url_for('admin.edit_event', event_id=event.id))
        
        # Validate form data
        if not event.title or not event.start_time or not event.end_time:
            flash('Title, start time, and end time are required', 'danger')
            return redirect(url_for('admin.edit_event', event_id=event.id))
        
        if event.start_time >= event.end_time:
            flash('End time must be after start time', 'danger')
            return redirect(url_for('admin.edit_event', event_id=event.id))
        
        # Handle image upload
        if 'image' in request.files:
            file = request.files['image']
            if file.filename != '':
                # Check if the file extension is allowed
                ext = file.filename.rsplit('.', 1)[1].lower()
                if ext in current_app.config['ALLOWED_EXTENSIONS']:
                    filename = secure_filename(file.filename)
                    # Create a unique filename
                    unique_filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{filename}"
                    file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename))
                    
                    # Delete old image if exists
                    if event.image_url:
                        old_filename = event.image_url.split('/')[-1]
                        old_file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], old_filename)
                        if os.path.exists(old_file_path):
                            os.remove(old_file_path)
                    
                    event.image_url = f"/static/uploads/{unique_filename}"
                else:
                    flash('Invalid file extension. Allowed extensions are: png, jpg, jpeg, gif', 'danger')
                    return redirect(url_for('admin.edit_event', event_id=event.id))
        
        db.session.commit()
        flash('Event updated successfully!', 'success')
        return redirect(url_for('admin.events'))
    
    return render_template('admin/edit_event.html', 
                           title='Edit Event', 
                           event=event,
                           colleges=colleges)

@admin_bp.route('/events/<int:event_id>/delete', methods=['POST'])
@admin_required
def delete_event(event_id):
    """Delete an event"""
    event = Event.query.get_or_404(event_id)
    
    # Delete image file if exists
    if event.image_url:
        filename = event.image_url.split('/')[-1]
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(file_path):
            os.remove(file_path)
    
    db.session.delete(event)
    db.session.commit()
    
    flash('Event deleted successfully!', 'success')
    return redirect(url_for('admin.events'))

@admin_bp.route('/events/<int:event_id>/attendees')
@admin_required
def event_attendees(event_id):
    """View and manage event attendees"""
    event = Event.query.get_or_404(event_id)
    registrations = Registration.query.filter_by(event_id=event.id).all()
    attendances = Attendance.query.filter_by(event_id=event.id).all()
    
    # Create a dictionary of user_id -> attendance record for quick lookup
    attendance_dict = {attendance.user_id: attendance for attendance in attendances}
    
    return render_template('admin/event_attendees.html',
                           title=f'Attendees - {event.title}',
                           event=event,
                           registrations=registrations,
                           attendance_dict=attendance_dict)

@admin_bp.route('/events/<int:event_id>/mark-attendance/<int:user_id>', methods=['POST'])
@admin_required
def mark_attendance(event_id, user_id):
    """Mark a user as attended for an event"""
    event = Event.query.get_or_404(event_id)
    user = User.query.get_or_404(user_id)
    
    # Check if already marked
    existing_attendance = Attendance.query.filter_by(
        user_id=user.id,
        event_id=event.id
    ).first()
    
    if existing_attendance:
        flash(f'Attendance for {user.username} already marked.', 'info')
    else:
        attendance = Attendance(
            user_id=user.id,
            event_id=event.id,
            verification_method='manual',
            verified_by=current_user.id
        )
        db.session.add(attendance)
        db.session.commit()
        flash(f'Attendance marked for {user.username}', 'success')
    
    return redirect(url_for('admin.event_attendees', event_id=event.id))

@admin_bp.route('/reports')
@admin_required
def reports():
    """View various reports"""
    return render_template('admin/reports.html', title='Reports')

@admin_bp.route('/reports/event-popularity')
@admin_required
def event_popularity_report():
    """Report on event popularity"""
    # Get events with registration and attendance counts
    events = db.session.query(
        Event,
        db.func.count(Registration.id).label('registration_count'),
        db.func.count(Attendance.id).label('attendance_count')
    ).outerjoin(Registration, Event.id == Registration.event_id)\
     .outerjoin(Attendance, Event.id == Attendance.event_id)\
     .group_by(Event.id)\
     .order_by(db.text('registration_count DESC'))\
     .all()
    
    return render_template('admin/reports/event_popularity.html',
                           title='Event Popularity Report',
                           events=events)

@admin_bp.route('/reports/student-participation')
@admin_required
def student_participation_report():
    """Report on student participation"""
    # Get students with event attendance counts
    students = db.session.query(
        User,
        db.func.count(Attendance.id).label('attendance_count')
    ).join(Attendance, User.id == Attendance.user_id)\
     .filter(User.role == 'student')\
     .group_by(User.id)\
     .order_by(db.text('attendance_count DESC'))\
     .all()
    
    # Get top 3 active students
    top_students = students[:3] if len(students) >= 3 else students
    
    return render_template('admin/reports/student_participation.html',
                           title='Student Participation Report',
                           students=students,
                           top_students=top_students)

@admin_bp.route('/reports/feedback')
@admin_required
def feedback_report():
    """Report on event feedback"""
    # Get events with average feedback ratings
    events = db.session.query(
        Event,
        db.func.avg(Feedback.rating).label('avg_rating'),
        db.func.count(Feedback.id).label('feedback_count')
    ).outerjoin(Feedback, Event.id == Feedback.event_id)\
     .group_by(Event.id)\
     .having(db.func.count(Feedback.id) > 0)\
     .order_by(db.text('avg_rating DESC'))\
     .all()
    
    return render_template('admin/reports/feedback.html',
                           title='Feedback Report',
                           events=events)

@admin_bp.route('/reports/event-type')
@admin_required
def event_type_report():
    """Report filtered by event type"""
    event_type = request.args.get('type')
    
    # Get all event types for filter dropdown
    event_types = db.session.query(Event.event_type)\
                  .distinct()\
                  .order_by(Event.event_type)\
                  .all()
    
    # Base query
    query = db.session.query(
        Event,
        db.func.count(Registration.id).label('registration_count'),
        db.func.count(Attendance.id).label('attendance_count'),
        db.func.avg(Feedback.rating).label('avg_rating')
    ).outerjoin(Registration, Event.id == Registration.event_id)\
     .outerjoin(Attendance, Event.id == Attendance.event_id)\
     .outerjoin(Feedback, Event.id == Feedback.event_id)
    
    # Apply filter if provided
    if event_type:
        query = query.filter(Event.event_type == event_type)
    
    # Complete the query
    events = query.group_by(Event.id).all()
    
    return render_template('admin/reports/event_type.html',
                           title='Event Type Report',
                           events=events,
                           event_types=event_types,
                           selected_type=event_type)

@admin_bp.route('/users')
@admin_required
def users():
    """Manage users"""
    page = request.args.get('page', 1, type=int)
    role = request.args.get('role')
    college_id = request.args.get('college', type=int)
    
    # Base query
    query = User.query
    
    # Apply filters if provided
    if role:
        query = query.filter(User.role == role)
    
    if college_id:
        query = query.filter(User.college_id == college_id)
    
    # Get users
    users = query.order_by(User.username).paginate(
        page=page, 
        per_page=current_app.config['EVENTS_PER_PAGE'],
        error_out=False
    )
    
    colleges = College.query.all()
    
    return render_template('admin/users.html', 
                           title='Manage Users', 
                           users=users,
                           colleges=colleges,
                           selected_role=role,
                           selected_college=college_id)

@admin_bp.route('/colleges')
@admin_required
def colleges():
    """Manage colleges"""
    colleges = College.query.all()
    return render_template('admin/colleges.html', title='Manage Colleges', colleges=colleges)

@admin_bp.route('/colleges/create', methods=['GET', 'POST'])
@admin_required
def create_college():
    """Create a new college"""
    if request.method == 'POST':
        name = request.form.get('name')
        address = request.form.get('address')
        city = request.form.get('city')
        state = request.form.get('state')
        country = request.form.get('country')
        
        # Validate form data
        if not name:
            flash('College name is required', 'danger')
            return redirect(url_for('admin.create_college'))
        
        # Check if college already exists
        if College.query.filter_by(name=name).first():
            flash('College with this name already exists', 'danger')
            return redirect(url_for('admin.create_college'))
        
        # Create new college
        college = College(
            name=name,
            address=address,
            city=city,
            state=state,
            country=country
        )
        
        db.session.add(college)
        db.session.commit()
        
        flash('College created successfully!', 'success')
        return redirect(url_for('admin.colleges'))
    
    return render_template('admin/create_college.html', title='Create College')