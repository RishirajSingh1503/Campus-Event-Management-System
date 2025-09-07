from flask import Blueprint, render_template, request, current_app, redirect, url_for, flash
from flask_login import current_user, login_required
from app.models import Event, Registration, Attendance, Feedback
from app import db
from datetime import datetime

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Home page with upcoming events"""
    page = request.args.get('page', 1, type=int)
    upcoming_events = Event.query.filter(
        Event.start_time > datetime.utcnow(),
        Event.is_published == True
    ).order_by(Event.start_time).paginate(
        page=page, 
        per_page=current_app.config['EVENTS_PER_PAGE'],
        error_out=False
    )
    
    return render_template('main/index.html', 
                           title='Home', 
                           events=upcoming_events)

@main_bp.route('/events')
def events():
    """List all events"""
    page = request.args.get('page', 1, type=int)
    event_type = request.args.get('type', None)
    college_id = request.args.get('college', None)
    
    # Base query
    query = Event.query.filter(Event.is_published == True)
    
    # Apply filters if provided
    if event_type:
        query = query.filter(Event.event_type == event_type)
    
    if college_id:
        query = query.filter(Event.college_id == college_id)
    
    # Get events
    events = query.order_by(Event.start_time).paginate(
        page=page, 
        per_page=current_app.config['EVENTS_PER_PAGE'],
        error_out=False
    )
    
    return render_template('main/events.html', 
                           title='Events', 
                           events=events)

@main_bp.route('/events/<int:event_id>')
def event_detail(event_id):
    """Show event details"""
    event = Event.query.get_or_404(event_id)
    
    # Check if user is registered
    is_registered = False
    if current_user.is_authenticated:
        registration = Registration.query.filter_by(
            user_id=current_user.id,
            event_id=event.id,
            status='registered'
        ).first()
        is_registered = registration is not None
    
    # Check if user has attended
    has_attended = False
    if current_user.is_authenticated:
        attendance = Attendance.query.filter_by(
            user_id=current_user.id,
            event_id=event.id
        ).first()
        has_attended = attendance is not None
    
    # Check if user has given feedback
    has_feedback = False
    if current_user.is_authenticated:
        feedback = Feedback.query.filter_by(
            user_id=current_user.id,
            event_id=event.id
        ).first()
        has_feedback = feedback is not None
    
    return render_template('main/event_detail.html', 
                           title=event.title,
                           event=event,
                           is_registered=is_registered,
                           has_attended=has_attended,
                           has_feedback=has_feedback)

@main_bp.route('/events/<int:event_id>/register', methods=['POST'])
@login_required
def register_event(event_id):
    """Register for an event"""
    event = Event.query.get_or_404(event_id)
    
    # Check if already registered
    existing_registration = Registration.query.filter_by(
        user_id=current_user.id,
        event_id=event.id
    ).first()
    
    if existing_registration:
        flash('You are already registered for this event.', 'info')
        return redirect(url_for('main.event_detail', event_id=event.id))
    
    # Check if event is full
    if event.is_full():
        flash('Sorry, this event is already at full capacity.', 'warning')
        return redirect(url_for('main.event_detail', event_id=event.id))
    
    # Create registration
    registration = Registration(user_id=current_user.id, event_id=event.id)
    db.session.add(registration)
    db.session.commit()
    
    flash('You have successfully registered for this event!', 'success')
    return redirect(url_for('main.event_detail', event_id=event.id))

@main_bp.route('/events/<int:event_id>/cancel', methods=['POST'])
@login_required
def cancel_registration(event_id):
    """Cancel event registration"""
    registration = Registration.query.filter_by(
        user_id=current_user.id,
        event_id=event_id
    ).first_or_404()
    
    registration.cancel()
    flash('Your registration has been cancelled.', 'info')
    return redirect(url_for('main.event_detail', event_id=event_id))

@main_bp.route('/events/<int:event_id>/feedback', methods=['GET', 'POST'])
@login_required
def submit_feedback(event_id):
    """Submit feedback for an event"""
    event = Event.query.get_or_404(event_id)
    
    # Check if user attended the event
    attendance = Attendance.query.filter_by(
        user_id=current_user.id,
        event_id=event.id
    ).first()
    
    if not attendance:
        flash('You must attend an event before submitting feedback.', 'warning')
        return redirect(url_for('main.event_detail', event_id=event.id))
    
    # Check if already submitted feedback
    existing_feedback = Feedback.query.filter_by(
        user_id=current_user.id,
        event_id=event.id
    ).first()
    
    if request.method == 'POST':
        rating = request.form.get('rating', type=int)
        comment = request.form.get('comment')
        
        if not rating or rating < 1 or rating > 5:
            flash('Please provide a valid rating (1-5).', 'warning')
            return redirect(url_for('main.submit_feedback', event_id=event.id))
        
        if existing_feedback:
            # Update existing feedback
            existing_feedback.rating = rating
            existing_feedback.comment = comment
            existing_feedback.updated_at = datetime.utcnow()
            flash('Your feedback has been updated!', 'success')
        else:
            # Create new feedback
            feedback = Feedback(
                user_id=current_user.id,
                event_id=event.id,
                rating=rating,
                comment=comment
            )
            db.session.add(feedback)
            flash('Thank you for your feedback!', 'success')
        
        db.session.commit()
        return redirect(url_for('main.event_detail', event_id=event.id))
    
    return render_template('main/feedback_form.html', 
                           title='Submit Feedback',
                           event=event,
                           existing_feedback=existing_feedback)

@main_bp.route('/my-events')
@login_required
def my_events():
    """Show user's registered events"""
    upcoming_registrations = Registration.query.join(Event).filter(
        Registration.user_id == current_user.id,
        Registration.status == 'registered',
        Event.start_time > datetime.utcnow()
    ).order_by(Event.start_time).all()
    
    past_attendances = Attendance.query.join(Event).filter(
        Attendance.user_id == current_user.id,
        Event.end_time < datetime.utcnow()
    ).order_by(Event.start_time.desc()).all()
    
    return render_template('main/my_events.html',
                           title='My Events',
                           upcoming_registrations=upcoming_registrations,
                           past_attendances=past_attendances)