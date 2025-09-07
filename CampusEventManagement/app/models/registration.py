from app import db
from datetime import datetime

class Registration(db.Model):
    __tablename__ = 'registrations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    registration_time = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='registered')  # 'registered', 'cancelled', 'waitlisted'
    
    __table_args__ = (db.UniqueConstraint('user_id', 'event_id', name='_user_event_registration_uc'),)
    
    def __repr__(self):
        return f'<Registration {self.id}: User {self.user_id} for Event {self.event_id}>'
    
    def cancel(self):
        self.status = 'cancelled'
        db.session.commit()
    
    def waitlist(self):
        self.status = 'waitlisted'
        db.session.commit()
    
    def activate(self):
        self.status = 'registered'
        db.session.commit()